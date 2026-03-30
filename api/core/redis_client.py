import json
from typing import Optional
import redis.asyncio as aioredis
from core.config import settings

redis_client: Optional[aioredis.Redis] = None

async def get_or_create_redis() -> aioredis.Redis:
    global redis_client
    if redis_client is None:
        redis_client = aioredis.from_url(settings.REDIS_URL, encoding="utf-8", decode_responses=True)
    return redis_client

async def init_redis():
    await get_or_create_redis()

async def close_redis():
    global redis_client
    if redis_client:
        await redis_client.aclose()
        redis_client = None

def get_redis():
    return redis_client

async def check_rate_limit(username: str) -> tuple[bool, int]:
    r = await get_or_create_redis()
    key = f"ratelimit:{username}"
    count = await r.get(key)
    if count is None:
        return False, settings.RATE_LIMIT_MAX_ATTEMPTS
    attempts = int(count)
    if attempts >= settings.RATE_LIMIT_MAX_ATTEMPTS:
        ttl = await r.ttl(key)
        return True, ttl
    return False, settings.RATE_LIMIT_MAX_ATTEMPTS - attempts

async def increment_failed_attempt(username: str) -> int:
    r = await get_or_create_redis()
    key = f"ratelimit:{username}"
    count = await r.incr(key)
    if count == 1:
        await r.expire(key, settings.RATE_LIMIT_WINDOW_SECONDS)
    return count

async def reset_rate_limit(username: str):
    r = await get_or_create_redis()
    await r.delete(f"ratelimit:{username}")

async def cache_session(session_id: str, session_data: dict):
    r = await get_or_create_redis()
    await r.setex(f"session:{session_id}", 86400, json.dumps(session_data))

async def get_session(session_id: str) -> Optional[dict]:
    r = await get_or_create_redis()
    data = await r.get(f"session:{session_id}")
    return json.loads(data) if data else None

async def remove_session(session_id: str):
    r = await get_or_create_redis()
    await r.delete(f"session:{session_id}")

async def get_all_active_sessions() -> list[dict]:
    r = await get_or_create_redis()
    keys = await r.keys("session:*")
    sessions = []
    for key in keys:
        data = await r.get(key)
        if data:
            session = json.loads(data)
            session["ttl"] = await r.ttl(key)
            sessions.append(session)
    return sessions
