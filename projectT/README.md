# Technion Course Political Pressure Reporting Platform (Python/FastAPI)

Internal accountability platform for confidential report intake and review. Not for public exposure.

## Tech
- FastAPI, SQLModel, PostgreSQL
- MinIO/AWS S3 (boto3), Jinja2
- Auth: JWT, bcrypt; Rate limiting; CORS
- Docker + docker-compose; pytest

## Setup (local)
1. Create and activate a Python 3.11+ venv.
2. `pip install -r requirements.txt`
3. Copy `.env.example` to `.env` and adjust values. For local dev without Docker, you may point `DATABASE_URL` to SQLite (e.g., `sqlite:///./dev.db`).
4. Run the app:

```bash
uvicorn app.main:app --reload
```

UI form at `/reports/new`.

## Docker services
Start Postgres and MinIO:

```bash
docker compose up -d db minio
```

## Security and ethics
See `security.md`. Purpose is internal accountability only. Do not publicly expose reports or identities.

Anonymity and privacy:
- Anonymous submissions: no contact details are stored.
- Identified submissions: if contact is provided, it is hashed with a secret pepper and the raw value is discarded.
- Aggregated course pages do not expose reporter identities.

## Tests

```bash
pytest -q
```

## Notes
- Evidence upload and reCAPTCHA hooks exist but are not fully wired in Stage 1.
- Seed an admin by setting `ADMIN_EMAIL` and `ADMIN_PASSWORD` in `.env`.
