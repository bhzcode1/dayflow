from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from ..database import get_db
from ..models.employee_profile import EmployeeProfile
from ..models.user import User
from ..schemas.employee_profile import EmployeeProfileCreate, EmployeeProfileUpdate, EmployeeProfileResponse
from ..utils import require_hr, get_current_user
from datetime import date

router = APIRouter(
    prefix="/profile",
    tags=["Profile"]
)

@router.get("/me", response_model=EmployeeProfileResponse)
def get_employee_profile(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    profile = db.query(EmployeeProfile).filter(EmployeeProfile.user_id == current_user.id).first()
    if not profile:
        raise HTTPException(status_code=404, detail="Employee profile not found")
    return profile

@router.put("/update", response_model=EmployeeProfileResponse)
def update_employee_profile(profile_update: EmployeeProfileUpdate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    profile = db.query(EmployeeProfile).filter(EmployeeProfile.user_id == current_user.id).first()
    user_id = current_user.id
    if profile:
        # Update existing profile
        update_data = profile_update.dict(exclude_unset=True)
        for key, value in update_data.items():
            setattr(profile, key, value)
    else:
        # Create new profile if not exists
        # We need employee_id, which is required. If not provided in update, we cannot create.
        # So we require employee_id in the update for creation? But the requirement doesn't specify.
        # We'll assume that for creation, employee_id must be provided.
        if not profile_update.employee_id:
            raise HTTPException(status_code=400, detail="employee_id is required to create a profile")
        profile = EmployeeProfile(
            user_id=user_id,
            employee_id=profile_update.employee_id,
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
