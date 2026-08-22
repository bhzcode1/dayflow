from ..database import Base
from sqlalchemy import Column, Integer, String, Date, ForeignKey
from sqlalchemy.orm import relationship

class EmployeeProfile(Base):
    __tablename__ = "employee_profiles"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, unique=True)
    employee_id = Column(String, nullable=False, unique=True)
    phone = Column(String, nullable=True)
    address = Column(String, nullable=True)
    designation = Column(String, nullable=True)
    joining_date = Column(Date, nullable=True)
    profile_picture = Column(String, nullable=True)  # URL or path
    salary_structure = Column(String, nullable=True)

    # Optional relationship to User model
    user = relationship("User")
