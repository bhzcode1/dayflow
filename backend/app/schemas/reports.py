from pydantic import BaseModel
from typing import Optional

class AttendanceReport(BaseModel):
    total_employees: int
    present_today: int
    absent_today: int
    attendance_percentage: float

class LeaveReport(BaseModel):
    total_leave_requests: int
    approved: int
    rejected: int
    pending: int

class PayrollReport(BaseModel):
    total_payroll_records: int
    total_payroll_amount: float
    highest_salary: float
    average_salary: float