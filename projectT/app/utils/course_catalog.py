import json
from typing import Dict, Iterator, Any, Optional

# Hebrew keys commonly found in the JSON
KEY_CODE_HE = "מספר מקצוע"
KEY_NAME_HE = "שם מקצוע"
KEY_FACULTY_HE = "פקולטה"
KEY_SYLLABUS_HE = "סילבוס"


def _normalize_code(raw: Any) -> Optional[str]:
    if raw is None:
        return None
    s = str(raw).strip()
    # Some sources may provide numeric; ensure it's zero-padded if shorter than 8
    if s.isdigit() and len(s) <= 8:
        s = s.zfill(8)
    # Accept only exactly 8 digits
    if len(s) == 8 and s.isdigit():
        return s
    return None


def iter_normalized_courses(data: Any) -> Iterator[Dict[str, Any]]:
    """Yield normalized course dicts from parsed JSON data.

    Expected input shape: list[ { "general": { ... }, "schedule": [...] }, ... ]
    """
    if not isinstance(data, list):
        return
    for item in data:
        general = (item or {}).get("general", {}) or {}
        schedule = (item or {}).get("schedule", None)

        # Try Hebrew keys first, then English fallbacks
        code = _normalize_code(
            general.get(KEY_CODE_HE)
            or general.get("code")
            or general.get("course_code")
        )
        if not code:
            continue

        name = (
            general.get(KEY_NAME_HE)
            or general.get("name")
            or general.get("course_name")
        )
        faculty = (
            general.get(KEY_FACULTY_HE)
            or general.get("faculty")
        )
        syllabus = (
            general.get(KEY_SYLLABUS_HE)
            or general.get("syllabus")
        )

        yield {
            "code": code,
            "name": name,
            "faculty": faculty,
            "syllabus": syllabus,
            "schedule": schedule,
        }


def load_courses_from_json(path: str) -> Iterator[Dict[str, Any]]:
    """Load courses.json and yield normalized entries one by one."""
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    yield from iter_normalized_courses(data)
