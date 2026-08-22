from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .routes import auth, attendance, leave, dashboard, ai, admin_leave, admin_attendance, reports, employee_profile, payroll
from .database import Base, engine
from .models.user import User  # Import User model to register it with Base

app = FastAPI(title="DayFlow HRMS API")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create all tables in the database (if they don't exist)
Base.metadata.create_all(bind=engine)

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