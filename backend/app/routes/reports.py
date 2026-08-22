from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from ..database import SessionLocal
from ..models.attendance import Attendance
from ..models.leave import Leave
from ..models.user import User
from ..models.payroll import Payroll
from datetime import date, datetime
from sqlalchemy import func, and_, or_
from ..schemas.reports import AttendanceReport, LeaveReport, PayrollReport

router = APIRouter(
    prefix="/reports",
    tags=["Reports"]
)

# Dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.get("/attendance", response_model=AttendanceReport)
def get_attendance_report(db: Session = Depends(get_db)):
    """
    Get attendance summary statistics.
    """
    today = date.today()

    # Total users
    total_users = db.query(User).count()

    # Today's attendance status for each user
    present_today = 0
    absent_today = 0

    users = db.query(User).all()
    for user in users:
        # Check for approved leave today
        leave = db.query(Leave).filter(
            Leave.user_id == user.id,
            Leave.status == "Approved",
            Leave.start_date <= today,
            Leave.end_date >= today
        ).first()
        if leave:
            # User is on leave today, so not present and not absent (they are on leave)
            # We do not count them as absent or present for today's attendance.
            # But note: the requirement for absent today might be those who are not present and not on leave?
            # Let's clarify:
            #   present_today: employees who checked in today and have not checked out? or have a valid attendance record?
            #   absent today: employees who are not present today and not on leave.
            # We'll adjust:
            #   We are iterating over users and checking:
            #       if they have an approved leave today -> they are on leave, so we skip (do not count as present or absent).
            #   Then, for the rest, we check attendance.
            continue

        # Get the most recent attendance record for the user today
        att = db.query(Attendance).filter(
            Attendance.user_id == user.id,
            Attendance.date == today
        ).order_by(Attendance.id.desc()).first()

        if att is None:
            absent_today += 1
        else:
            if att.check_in is not None:
                if att.check_out is not None:
                    present_today += 1
                else:
                    # Checked in but not checked out -> consider as present? or half day?
                    # For the purpose of attendance percentage, we might consider them as present.
                    # But the requirement does not specify half day. Let's count them as present.
                    present_today += 1
            else:
                # check_in is null -> invalid, treat as absent
                absent_today += 1

    # Calculate attendance percentage
    attendance_percentage = (present_today / total_users * 100) if total_users > 0 else 0.0

    return AttendanceReport(
        total_employees=total_users,
        present_today=present_today,
        absent_today=absent_today,
        attendance_percentage=round(attendance_percentage, 2)
    )

@router.get("/leaves", response_model=LeaveReport)
def get_leaves_report(db: Session = Depends(get_db)):
    """
    Get leaves summary statistics.
    """
    total_leave_requests = db.query(Leave).count()
    approved = db.query(Leave).filter(Leave.status == "Approved").count()
    rejected = db.query(Leave).filter(Leave.status == "Rejected").count()
    pending = db.query(Leave).filter(Leave.status == "Pending").count()

    return LeaveReport(
        total_leave_requests=total_leave_requests,
        approved=approved,
        rejected=rejected,
        pending=pending
    )

@router.get("/payroll", response_model=PayrollReport)
def get_payroll_report(db: Session = Depends(get_db)):
    """
    Get payroll summary statistics.
    """
    # Total payroll records
    total_payroll_records = db.query(Payroll).count()

    # Total payroll amount (sum of net_salary)
    total_payroll_amount = db.query(func.sum(Payroll.net_salary)).scalar() or 0.0

    # Highest salary (max of net_salary)
    highest_salary = db.query(func.max(Payroll.net_salary)).scalar() or 0.0

    # Average salary (avg of net_salary)
    average_salary = db.query(func.avg(Payroll.net_salary)).scalar() or 0.0

    return PayrollReport(
        total_payroll_records=total_payroll_records,
        total_payroll_amount=round(total_payroll_amount, 2),
        highest_salary=round(highest_salary, 2),
        average_salary=round(average_salary, 2)
    )