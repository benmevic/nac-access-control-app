from datetime import datetime, timezone
from fastapi import APIRouter, Depends
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession
from core.database import get_db
from core.redis_client import cache_session, remove_session
from models.schemas import AccountingRequest

router = APIRouter()

def safe_int(value, default=0):
    try:
        return int(value or default)
    except (ValueError, TypeError):
        return default

@router.post("/accounting")
async def accounting(request: AccountingRequest, db: AsyncSession = Depends(get_db)):
    now = datetime.now(timezone.utc)
    status = request.status_type.strip()
    session_time = safe_int(request.session_time)
    input_octets = safe_int(request.input_octets)
    output_octets = safe_int(request.output_octets)

    if status == "Start":
        await db.execute(text("""
            INSERT INTO radacct (acctsessionid, acctuniqueid, username, nasipaddress,
                callingstationid, acctstarttime, acctinputoctets, acctoutputoctets, acctauthentic)
            VALUES (:sid, :uid, :user, :nas, :calling, :start, 0, 0, 'RADIUS')
            ON CONFLICT (acctuniqueid) DO NOTHING
        """), {
            "sid": request.session_id,
            "uid": f"{request.session_id}_{request.nas_ip}",
            "user": request.username,
            "nas": request.nas_ip or "0.0.0.0",
            "calling": request.calling_station_id,
            "start": now,
        })
        await cache_session(request.session_id, {
            "session_id": request.session_id,
            "username": request.username,
            "nas_ip": request.nas_ip,
            "start_time": now.isoformat(),
            "status": "active",
            "input_octets": 0,
            "output_octets": 0,
        })

    elif status == "Interim-Update":
        await db.execute(text("""
            UPDATE radacct SET acctinputoctets=:in, acctoutputoctets=:out, acctsessiontime=:time
            WHERE acctsessionid=:sid AND acctstoptime IS NULL
        """), {"in": input_octets, "out": output_octets, "time": session_time, "sid": request.session_id})
        await cache_session(request.session_id, {
            "session_id": request.session_id,
            "username": request.username,
            "nas_ip": request.nas_ip,
            "status": "active",
            "session_time": session_time,
            "input_octets": input_octets,
            "output_octets": output_octets,
        })

    elif status == "Stop":
        await db.execute(text("""
            UPDATE radacct SET acctstoptime=:stop, acctsessiontime=:time,
                acctinputoctets=:in, acctoutputoctets=:out, acctterminatecause=:cause
            WHERE acctsessionid=:sid AND acctstoptime IS NULL
        """), {
            "stop": now, "time": session_time, "in": input_octets,
            "out": output_octets, "cause": request.terminate_cause or "User-Request",
            "sid": request.session_id,
        })
        await remove_session(request.session_id)

    return {"status": "ok", "processed": status}
