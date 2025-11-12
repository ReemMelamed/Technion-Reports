import os, sys
CURRENT_DIR = os.path.dirname(__file__)
PROJECT_ROOT = os.path.abspath(os.path.join(CURRENT_DIR, os.pardir))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from sqlmodel import Session, select
from app.core.db import engine
from app.models import Course

with Session(engine) as s:
    rows = s.exec(select(Course.code)).all()
    print(len(rows))
