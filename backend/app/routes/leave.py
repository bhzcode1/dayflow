from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from ..database import get_db
from ..models.leave import Leave
from ..models.user import User
from ..schemas.leave import LeaveCreate, LeaveResponse
from ..utils import get_current_user, require_hr, require_self_or_hr
from . import admin_leave

router = APIRouter(
    prefix="/leave",
    tags=["Leave"]
)

@router.post("/apply", response_model=LeaveResponse)
def apply_leave(leave: LeaveCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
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
def get_leaves_for_user(user_id: int, db: Session = Depends(get_db), current_user: User = Depends(require_self_or_hr)):
    leaves = db.query(Leave).filter(Leave.user_id == user_id).all()
    return leaves

@router.put("/approve/{leave_id}", response_model=LeaveResponse)
def approve_leave(leave_id: int, db: Session = Depends(get_db), current_user: User = Depends(require_hr)):
    """Older path for PUT /admin/leaves/{leave_id}/approve."""
    return admin_leave.approve_leave(leave_id, db, current_user)
