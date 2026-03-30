from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession
from core.database import get_db
from core.redis_client import check_rate_limit, increment_failed_attempt, reset_rate_limit
from models.schemas import AuthRequest, AuthResponse

router = APIRouter()

@router.post("/auth", response_model=AuthResponse)
async def authenticate(request: AuthRequest, db: AsyncSession = Depends(get_db)):
    username = request.username.lower().strip()

    blocked, info = await check_rate_limit(username)
    if blocked:
        raise HTTPException(status_code=403, detail={
            "error": "rate_limited",
            "message": f"Too many failed attempts. Try again in {info} seconds.",
            "reply": {"Reply-Message": "Account temporarily locked."}
        })

    result = await db.execute(
        text("SELECT id FROM radcheck WHERE LOWER(username) = :username LIMIT 1"),
        {"username": username}
    )
    if not result.fetchone():
        await increment_failed_attempt(username)
        raise HTTPException(status_code=403, detail={
            "error": "user_not_found",
            "reply": {"Reply-Message": "Authentication failed."}
        })

    await reset_rate_limit(username)
    return AuthResponse(control={"Auth-Type": "PAP"}, reply={"Reply-Message": "Welcome!"})
