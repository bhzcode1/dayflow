from typing import Literal, Optional

from pydantic import BaseModel, EmailStr, Field, field_validator


class UserCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    role: Literal["Employee", "HR"] = "Employee"
    department: str = Field(default="General", max_length=100)
    employee_id: str = Field(min_length=1, max_length=50)
    invite_code: Optional[str] = Field(default=None, max_length=200)

    @field_validator("role", mode="before")
    @classmethod
    def normalise_role(cls, value):
        return {"hr": "HR", "employee": "Employee"}.get(str(value).lower(), value)

    @field_validator("password")
    @classmethod
    def password_strength(cls, value):
        if not any(c.isupper() for c in value):
            raise ValueError("Password must contain at least one uppercase letter")
        if not any(c.islower() for c in value):
            raise ValueError("Password must contain at least one lowercase letter")
        if not any(c.isdigit() for c in value):
            raise ValueError("Password must contain at least one digit")
        return value


class UserLogin(BaseModel):
    email: str = Field(max_length=320)
    password: str = Field(max_length=128)


class UserResponse(BaseModel):
    id: int
    name: Optional[str]
    email: str
    role: Literal["hr", "employee"]
    department: Optional[str]
    employee_id: Optional[str]


class LoginResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse
