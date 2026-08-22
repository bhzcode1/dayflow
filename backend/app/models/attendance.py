from ..database import Base
from sqlalchemy import Column, Integer, DateTime, Date, String, ForeignKey
from sqlalchemy.sql import func

class Attendance(Base):
    __tablename__ = "attendances"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    check_in = Column(DateTime, nullable=True)
    check_out = Column(DateTime, nullable=True)
    date = Column(Date, nullable=False)
    status = Column(String, nullable=False, default="Absent")  # Present, Absent, Half-day, Leave