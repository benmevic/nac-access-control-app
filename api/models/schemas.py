from typing import Optional
from pydantic import BaseModel, Field

class AuthRequest(BaseModel):
    username: str
    password: Optional[str] = None
    nas_ip: Optional[str] = None
    calling_station_id: Optional[str] = None

class AuthResponse(BaseModel):
    control: Optional[dict] = None
    reply: Optional[dict] = None

class AuthorizeRequest(BaseModel):
    username: str
    nas_ip: Optional[str] = None
    calling_station_id: Optional[str] = None

class AuthorizeResponse(BaseModel):
    reply: dict = Field(default_factory=dict)

class AccountingRequest(BaseModel):
    session_id: str
    username: str
    status_type: str
    nas_ip: Optional[str] = None
    calling_station_id: Optional[str] = None
    session_time: Optional[str] = "0"
    input_octets: Optional[str] = "0"
    output_octets: Optional[str] = "0"
    terminate_cause: Optional[str] = None

class UserCreate(BaseModel):
    username: str
    password: str
    group: str = "guest"

class UserResponse(BaseModel):
    id: int
    username: str
    group: Optional[str] = None
    created_at: Optional[str] = None

class SessionResponse(BaseModel):
    session_id: str
    username: str
    nas_ip: Optional[str] = None
    start_time: Optional[str] = None
    ttl: Optional[int] = None
