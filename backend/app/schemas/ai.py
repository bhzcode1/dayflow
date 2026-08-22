from pydantic import BaseModel
from datetime import date
from typing import Optional

class LeaveApprovalRequest(BaseModel):
    user_id: int
    leave_type: str
    start_date: date
    end_date: date
    reason: Optional[str] = None

class LeaveApprovalResponse(BaseModel):
    score: int
    recommendation: str
    reason: str
