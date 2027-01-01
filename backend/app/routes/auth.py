import os
import secrets

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from ..database import get_db
from ..models.user import User
from ..schemas.user import LoginResponse, UserCreate, UserLogin, UserResponse
from ..security import create_access_token, hash_password, verify_password
from ..utils import get_current_user, is_hr

router = APIRouter(prefix="/auth", tags=["Auth"])


def describe(user: User) -> UserResponse:
    return UserResponse(
        id=user.id,
        name=user.name,
        email=user.email,
        role="hr" if is_hr(user) else "employee",
        department=user.department,
        employee_id=user.employee_id,
    )


def find_by_email(email: str, db: Session) -> User | None:
    return db.query(User).filter(func.lower(User.email) == email.strip().lower()).first()


def check_hr_invite(code: str | None) -> None:
    """HR accounts need the invite code from HR_INVITE_CODE. With no code set, HR sign-up is closed."""
    expected = os.getenv("HR_INVITE_CODE", "")
    if not expected or not secrets.compare_digest((code or "").encode(), expected.encode()):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="A valid HR invite code is required")


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def register_user(user: UserCreate, db: Session = Depends(get_db)):
    if user.role == "HR":
        check_hr_invite(user.invite_code)
    if find_by_email(user.email, db):
        raise HTTPException(status_code=400, detail="Email already registered")

    db_user = User(
        name=user.name.strip(),
        email=user.email.lower(),
        password=hash_password(user.password),
        role=user.role,
        department=user.department,
        employee_id=user.employee_id.strip(),
        is_verified=False,
    )
    db.add(db_user)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=400, detail="Email or employee ID already registered")
    db.refresh(db_user)
    return describe(db_user)


@router.post("/login", response_model=LoginResponse)
def login_user(credentials: UserLogin, db: Session = Depends(get_db)):
    user = find_by_email(credentials.email, db)
    if not verify_password(credentials.password, user.password if user else None):
        raise HTTPException(status_code=401, detail="Incorrect email or password")
    return LoginResponse(access_token=create_access_token(user.id), user=describe(user))


@router.get("/me", response_model=UserResponse)
def get_me(current_user: User = Depends(get_current_user)):
    return describe(current_user)
