from fastapi import APIRouter, HTTPException
from core.redis_client import get_all_active_sessions, get_session

router = APIRouter()

@router.get("/sessions/active")
async def get_active_sessions():
    sessions = await get_all_active_sessions()
    return {"count": len(sessions), "sessions": sessions}

@router.get("/sessions/active/{session_id}")
async def get_session_by_id(session_id: str):
    session = await get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found.")
    return session
