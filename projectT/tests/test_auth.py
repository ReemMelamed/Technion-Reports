import os
os.environ["DATABASE_URL"] = "sqlite:///./test_auth.db"
os.environ["JWT_SECRET"] = "testsecret"
os.environ["S3_ENDPOINT"] = "http://localhost:9000"
os.environ["S3_BUCKET"] = "reports"
os.environ["RECAPTCHA_KEY"] = "test"

from fastapi.testclient import TestClient
from sqlmodel import select, Session

from app.main import app
from app.core.db import engine
from app.core.security import get_password_hash
from app.models import User

client = TestClient(app)


def setup_user():
    with Session(engine) as session:
        # Clear existing users for a clean test
        existing_users = session.exec(select(User)).all()
        for u in existing_users:
            session.delete(u)
        session.commit()
        user = User(name="Tester", email="tester@example.com", password_hash=get_password_hash("password"), role="admin")
        session.add(user)
        session.commit()


def test_login_issues_token():
    with TestClient(app) as client:
        setup_user()
        resp = client.post("/api/auth/login", data={"username": "tester@example.com", "password": "password"})
        assert resp.status_code == 200, resp.text
        data = resp.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"
