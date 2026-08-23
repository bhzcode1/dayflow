from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from ..models.user import User
from ..models.attendance import Attendance
from ..models.leave import Leave
from ..schemas.dashboard import DashboardStats
from ..utils import get_current_user
from datetime import date

router = APIRouter(
    prefix="/dashboard",
    tags=["Dashboard"]
)

@router.get("/stats", response_model=DashboardStats)
def get_dashboard_stats(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    # Total users
    total_users = db.query(User).count()

    # Present today: users who have checked in today and not checked out yet
    today = date.today()
    present_today = db.query(Attendance).filter(
        Attendance.date == today,
        Attendance.check_in.isnot(None),
        Attendance.check_out.is_(None)
    ).count()

    # Total attendance records (all time)
    total_attendance_records = db.query(Attendance).count()

    # Leave requests
    leave_requests = db.query(Leave).count()
    pending_leaves = db.query(Leave).filter(Leave.status == "Pending").count()
    approved_leaves = db.query(Leave).filter(Leave.status == "Approved").count()
    rejected_leaves = db.query(Leave).filter(Leave.status == "Rejected").count()

    return {
        "total_users": total_users,
        "present_today": present_today,
        "total_attendance_records": total_attendance_records,
        "leave_requests": leave_requests,
        "pending_leaves": pending_leaves,
        "approved_leaves": approved_leaves,
        "rejected_leaves": rejected_leaves
    }
