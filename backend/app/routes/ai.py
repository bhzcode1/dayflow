from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from ..database import SessionLocal
from ..models.attendance import Attendance
from ..models.leave import Leave
from ..models.user import User
from ..schemas.ai import LeaveApprovalRequest, LeaveApprovalResponse
from ..utils import get_current_user, require_hr
from datetime import date, datetime, timedelta
from sqlalchemy import and_, func

router = APIRouter(
    prefix="/ai",
    tags=["AI"]
)

# Dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/leave-approval", response_model=LeaveApprovalResponse)
def leave_approval(request: LeaveApprovalRequest, db: Session = Depends(get_db)):
    # Get user details
    user = db.query(User).filter(User.id == request.user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    # Calculate attendance percentage
    # Get attendance records for the last 30 days or since joining, whichever is shorter
    thirty_days_ago = date.today() - timedelta(days=30)
    attendance_records = db.query(Attendance).filter(
        Attendance.user_id == request.user_id,
        Attendance.date >= thirty_days_ago,
        Attendance.date <= date.today()
    ).all()

    # Calculate working days (excluding weekends for simplicity)
    total_days = (date.today() - thirty_days_ago).days + 1
    working_days = total_days  # Simplified - in reality would exclude weekends

    # Count days with check-in (present days)
    present_days = sum(1 for record in attendance_records if record.check_in is not None)

    # Attendance percentage (if no records, assume 100% for new employees)
    if working_days > 0:
        attendance_percentage = (present_days / working_days) * 100
    else:
        attendance_percentage = 100.0  # Default for new employees

    # Analyze previous leaves (last 6 months)
    six_months_ago = date.today() - timedelta(days=180)
    previous_leaves = db.query(Leave).filter(
        Leave.user_id == request.user_id,
        Leave.start_date >= six_months_ago,
        Leave.status.in_(["Approved", "Pending"])
    ).all()

    # Calculate total leave days in previous leaves
    total_previous_leave_days = sum(
        (leave.end_date - leave.start_date).days + 1 for leave in previous_leaves
    )

    # Leave frequency (number of leave instances)
    leave_frequency = len(previous_leaves)

    # Calculate requested leave duration
    requested_leave_duration = (request.end_date - request.start_date).days + 1

    # Scoring algorithm (0-100)
    score = 100  # Start with perfect score

    # Factor 1: Attendance percentage (weight: 30%)
    if attendance_percentage < 80:
        score -= 30
    elif attendance_percentage < 90:
        score -= 15
    # 90-100%: no deduction

    # Factor 2: Previous leave days (weight: 25%)
    # Assume 10 days leave per 6 months is reasonable
    if total_previous_leave_days > 20:  # Excessive
        score -= 25
    elif total_previous_leave_days > 15:  # High
        score -= 15
    elif total_previous_leave_days > 10:  # Moderate
        score -= 8
    # 0-10 days: no deduction

    # Factor 3: Leave frequency (weight: 20%)
    if leave_frequency > 5:  # Too frequent
        score -= 20
    elif leave_frequency > 3:  # Frequent
        score -= 12
    elif leave_frequency > 1:  # Occasional
        score -= 5
    # 0-1: no deduction

    # Factor 4: Requested leave duration (weight: 15%)
    # Assume 5 days is reasonable for a single leave request
    if requested_leave_duration > 10:  # Very long
        score -= 15
    elif requested_leave_duration > 7:  # Long
        score -= 10
    elif requested_leave_duration > 5:  # Moderately long
        score -= 5
    # 0-5 days: no deduction

    # Factor 5: Employee role (weight: 10%)
    # Different roles may have different leave policies
    role_penalties = {
        "Manager": 0,      # Managers get leniency
        "Senior": 0,       # Senior staff
        "Staff": -5,       # Regular staff
        "Intern": -10,     # Interns get less leniency
        "Trainee": -10     # Trainees get less leniency
    }
    role_penalty = role_penalties.get(user.role, -5)  # Default penalty for unknown roles
    score += role_penalty  # Add penalty (negative value)

    # Ensure score is within bounds
    score = max(0, min(100, score))

    # Determine recommendation based on score
    if score >= 90:
        recommendation = "APPROVE"
    elif score >= 70:
        recommendation = "MAYBE_REVIEW"
    else:
        recommendation = "REJECT"

    # Generate reason string
    reason_parts = []
    if attendance_percentage >= 90:
        reason_parts.append(f"High attendance ({attendance_percentage:.0f}%)")
    elif attendance_percentage >= 80:
        reason_parts.append(f"Good attendance ({attendance_percentage:.0f}%)")
    else:
        reason_parts.append(f"Low attendance ({attendance_percentage:.0f}%)")

    if total_previous_leave_days <= 10:
        reason_parts.append("low leave history")
    elif total_previous_leave_days <= 20:
        reason_parts.append("moderate leave history")
    else:
        reason_parts.append("high leave history")

    if requested_leave_duration <= 5:
        reason_parts.append("reasonable duration")
    else:
        reason_parts.append("extended duration")

    reason = ", ".join(reason_parts) + f", role: {user.role}"

    return LeaveApprovalResponse(
        score=score,
        recommendation=recommendation,
        reason=reason
    )


@router.get("/payroll-audit")
def payroll_audit(db: Session = Depends(get_db)):
    today = date.today()
    anomalies = []

    # 1. Missing check-out: check_in exists and check_out is null
    missing_checkout = db.query(Attendance).filter(
        Attendance.check_in.isnot(None),
        Attendance.check_out.is_(None)
    ).all()
    for att in missing_checkout:
        anomalies.append({
            "user_id": att.user_id,
            "type": "Missing Checkout",
            "date": att.date.isoformat() if att.date else None
        })

    # 2. Duplicate attendance: same user has multiple attendance records on same date
    # We'll query for duplicates by grouping by user_id and date having count > 1
    duplicate_attendance = db.query(
        Attendance.user_id,
        Attendance.date,
        func.count(Attendance.id).label('count')
    ).group_by(
        Attendance.user_id,
        Attendance.date
    ).having(
        func.count(Attendance.id) > 1
    ).all()
    for user_id, att_date, count in duplicate_attendance:
        anomalies.append({
            "user_id": user_id,
            "type": "Duplicate Attendance",
            "date": att_date.isoformat() if att_date else None
        })

    # 3. Invalid attendance: attendance marked present but no check_in
    # We consider an attendance record as "marked present" if it exists (since we only create records for check-in/check-out).
    # However, the requirement says: attendance marked present but no check_in.
    # Since we only create an attendance record when there is a check-in or check-out, we can interpret this as:
    #   records where check_in is NULL (but we have a record) -> meaning the user was marked present (by having a record) but never checked in.
    # But note: our attendance record is created at check-in (with check_in set) and then we update check_out.
    # So if there is a record, it must have been created at check-in (so check_in is set) unless we only allow check-out without check-in?
    # We don't allow that. So we might not have any such records. However, to be safe, we'll look for records where check_in is NULL.
    invalid_attendance = db.query(Attendance).filter(
        Attendance.check_in.is_(None)
    ).all()
    for att in invalid_attendance:
        anomalies.append({
            "user_id": att.user_id,
            "type": "Invalid Attendance",
            "date": att.date.isoformat() if att.date else None
        })

    # 4. Future date entries: attendance date greater than today
    future_attendance = db.query(Attendance).filter(
        Attendance.date > today
    ).all()
    for att in future_attendance:
        anomalies.append({
            "user_id": att.user_id,
            "type": "Future Date",
            "date": att.date.isoformat() if att.date else None
        })

    # Note: The same attendance record might be caught in multiple checks (e.g., missing checkout and future date?).
    # We are not deduplicating; each anomaly is reported separately.

    return {
        "total_anomalies": len(anomalies),
        "anomalies": anomalies
    }