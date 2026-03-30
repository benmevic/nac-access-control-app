from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession
from core.database import get_db
from models.schemas import AuthorizeRequest, AuthorizeResponse

router = APIRouter()

VLAN_POLICIES = {
    "admin":    {"Tunnel-Type": "13", "Tunnel-Medium-Type": "6", "Tunnel-Private-Group-Id": "10", "Reply-Message": "Welcome, Admin!"},
    "employee": {"Tunnel-Type": "13", "Tunnel-Medium-Type": "6", "Tunnel-Private-Group-Id": "20", "Reply-Message": "Welcome, Employee!"},
    "guest":    {"Tunnel-Type": "13", "Tunnel-Medium-Type": "6", "Tunnel-Private-Group-Id": "30", "Session-Timeout": "3600", "Reply-Message": "Welcome, Guest!"},
}

@router.post("/authorize", response_model=AuthorizeResponse)
async def authorize(request: AuthorizeRequest, db: AsyncSession = Depends(get_db)):
    username = request.username.lower().strip()

    result = await db.execute(
        text("SELECT groupname FROM radusergroup WHERE LOWER(username) = :username ORDER BY priority ASC LIMIT 1"),
        {"username": username}
    )
    row = result.fetchone()
    if not row:
        raise HTTPException(status_code=403, detail={"reply": {"Reply-Message": "No policy found."}})

    return AuthorizeResponse(reply=VLAN_POLICIES.get(row[0], {"Reply-Message": "Access denied."}))

@router.get("/policies")
async def list_policies():
    return {"policies": [{"group": g, "attributes": a} for g, a in VLAN_POLICIES.items()]}
