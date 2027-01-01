from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from ..database import get_db
from ..models.payroll import Payroll
from ..models.user import User
from ..models.notification import Notification
from ..schemas.payroll import PayrollCreate, PayrollUpdate, PayrollResponse
from ..schemas.notification import NotificationCreate
from ..utils import require_hr, require_self_or_hr

router = APIRouter(
    prefix="/payroll",
    tags=["Payroll"]
)

@router.post("/create", response_model=PayrollResponse)
def create_payroll(payroll: PayrollCreate, db: Session = Depends(get_db), current_user: User = Depends(require_hr)):
    # Check if user exists
    user = db.query(User).filter(User.id == payroll.user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    # Optionally, check if payroll for this user and month already exists
    existing = db.query(Payroll).filter(
        Payroll.user_id == payroll.user_id,
        Payroll.month == payroll.month
    ).first()
    if existing:
        raise HTTPException(status_code=400, detail="Payroll for this user and month already exists")
    db_payroll = Payroll(
        user_id=payroll.user_id,
        basic_salary=payroll.basic_salary,
        allowances=payroll.allowances,
        deductions=payroll.deductions,
        net_salary=payroll.net_salary,
        month=payroll.month
    )
    db.add(db_payroll)
    db.commit()
    db.refresh(db_payroll)
    return db_payroll

@router.get("/me/{user_id}", response_model=list[PayrollResponse])
def get_payroll_by_user(user_id: int, db: Session = Depends(get_db), current_user: User = Depends(require_self_or_hr)):
    payrolls = db.query(Payroll).filter(Payroll.user_id == user_id).all()
    return payrolls

@router.get("/all", response_model=list[PayrollResponse])
def get_all_payrolls(db: Session = Depends(get_db), current_user: User = Depends(require_hr)):
    payrolls = db.query(Payroll).all()
    return payrolls

@router.put("/update/{payroll_id}", response_model=PayrollResponse)
def update_payroll(payroll_id: int, payroll_update: PayrollUpdate, db: Session = Depends(get_db), current_user: User = Depends(require_hr)):
    db_payroll = db.query(Payroll).filter(Payroll.id == payroll_id).first()
    if not db_payroll:
        raise HTTPException(status_code=404, detail="Payroll not found")
    update_data = payroll_update.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_payroll, key, value)
    # Create notification for the user that their payroll has been updated
    notification_msg = f"Your payroll for month {db_payroll.month} has been updated."
    notification = Notification(user_id=db_payroll.user_id, message=notification_msg)
    db.add(notification)
    db.commit()
    db.refresh(db_payroll)
    return db_payroll
