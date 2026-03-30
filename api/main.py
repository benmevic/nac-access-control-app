from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.responses import JSONResponse
from sqlalchemy import text
from core.database import engine, AsyncSessionLocal
from core.redis_client import init_redis, close_redis
from routers import auth, authorize, accounting, users, sessions

@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_redis()
    async with engine.begin() as conn:
        await conn.execute(text("SELECT 1"))
    print("NAC Policy Engine baslatildi.")
    yield
    await close_redis()
    await engine.dispose()

app = FastAPI(title="NAC Policy Engine", version="1.0.0", lifespan=lifespan)

app.include_router(auth.router,       tags=["Authentication"])
app.include_router(authorize.router,  tags=["Authorization"])
app.include_router(accounting.router, tags=["Accounting"])
app.include_router(users.router,      tags=["Users"])
app.include_router(sessions.router,   tags=["Sessions"])

@app.get("/health", tags=["Health"])
async def health_check():
    from core.redis_client import redis_client
    status = {"api": "ok", "postgres": "unknown", "redis": "unknown"}

    try:
        async with AsyncSessionLocal() as session:
            await session.execute(text("SELECT 1"))
        status["postgres"] = "ok"
    except Exception as e:
        status["postgres"] = f"error: {str(e)}"

    try:
        if redis_client is None:
            status["redis"] = "error: not initialized"
        else:
            await redis_client.ping()
            status["redis"] = "ok"
    except Exception as e:
        status["redis"] = f"error: {str(e)}"

    all_ok = all(v == "ok" for v in status.values())
    return JSONResponse(content=status, status_code=200 if all_ok else 503)
