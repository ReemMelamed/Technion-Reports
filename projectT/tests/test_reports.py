import os
os.environ["DATABASE_URL"] = "sqlite:///./test_reports.db"
os.environ["JWT_SECRET"] = "testsecret"
os.environ["S3_ENDPOINT"] = "http://localhost:9000"
os.environ["S3_BUCKET"] = "reports"
os.environ["RECAPTCHA_KEY"] = "test"

from fastapi.testclient import TestClient
from app.main import app


def test_create_report():
    with TestClient(app) as client:
        data = {
            "event_date": "2024-01-01",
            "course": "12345678",
            "lecturer_name": "Prof. Smith",
            "description": "Incident description",
            "nickname": "Student123",
        }
        resp = client.post("/api/reports/", data=data)
        assert resp.status_code == 200
        body = resp.json()
        assert body["message"] == "Report submitted successfully"
        assert isinstance(body["id"], int)
