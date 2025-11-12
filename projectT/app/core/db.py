from sqlmodel import create_engine, SQLModel, Session
from sqlalchemy import text
from app.core.config import settings

engine = create_engine(settings.DATABASE_URL)


def _ensure_reporter_contact_hash_column() -> None:
    """Minimal migration: add reporter_contact_hash column if missing.

    Supports SQLite and Postgres. No-op if column exists.
    """
    with engine.connect() as conn:
        dialect = conn.dialect.name
        has_column = False
        try:
            if dialect == "sqlite":
                res = conn.exec_driver_sql("PRAGMA table_info(report)")
                cols = [row[1] for row in res.fetchall()]
                has_column = "reporter_contact_hash" in cols
            else:
                # Postgres / others via information_schema
                res = conn.exec_driver_sql(
                    """
                    SELECT 1 FROM information_schema.columns
                    WHERE table_name = 'report' AND column_name = 'reporter_contact_hash'
                    """
                )
                has_column = res.first() is not None
        except Exception:
            # If anything goes wrong, fail silently to avoid blocking startup
            has_column = True

        if not has_column:
            try:
                if dialect == "sqlite":
                    conn.exec_driver_sql("ALTER TABLE report ADD COLUMN reporter_contact_hash TEXT")
                else:
                    conn.exec_driver_sql("ALTER TABLE report ADD COLUMN reporter_contact_hash VARCHAR(255)")
            except Exception:
                # Ignore if concurrent or unsupported
                pass


def init_db() -> None:
    SQLModel.metadata.create_all(engine)
    _ensure_reporter_contact_hash_column()
    _ensure_nickname_column()


def _ensure_nickname_column() -> None:
    """Add nickname column if missing (lightweight migration)."""
    with engine.connect() as conn:
        dialect = conn.dialect.name
        has_column = False
        try:
            if dialect == "sqlite":
                res = conn.exec_driver_sql("PRAGMA table_info(report)")
                cols = [row[1] for row in res.fetchall()]
                has_column = "nickname" in cols
            else:
                res = conn.exec_driver_sql(
                    "SELECT 1 FROM information_schema.columns WHERE table_name='report' AND column_name='nickname'"
                )
                has_column = res.first() is not None
        except Exception:
            has_column = True
        if not has_column:
            try:
                if dialect == "sqlite":
                    conn.exec_driver_sql("ALTER TABLE report ADD COLUMN nickname TEXT")
                else:
                    conn.exec_driver_sql("ALTER TABLE report ADD COLUMN nickname VARCHAR(255)")
            except Exception:
                pass


def get_session():
    with Session(engine) as session:
        yield session
