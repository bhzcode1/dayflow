from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from ..database import get_db
from ..models.attendance import Attendance
from ..models.leave import Leave
from ..models.user import User
from ..utils import require_hr
from datetime import date, datetime

router = APIRouter(
    prefix="/admin/attendance",
    tags=["Admin Attendance"]
)

# Dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def get_attendance_status(user_id: int, target_date: date, db: Session) -> str:
    """
    Determine attendance status for a user on a given date.
    Returns one of: "Present", "Absent", "Leave", "Half-Day"
    """
    # Query the attendance record for the user on that date
    att = db.query(Attendance).filter(
        Attendance.user_id == user_id,
        Attendance.date == target_date
    ).first()
    if att:
        return att.status

    # No attendance record, check for approved leave
    leave = db.query(Leave).filter(
        Leave.user_id == user_id,
        Leave.status == "Approved",
        Leave.start_date <= target_date,
        Leave.end_date >= target_date
    ).first()
    if leave:
        return "Leave"
    return "Absent"

@router.get("/all")
def get_all_attendance_today(db: Session = Depends(get_db), current_user: User = Depends(require_hr)):
    """
    Get attendance status for all users for today.
    Returns a list of objects: { user_id, status, date }
    """
    today = date.today()
    # Get all users
    users = db.query(User).all()
    result = []
    for user in users:
        status = get_attendance_status(user.id, today, db)
        result.append({
            "user_id": user.id,
            "status": status,
            "date": today.isoformat()
        })
    return result

@router.get("/user/{user_id}")
def get_user_attendance_today(user_id: int, db: Session = Depends(get_db), current_user: User = Depends(require_hr)):
    """
    Get attendance status for a specific user for today.
    Returns an object: { user_id, status, date }
    """
    today = date.today()
    # Check if user exists
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    status = get_attendance_status(user_id, today, db)
    return {
        "user_id": user_id,
        "status": status,
        "date": today.isoformat()
    }

@router.get("/today")
def get_today_attendance(db: Session = Depends(get_db), current_user: User = Depends(require_hr)):
    """
    Get attendance status for all users for today.
    Same as /admin/attendance/all
    """
    return get_all_attendance_today(db)