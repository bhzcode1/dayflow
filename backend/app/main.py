import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .routes import auth, attendance, leave, dashboard, ai, admin_leave, admin_attendance, reports, employee_profile, payroll
from .database import Base, SessionLocal, engine
from .models.user import User  # Import User model to register it with Base
from .security import hash_password, is_hashed

app = FastAPI(title="DayFlow HRMS API")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in os.getenv("CORS_ORIGINS", "*").split(",")],
    allow_credentials=False,  # sign-in uses a bearer token, not cookies
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create all tables in the database (if they don't exist)
Base.metadata.create_all(bind=engine)


def hash_plain_text_passwords():
    """Upgrade accounts created before passwords were hashed."""
    with SessionLocal() as db:
        for user in db.query(User).all():
            if user.password and not is_hashed(user.password):
                user.password = hash_password(user.password)
        db.commit()


hash_plain_text_passwords()

app.include_router(auth.router)
app.include_router(attendance.router)
app.include_router(leave.router)
app.include_router(dashboard.router)
app.include_router(ai.router)
app.include_router(admin_leave.router)
app.include_router(admin_attendance.router)
app.include_router(reports.router)
app.include_router(employee_profile.router)
app.include_router(payroll.router)

@app.get("/")
def home():
    return {
        "message": "DayFlow HRMS API is running"
    }

@app.get("/health")
def health_check():
    return {
        "status": "ok"
    }