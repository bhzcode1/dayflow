from pydantic import BaseModel, field_validator

class UserCreate(BaseModel):
    name: str
    email: str
    password: str
    role: str
    department: str
    employee_id: str

    @field_validator('password')
    def password_strength(cls, value):
        # Check length
        if len(value) < 8:
            raise ValueError('Password must be at least 8 characters long')
        # Check for at least one uppercase
        if not any(c.isupper() for c in value):
            raise ValueError('Password must contain at least one uppercase letter')
        # Check for at least one lowercase
        if not any(c.islower() for c in value):
            raise ValueError('Password must contain at least one lowercase letter')
        # Check for at least one digit
        if not any(c.isdigit() for c in value):
            raise ValueError('Password must contain at least one digit')
        return value

class UserLogin(BaseModel):
    email: str
    password: str
