import json
import os
import sys
from sqlmodel import Session, select

# Ensure project root is on sys.path
CURRENT_DIR = os.path.dirname(__file__)
PROJECT_ROOT = os.path.abspath(os.path.join(CURRENT_DIR, os.pardir))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from app.core.db import engine
from app.models import Course
from app.utils.course_catalog import load_courses_from_json

PATH = "courses.json"


def upsert_courses():
    total = 0
    created = 0
    updated = 0
    with Session(engine) as session:
        for entry in load_courses_from_json(PATH):
            total += 1
            code = entry["code"]
            name = entry.get("name")
            faculty = entry.get("faculty")
            syllabus = entry.get("syllabus")
            schedule = entry.get("schedule")

            existing = session.get(Course, code)
            if existing:
                changed = False
                if existing.name != name:
                    existing.name = name; changed = True
                if existing.faculty != faculty:
                    existing.faculty = faculty; changed = True
                if existing.syllabus != syllabus:
                    existing.syllabus = syllabus; changed = True
                # store schedule as JSON text (preserve unicode)
                import json as _json
                new_schedule_json = _json.dumps(schedule, ensure_ascii=False) if schedule is not None else None
                if existing.schedule_json != new_schedule_json:
                    existing.schedule_json = new_schedule_json; changed = True
                if changed:
                    updated += 1
            else:
                import json as _json
                schedule_json = _json.dumps(schedule, ensure_ascii=False) if schedule is not None else None
                course = Course(
                    code=code,
                    name=name,
                    faculty=faculty,
                    syllabus=syllabus,
                    schedule_json=schedule_json,
                )
                session.add(course)
                created += 1
        session.commit()
    return {"total": total, "created": created, "updated": updated}


if __name__ == "__main__":
    # Ensure tables exist before import
    from app.core.db import init_db
    init_db()
    stats = upsert_courses()
    print(f"Imported courses: total={stats['total']} created={stats['created']} updated={stats['updated']}")
