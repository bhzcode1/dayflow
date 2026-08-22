from pydantic import BaseModel

class DashboardStats(BaseModel):
    total_users: int
    present_today: int
    total_attendance_records: int
    leave_requests: int
    pending_leaves: int
    approved_leaves: int
    rejected_leaves: int
