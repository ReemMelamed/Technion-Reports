from fastapi import APIRouter, Depends, Request
from fastapi.responses import RedirectResponse, JSONResponse
from fastapi.templating import Jinja2Templates
from sqlmodel import Session, select
from sqlalchemy import func

from app.core.db import get_session
from app.models import Report, Course
from app.utils.validation import ensure_course_code

router = APIRouter(tags=["courses"])

templates = Jinja2Templates(directory="templates")


@router.get("/courses")
def courses_index(request: Request, q: str | None = None, session: Session = Depends(get_session)):
    # If exact 8-digit course code is provided, go directly to course page
    if q:
        q_str = (q or "").strip()
        try:
            ensure_course_code(q_str)
            return RedirectResponse(url=f"/courses/{q_str}")
        except Exception:
            pass

    # Build report counts once
    report_rows = session.exec(select(Report.course, func.count(Report.id)).group_by(Report.course)).all()
    counts = {c: int(cnt) for c, cnt in report_rows if c}

    if q:
        # Ranked suggestions view (by code/name substring position, then by count desc)
        q_lower = q.lower().strip()
        course_rows = session.exec(select(Course)).all()
        matches = []
        for course in course_rows:
            code = course.code
            name = course.name or ""
            code_lower = code.lower()
            name_lower = name.lower()
            pos_code = code_lower.find(q_lower)
            pos_name = name_lower.find(q_lower) if name_lower else -1
            if pos_code == -1 and pos_name == -1:
                continue
            if pos_code != -1:
                primary_pos = pos_code
                match_type = "code"
            else:
                primary_pos = pos_name
                match_type = "name"
            matches.append({
                "code": code,
                "name": name,
                "count": counts.get(code, 0),
                "pos": primary_pos,
                "match_type": match_type,
            })
        matches.sort(key=lambda m: (m["pos"], -m["count"], 0 if m["match_type"] == "code" else 1, m["code"]))
        # Show top N (reasonable)
        items = matches[:100]
    else:
        # Default aggregated view: only courses with reports, sorted by count desc, then code
        items = [
            {"code": c or "", "count": int(count or 0)}
            for c, count in report_rows if c
        ]
        items.sort(key=lambda x: (-x["count"], x["code"]))

    return templates.TemplateResponse("courses.html", {"request": request, "items": items, "q": q or ""})


@router.get("/api/courses/suggest")
def course_suggestions(q: str, limit: int = 10, session: Session = Depends(get_session)):
    """Return course suggestions ranked by earliest substring match position, then by report count (desc).

    Ranking logic:
    1. Find courses whose code or name contains the query (case-insensitive) or whose code starts with it.
    2. Compute position of query in code/name (start=0 best). Prefer code matches over name matches when tie on position.
    3. Order by position asc, then report count desc, then code asc.
    """
    q = (q or "").strip()
    if not q:
        return JSONResponse([])

    # Fetch minimal set of courses (naive implementation first; can optimize later)
    # Build report counts per course to enrich suggestions
    report_rows = session.exec(select(Report.course, func.count(Report.id)).group_by(Report.course)).all()
    counts = {c: int(cnt) for c, cnt in report_rows if c}

    course_rows = session.exec(select(Course)).all()
    q_lower = q.lower()
    matches = []
    for course in course_rows:
        code = course.code
        name = course.name or ""
        code_lower = code.lower()
        name_lower = name.lower()
        pos_code = code_lower.find(q_lower)
        pos_name = name_lower.find(q_lower) if name_lower else -1
        if pos_code == -1 and pos_name == -1:
            continue
        # Determine primary position and match type
        if pos_code != -1:
            primary_pos = pos_code
            match_type = "code"
        else:
            primary_pos = pos_name
            match_type = "name"
        matches.append({
            "code": code,
            "name": name,
            "faculty": course.faculty,
            "count": counts.get(code, 0),
            "pos": primary_pos,
            "match_type": match_type,
        })

    # Sort by position asc, report count desc, match_type (code first), then code
    matches.sort(key=lambda m: (m["pos"], -m["count"], 0 if m["match_type"] == "code" else 1, m["code"]))
    return JSONResponse(matches[:limit])


@router.get("/courses/{course_code}")
def course_detail(course_code: str, request: Request, session: Session = Depends(get_session)):
    ensure_course_code(course_code)
    course_obj = session.get(Course, course_code)
    reports = session.exec(select(Report).where(Report.course == course_code)).all()
    view = [
        {
            "id": r.id,
            "event_date": r.event_date.date().isoformat(),
            "description": r.description,
            "anonymity_level": r.anonymity_level,
            "lecturer_name": r.lecturer_name,
        }
        for r in reports
    ]
    return templates.TemplateResponse(
        "course_detail.html",
        {
            "request": request,
            "course": course_code,
            "course_name": getattr(course_obj, "name", None),
            "reports": view,
            "count": len(view),
        },
    )
