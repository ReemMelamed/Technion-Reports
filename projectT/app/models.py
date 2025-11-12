from sqlmodel import SQLModel, Field
from typing import Optional
from datetime import datetime


class Report(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    event_date: datetime
    course: str
    lecturer_name: Optional[str] = None
    description: str
    anonymity_level: str
    nickname: Optional[str] = None
    reporter_contact: Optional[str] = None
    reporter_contact_hash: Optional[str] = None
    status: str = Field(default="pending")
    severity: Optional[str] = None


class User(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str
    email: str
    password_hash: str
    role: str


class AuditLog(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int
    action: str
    target_report_id: Optional[int] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    notes: Optional[str] = None


class Course(SQLModel, table=True):
    """Course catalog entry imported from courses.json.

    Fields kept minimal for now; schedule is stored as JSON text for flexibility.
    """
    code: str = Field(primary_key=True, index=True)
    name: Optional[str] = None
    faculty: Optional[str] = None
    syllabus: Optional[str] = None
    schedule_json: Optional[str] = None
