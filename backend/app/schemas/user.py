from pydantic import BaseModel, EmailStr, field_validator
from datetime import datetime


def _lower_email(v: str) -> str:
    return v.strip().lower()


class UserCreate(BaseModel):
    name: str
    email: EmailStr
    password: str

    _email = field_validator("email")(lambda cls, v: _lower_email(v))


class UserOut(BaseModel):
    id: int
    name: str
    email: EmailStr
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class LoginRequest(BaseModel):
    email: EmailStr
    password: str

    _email = field_validator("email")(lambda cls, v: _lower_email(v))
