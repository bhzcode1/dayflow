from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from ..database import get_db
from ..models.leave import Leave
from ..models.user import User
from ..models.attendance import Attendance
from ..models.notification import Notification
from ..schemas.leave import LeaveResponse
from ..schemas.notification import NotificationCreate
from ..utils import require_hr
from datetime import date, timedelta

router = APIRouter(
    prefix="/admin/leaves",
    tags=["Admin Leave"]
)

def _update_attendance_for_leave(leave: Leave, db: Session) -> None:
    """
    Update attendance records for the given leave's date range.
    For each day in the range, if an attendance record exists, update its status.
    If the leave is approved, set status to "Leave".
    If the leave is rejected, set status based on check_in/check_out (if any) or "Absent".
    """
    if leave.status == "Approved":
        new_status = "Leave"
    else:  # Rejected or Pending (though we only call this for approved/rejected)
        # For rejected, we will set status based on existing check-in/check-out or absent
        new_status = None  # We'll compute per day below

    current = leave.start_date
    while current <= leave.end_date:
        # Find attendance record for the user on this date
        att = db.query(Attendance).filter(
            Attendance.user_id == leave.user_id,
            Attendance.date == current
        ).first()
        if att:
            if leave.status == "Approved":
                att.status = "Leave"
            else:  # Rejected
                # Determine status based on check_in and check_out
                if att.check_in is not None and att.check_out is not None:
                    att.status = "Present"
                elif att.check_in is not None:
                    att.status = "Half-day"
                else:
                    att.status = "Absent"
        # If no attendance record, we do nothing (status will be computed on the fly in admin endpoints)
        current += timedelta(days=1)

def _create_notification(user_id: int, message: str, db: Session) -> Notification:
    """
    Create a notification for the given user with the given message.
    """
    notification = Notification(user_id=user_id, message=message)
    db.add(notification)
    return notification

@router.get("/", response_model=list[LeaveResponse])
def get_all_leaves(db: Session = Depends(get_db), current_user: User = Depends(require_hr)):
    leaves = db.query(Leave).all()
    return leaves

@router.put("/{leave_id}/approve", response_model=LeaveResponse)
def approve_leave(leave_id: int, db: Session = Depends(get_db), current_user: User = Depends(require_hr)):
    db_leave = db.query(Leave).filter(Leave.id == leave_id).first()
    if not db_leave:
        raise HTTPException(status_code=404, detail="Leave not found")
    if db_leave.status != "Pending":
        raise HTTPException(status_code=400, detail=f"Leave is not pending (current status: {db_leave.status})")
    db_leave.status = "Approved"
    # Update attendance records for the leave period
    _update_attendance_for_leave(db_leave, db)
    # Create notification for the user
    notification_msg = f"Your leave request from {db_leave.start_date} to {db_leave.end_date} has been approved."
    _create_notification(db_leave.user_id, notification_msg, db)
    db.commit()
    db.refresh(db_leave)
    return db_leave

@router.put("/{leave_id}/reject", response_model=LeaveResponse)
def reject_leave(leave_id: int, db: Session = Depends(get_db), current_user: User = Depends(require_hr)):
    db_leave = db.query(Leave).filter(Leave.id == leave_id).first()
    if not db_leave:
        raise HTTPException(status_code=404, detail="Leave not found")
    if db_leave.status != "Pending":
        raise HTTPException(status_code=400, detail=f"Leave is not pending (current status: {db_leave.status})")
    db_leave.status = "Rejected"
    # Update attendance records for the leave period
    _update_attendance_for_leave(db_leave, db)
    # Create notification for the user
    notification_msg = f"Your leave request from {db_leave.start_date} to {db_leave.end_date} has been rejected."
    _create_notification(db_leave.user_id, notification_msg, db)
    db.commit()
    db.refresh(db_leave)
    return db_leave