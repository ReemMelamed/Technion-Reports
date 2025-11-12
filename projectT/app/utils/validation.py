from fastapi import HTTPException
import re


def ensure_not_empty(value: str, field_name: str):
    if not value or not value.strip():
        raise HTTPException(status_code=422, detail=f"{field_name} must not be empty")


COURSE_CODE_RE = re.compile(r"^\d{8}$")


def ensure_course_code(value: str):
    if not COURSE_CODE_RE.match(value or ""):
        raise HTTPException(status_code=422, detail="course must be an 8-digit course number")
    return value
