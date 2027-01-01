from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from ..database import get_db
from ..models.employee_profile import EmployeeProfile
from ..models.user import User
from ..schemas.employee_profile import EmployeeProfileCreate, EmployeeProfileUpdate, EmployeeProfileResponse
from ..utils import is_hr, require_hr, require_self_or_hr
from .admin_attendance import get_attendance_status
from datetime import date

# Employees can change these on their own profile. Everything else is set by HR.
EMPLOYEE_EDITABLE = {"phone", "address", "profile_picture"}

router = APIRouter(
    prefix="/profile",
    tags=["Profile"]
)

@router.get("/me/{user_id}", response_model=EmployeeProfileResponse)
def get_employee_profile(user_id: int, db: Session = Depends(get_db), current_user: User = Depends(require_self_or_hr)):
    profile = db.query(EmployeeProfile).filter(EmployeeProfile.user_id == user_id).first()
    if not profile:
        raise HTTPException(status_code=404, detail="Employee profile not found")
    return profile

@router.put("/update/{user_id}", response_model=EmployeeProfileResponse)
def update_employee_profile(user_id: int, profile_update: EmployeeProfileUpdate, db: Session = Depends(get_db), current_user: User = Depends(require_self_or_hr)):
    if not is_hr(current_user) and profile_update.model_fields_set - EMPLOYEE_EDITABLE:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only HR can change these fields")
    user = db.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    profile = db.query(EmployeeProfile).filter(EmployeeProfile.user_id == user_id).first()
    if profile:
        # Update existing profile
        update_data = profile_update.dict(exclude_unset=True)
        for key, value in update_data.items():
            setattr(profile, key, value)
    else:
        # Create new profile if not exists
        profile = EmployeeProfile(
            user_id=user_id,
            employee_id=profile_update.employee_id or user.employee_id,
            phone=profile_update.phone,
            address=profile_update.address,
            designation=profile_update.designation,
            joining_date=profile_update.joining_date,
            profile_picture=profile_update.profile_picture,
            salary_structure=profile_update.salary_structure
        )
        db.add(profile)
    db.commit()
    db.refresh(profile)
    return profile

@router.get("/employees", response_model=list[EmployeeProfileResponse])
def get_all_employees(db: Session = Depends(get_db), current_user: User = Depends(require_hr)):
    profiles = db.query(EmployeeProfile).all()
    return profiles

@router.get("/directory")
def get_directory(db: Session = Depends(get_db), current_user: User = Depends(require_hr)):
    """Every user with today's attendance status, including people without a profile yet."""
    today = date.today()
    return [
        {
            "id": user.id,
            "name": user.name,
            "email": user.email,
            "role": "hr" if is_hr(user) else "employee",
            "department": user.department,
            "status": get_attendance_status(user.id, today, db),
        }
        for user in db.query(User).order_by(User.name).all()
    ]
