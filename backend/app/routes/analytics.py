from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from ..database import get_db
from ..models.attendance import Attendance
from ..models.leave import Leave
from ..models.payroll import Payroll
from ..models.user import User
from ..utils import require_hr
from datetime import date

router = APIRouter(
    prefix="/analytics",
    tags=["Analytics"]
)

@router.get("/attendance")
def get_attendance_analytics(db: Session = Depends(get_db), current_user: User = Depends(require_hr)):
    """
    Get attendance analytics for today.
    Returns:
    - present_count
    - absent_count
    - half_day_count
    - leave_count
    """
    today = date.today()
    # We'll compute the status for each user for today using the same logic as in admin_attendance.py
    # But we can do it more efficiently by querying the attendance records and leave records.
    # However, for simplicity, we'll iterate over all users and compute the status.
    # Note: This might be slow for large number of users, but acceptable for a hackathon.
    users = db.query(User).all()
    present_count = 0
    absent_count = 0
    half_day_count = 0
    leave_count = 0
    for user in users:
        # Check attendance record
        att = db.query(Attendance).filter(
            Attendance.user_id == user.id,
            Attendance.date == today
        ).first()
        if att:
            status = att.status
        else:
            # No attendance record, check for approved leave
            leave = db.query(Leave).filter(
                Leave.user_id == user.id,
                Leave.status == "Approved",
                Leave.start_date <= today,
                Leave.end_date >= today
            ).first()
            if leave:
                status = "Leave"
            else:
                status = "Absent"
        if status == "Present":
            present_count += 1
        elif status == "Absent":
            absent_count += 1
        elif status == "Half-day":
            half_day_count += 1
        elif status == "Leave":
            leave_count += 1
    return {
        "present_count": present_count,
        "absent_count": absent_count,
        "half_day_count": half_day_count,
        "leave_count": leave_count
    }

@router.get("/leave")
def get_leave_analytics(db: Session = Depends(get_db), current_user: User = Depends(require_hr)):
    """
    Get leave analytics.
    Returns:
    - pending
    - approved
    - rejected
    """
    pending = db.query(Leave).filter(Leave.status == "Pending").count()
    approved = db.query(Leave).filter(Leave.status == "Approved").count()
    rejected = db.query(Leave).filter(Leave.status == "Rejected").count()
    return {
        "pending": pending,
        "approved": approved,
        "rejected": rejected
    }

@router.get("/payroll")
def get_payroll_analytics(db: Session = Depends(get_db), current_user: User = Depends(require_hr)):
    """
    Get payroll analytics.
    Returns:
    - total_employees
    - average_salary
    - highest_salary
    """
    # Total employees: count of distinct users that have a payroll record? Or all users?
    # The requirement says total_employees, we'll interpret as the number of employees that have received a payroll (i.e., have at least one payroll record).
    # But to be safe, we'll count the number of distinct users in the payroll table.
    total_employees = db.query(Payroll.user_id).distinct().count()
    # Average and highest salary: we'll consider the net_salary in the payroll records.
    # We'll compute the average and max of net_salary across all payroll records.
    # If there are no payroll records, we return 0.
    payrolls = db.query(Payroll.net_salary).all()
    if not payrolls:
        average_salary = 0.0
        highest_salary = 0.0
    else:
        salaries = [p[0] for p in payrolls]
        average_salary = sum(salaries) / len(salaries)
        highest_salary = max(salaries)
    return {
        "total_employees": total_employees,
        "average_salary": round(average_salary, 2),
        "highest_salary": round(highest_salary, 2)
    }