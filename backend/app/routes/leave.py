from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from ..database import get_db
from ..models.leave import Leave
from ..models.user import User
from ..schemas.leave import LeaveCreate, LeaveResponse
from ..utils import get_current_user, require_hr

router = APIRouter(
    prefix="/leave",
    tags=["Leave"]
)

@router.post("/apply", response_model=LeaveResponse)
def apply_leave(leave: LeaveCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    # Optionally, validate that the user exists (we can skip for simplicity)
    # Create new leave request
    db_leave = Leave(
        user_id=current_user.id,
        leave_type=leave.leave_type,
        start_date=leave.start_date,
        end_date=leave.end_date,
        reason=leave.reason,
        status="Pending"  # default status
    )
    db.add(db_leave)
    db.commit()
    db.refresh(db_leave)
    return db_leave

@router.get("/me/{user_id}", response_model=list[LeaveResponse])
def get_leaves_for_user(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    leaves = db.query(Leave).filter(Leave.user_id == current_user.id).all()
    return leaves

@router.put("/approve/{leave_id}", response_model=LeaveResponse)
def approve_leave(leave_id: int, db: Session = Depends(get_db), current_user: User = Depends(require_hr)):
    db_leave = db.query(Leave).filter(Leave.id == leave_id).first()
    if not db_leave:
        raise HTTPException(status_code=404, detail="Leave not found")
    if db_leave.status != "Pending":
        raise HTTPException(status_code=400, detail="Leave is not pending")
    db_leave.status = "Approved"
    db.commit()
    db.refresh(db_leave)
    return db_leave