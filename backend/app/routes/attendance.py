from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from ..database import get_db
from ..models.attendance import Attendance
from ..models.user import User
from ..models.leave import Leave
from ..schemas.attendance import AttendanceCreate, AttendanceResponse
from ..utils import get_current_user
from datetime import datetime, date


def has_approved_leave(user_id: int, target_date: date, db: Session) -> bool:
    """Check if the user has an approved leave on the given date."""
    leave = db.query(Leave).filter(
        Leave.user_id == user_id,
        Leave.status == "Approved",
        Leave.start_date <= target_date,
        Leave.end_date >= target_date
    ).first()
    return leave is not None


router = APIRouter(
    prefix="/attendance",
    tags=["Attendance"]
)

@router.post("/checkin", response_model=AttendanceResponse)
def check_in(attendance: AttendanceCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    today = date.today()
    user_id = current_user.id
    # Find existing attendance record for user today
    db_att = db.query(Attendance).filter(
        Attendance.user_id == user_id,
        Attendance.date == today
    ).first()
    if db_att:
        if db_att.check_in is not None:
            raise HTTPException(status_code=400, detail="Already checked in today")
        # Update check_in
        db_att.check_in = datetime.now()
        # Update status based on check_in and check_out
        if db_att.check_out is not None:
            db_att.status = "Present"
        else:
            db_att.status = "Half-day"  # Checked in but not checked out
    else:
        # Create new record
        db_att = Attendance(
            user_id=user_id,
            check_in=datetime.now(),
            date=today,
            status="Half-day"  # Checked in but not checked out yet
        )
        db.add(db_att)

    # Override status to Leave if there is an approved leave for today
    if has_approved_leave(user_id, today, db):
        db_att.status = "Leave"

    db.commit()
    db.refresh(db_att)
    return db_att

@router.post("/checkout", response_model=AttendanceResponse)
def check_out(attendance: AttendanceCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    today = date.today()
    user_id = current_user.id
    db_att = db.query(Attendance).filter(
        Attendance.user_id == user_id,
        Attendance.date == today
    ).first()
    if not db_att:
        raise HTTPException(status_code=404, detail="No attendance record for today")
    if db_att.check_in is None:
        raise HTTPException(status_code=400, detail="Not checked in yet")
    if db_att.check_out is not None:
        raise HTTPException(status_code=400, detail="Already checked out today")
    db_att.check_out = datetime.now()
    # Update status - if both check_in and check_out are present, it's Present
    db_att.status = "Present"

    # Override status to Leave if there is an approved leave for today
    if has_approved_leave(user_id, today, db):
        db_att.status = "Leave"

    db.commit()
    db.refresh(db_att)
    return db_att

@router.get("/me", response_model=list[AttendanceResponse])
def get_my_attendance(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    records = db.query(Attendance).filter(Attendance.user_id == current_user.id).all()
    return records