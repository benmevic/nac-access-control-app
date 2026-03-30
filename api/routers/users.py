from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession
from core.database import get_db
from models.schemas import UserCreate, UserResponse

router = APIRouter()

@router.get("/users", response_model=list[UserResponse])
async def list_users(db: AsyncSession = Depends(get_db)):
    result = await db.execute(text("""
        SELECT rc.id, rc.username, rug.groupname, rc.created_at::text
        FROM radcheck rc
        LEFT JOIN radusergroup rug ON LOWER(rc.username) = LOWER(rug.username)
        ORDER BY rc.id
    """))
    return [UserResponse(id=r[0], username=r[1], group=r[2], created_at=r[3]) for r in result.fetchall()]

@router.post("/users", response_model=UserResponse, status_code=201)
async def create_user(payload: UserCreate, db: AsyncSession = Depends(get_db)):
    username = payload.username.lower().strip()

    if (await db.execute(text("SELECT id FROM radcheck WHERE LOWER(username)=:u"), {"u": username})).fetchone():
        raise HTTPException(status_code=409, detail="User already exists.")

    if payload.group not in {"admin", "employee", "guest"}:
        raise HTTPException(status_code=400, detail="Invalid group. Use: admin, employee, guest")

    result = await db.execute(
        text("INSERT INTO radcheck (username, attribute, op, value) VALUES (:u, 'Cleartext-Password', ':=', :p) RETURNING id, created_at::text"),
        {"u": username, "p": payload.password}
    )
    row = result.fetchone()
    await db.execute(
        text("INSERT INTO radusergroup (username, groupname, priority) VALUES (:u, :g, 1)"),
        {"u": username, "g": payload.group}
    )
    return UserResponse(id=row[0], username=username, group=payload.group, created_at=row[1])

@router.delete("/users/{user_id}", status_code=204)
async def delete_user(user_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(text("SELECT username FROM radcheck WHERE id=:id"), {"id": user_id})
    row = result.fetchone()
    if not row:
        raise HTTPException(status_code=404, detail="User not found.")
    await db.execute(text("DELETE FROM radcheck WHERE id=:id"), {"id": user_id})
    await db.execute(text("DELETE FROM radusergroup WHERE LOWER(username)=:u"), {"u": row[0].lower()})
