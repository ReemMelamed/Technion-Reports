from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from slowapi import Limiter
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware
from slowapi import _rate_limit_exceeded_handler

from app.routes import reports, auth, admin
from app.routes import courses as courses_routes
from app.core.db import init_db, get_session, engine
from app.core.config import settings
from app.core.security import get_password_hash
from app.models import User
from sqlmodel import select

app = FastAPI(title="Technion Reports Platform")

# Rate limiting
limiter = Limiter(key_func=get_remote_address, default_limits=["100/hour"])  # tune appropriately
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
app.add_middleware(SlowAPIMiddleware)

# CORS (adjust origins as needed)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Templates & static
templates = Jinja2Templates(directory="templates")
app.mount("/static", StaticFiles(directory="static"), name="static")


@app.on_event("startup")
def startup():
    init_db()
    # Optional: seed admin for local dev/testing
    if settings.ADMIN_EMAIL and settings.ADMIN_PASSWORD:
        from sqlmodel import Session
        with Session(engine) as session:
            existing = session.exec(select(User).where(User.email == settings.ADMIN_EMAIL)).first()
            if not existing:
                user = User(
                    name="Admin",
                    email=settings.ADMIN_EMAIL,
                    password_hash=get_password_hash(settings.ADMIN_PASSWORD),
                    role="admin",
                )
                session.add(user)
                session.commit()


@app.get("/reports/new")
def new_report_form(request: Request):
    return templates.TemplateResponse("new_report.html", {"request": request})


@app.get("/privacy")
def privacy_page(request: Request):
    return templates.TemplateResponse("privacy.html", {"request": request})


@app.get("/")
def home(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})


app.include_router(reports.router)
app.include_router(auth.router)
app.include_router(admin.router)
app.include_router(courses_routes.router)
