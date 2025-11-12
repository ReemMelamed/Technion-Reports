from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class ReportCreate(BaseModel):
    event_date: datetime
    course: str
    description: str
    anonymity_level: str
    lecturer_name: Optional[str] = None
    reporter_contact: Optional[str] = None


class ReportRead(BaseModel):
    id: int
    message: str


class LoginRequest(BaseModel):
    email: str
    password: str


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class TokenData(BaseModel):
    sub: Optional[str] = None


class UserCreate(BaseModel):
    name: str
    email: str
    password: str
    role: str = "user"


class UserRead(BaseModel):
    id: int
    name: str
    email: str
    role: str
