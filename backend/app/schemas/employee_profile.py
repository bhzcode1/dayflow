from pydantic import BaseModel
from datetime import date
from typing import Optional

class EmployeeProfileBase(BaseModel):
    employee_id: str
    phone: Optional[str] = None
    address: Optional[str] = None
    designation: Optional[str] = None
    joining_date: Optional[date] = None
    profile_picture: Optional[str] = None
    salary_structure: Optional[str] = None

class EmployeeProfileCreate(EmployeeProfileBase):
    pass

class EmployeeProfileUpdate(BaseModel):
    employee_id: Optional[str] = None
    phone: Optional[str] = None
    address: Optional[str] = None
    designation: Optional[str] = None
    joining_date: Optional[date] = None
    profile_picture: Optional[str] = None
    salary_structure: Optional[str] = None

class EmployeeProfileResponse(EmployeeProfileBase):
    id: int
    user_id: int

    class Config:
        from_attributes = True
