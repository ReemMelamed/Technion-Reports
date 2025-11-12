from datetime import datetime
from fastapi import APIRouter, Form, UploadFile, HTTPException, Depends
from sqlmodel import Session, select

import hashlib
from app.models import Report
from app.core.db import engine, get_session
from app.utils.validation import ensure_course_code, ensure_not_empty
from app.core.config import settings

router = APIRouter(prefix="/api/reports", tags=["reports"])


@router.post("/")
async def create_report(
    event_date: datetime = Form(...),
    course: str = Form(...),
    description: str = Form(...),
    lecturer_name: str = Form(...),
    nickname: str = Form(...),
    evidence: UploadFile | None = None,
    session: Session = Depends(get_session),
):
    ensure_course_code(course)
    ensure_not_empty(description, "description")
    ensure_not_empty(lecturer_name, "lecturer_name")
    ensure_not_empty(nickname, "nickname")
    # No reporter contact is collected; all reports are stored as anonymous.
    reporter_contact = None
    reporter_contact_hash = None
    anonymity_level = "anonymous"
    report = Report(
        event_date=event_date,
        course=course,
        description=description,
        anonymity_level=anonymity_level,
        lecturer_name=lecturer_name,
        nickname=nickname,
        reporter_contact=reporter_contact,
        reporter_contact_hash=reporter_contact_hash,
    )
    session.add(report)
    session.commit()
    session.refresh(report)
    return {"message": "Report submitted successfully", "id": report.id}


@router.get("/courses")
def list_courses(session: Session = Depends(get_session)):
    """Return aggregated counts of reports per 8-digit course code."""
    results = session.exec(select(Report.course)).all()
    counts: dict[str, int] = {}
    for c in results:
        if c:
            counts[c] = counts.get(c, 0) + 1
    # Sort by count desc then course code
    sorted_items = sorted(counts.items(), key=lambda x: (-x[1], x[0]))
    return {"courses": [{"course": k, "count": v} for k, v in sorted_items]}


@router.get("/courses/{course_code}")
def course_reports(course_code: str, session: Session = Depends(get_session)):
    ensure_course_code(course_code)
    reports = session.exec(select(Report).where(Report.course == course_code)).all()
    # Hide lecturer_name in this public aggregation surface; keep description.
    data = [
        {
            "id": r.id,
            "event_date": r.event_date.date().isoformat(),
            "description": r.description,
            "anonymity_level": r.anonymity_level,
        }
        for r in reports
    ]
    return {"course": course_code, "reports": data, "count": len(data)}
