from pydantic import BaseModel
from datetime import datetime
from typing import Optional

class AttendanceBase(BaseModel):
    user_id: int

class AttendanceCreate(AttendanceBase):
    pass

class AttendanceUpdate(BaseModel):
    check_in: Optional[datetime] = None
    check_out: Optional[datetime] = None

class AttendanceResponse(AttendanceBase):
    id: int
    check_in: Optional[datetime]
    check_out: Optional[datetime]
    date: datetime
    status: str  # Present, Absent, Half-day, Leave

    class Config:
        from_attributes = True