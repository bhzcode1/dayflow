from fastapi import Depends, HTTPException, Header, status
from sqlalchemy.orm import Session
from .database import get_db
from .models.user import User

def get_current_user(
    x_user_id: int = Header(..., alias="X-User-ID"),
    db: Session = Depends(get_db)
):
    """
    Dependency to get the current user from the X-User-ID header.
    """
    user = db.query(User).filter(User.id == x_user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user

def require_hr(current_user: User = Depends(get_current_user)):
    """
    Dependency to ensure the current user is an HR role.
    """
    if current_user.role != "HR":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Insufficient permissions")
    return current_user

def require_employee(current_user: User = Depends(get_current_user)):
    """
    Dependency to ensure the current user is an employee (any authenticated user).
    """
    # In this system, any authenticated user is considered an employee.
    # If you want to restrict to non-HR roles, you can add a check here.
    return current_user