from pydantic import BaseModel
from typing import Optional

class PayrollBase(BaseModel):
    user_id: int
    basic_salary: float
    allowances: float = 0.0
    deductions: float = 0.0
    net_salary: float
    month: str  # Format: YYYY-MM

class PayrollCreate(PayrollBase):
    pass

class PayrollUpdate(BaseModel):
    basic_salary: Optional[float] = None
    allowances: Optional[float] = None
    deductions: Optional[float] = None
    net_salary: Optional[float] = None
    month: Optional[str] = None

class PayrollResponse(PayrollBase):
    id: int

    class Config:
        from_attributes = True
