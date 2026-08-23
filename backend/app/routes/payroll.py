from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from ..database import get_db
from ..models.payroll import Payroll
from ..models.user import User
from ..models.notification import Notification
from ..schemas.payroll import PayrollCreate, PayrollUpdate, PayrollResponse
from ..schemas.notification import NotificationCreate
from ..utils import require_hr, get_current_user

router = APIRouter(
    prefix="/payroll",
    tags=["Payroll"]
)

@router.post("/create", response_model=PayrollResponse)
def create_payroll(payroll: PayrollCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    # Check if user exists (current_user is already validated)
    user_id = current_user.id
    # Optionally, check if payroll for this user and month already exists
    existing = db.query(Payroll).filter(
        Payroll.user_id == user_id,
        Payroll.month == payroll.month
    ).first()
    if existing:
        raise HTTPException(status_code=400, detail="Payroll for this user and month already exists")
    db_payroll = Payroll(
        user_id=user_id,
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
def get_payroll_by_user(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    payrolls = db.query(Payroll).filter(Payroll.user_id == current_user.id).all()
    return payrolls

@router.get("/all", response_model=list[PayrollResponse])
def get_all_payrolls(db: Session = Depends(get_db), current_user: User = Depends(require_hr)):
    payrolls = db.query(Payroll).all()
    return payrolls

@router.put("/update/{payroll_id}", response_model=PayrollResponse)
def update_payroll(payroll_id: int, payroll_update: PayrollUpdate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    db_payroll = db.query(Payroll).filter(Payroll.id == payroll_id).first()
    if not db_payroll:
        raise HTTPException(status_code=404, detail="Payroll not found")
    # Check if the current user is authorized to update this payroll
    if db_payroll.user_id != current_user.id and current_user.role != "HR":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to update this payroll")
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
