"""Database configuration and session management."""
import os
from contextlib import contextmanager
from datetime import datetime, timezone

from sqlalchemy import create_engine, Column, Integer, String, DateTime
from sqlalchemy.orm import declarative_base, sessionmaker, Session
from sqlalchemy.pool import StaticPool

# Abstract base class for all models
Base = declarative_base()


def get_db_url() -> str:
    """Get database URL from environment or use SQLite default."""
    db_url = os.getenv("DATABASE_URL")
    if db_url:
        return db_url
    # Local SQLite database
    db_path = os.path.join(os.path.dirname(__file__), "app.db")
    return f"sqlite:///{db_path}"


def init_db() -> None:
    """Initialize database tables."""
    engine = create_engine(get_db_url(), connect_args={"check_same_thread": False} if "sqlite" in get_db_url() else {})
    Base.metadata.create_all(bind=engine)


# SQLAlchemy engine and session factory
_db_url = get_db_url()
_engine = create_engine(
    _db_url,
    # For SQLite, use StaticPool and disable threading checks
    connect_args={"check_same_thread": False} if "sqlite" in _db_url else {},
    poolclass=StaticPool if "sqlite" in _db_url else None,
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=_engine)


def get_db_session() -> Session:
    """Get a database session."""
    return SessionLocal()


@contextmanager
def db_transaction():
    """Context manager for database transactions."""
    session = get_db_session()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


def utc_now() -> datetime:
    """Get current time in UTC timezone-aware format."""
    return datetime.now(timezone.utc)


class TimestampMixin:
    """Mixin for models with created_at and updated_at timestamps."""
    created_at = Column(DateTime, default=utc_now, nullable=False)
    updated_at = Column(DateTime, default=utc_now, onupdate=utc_now, nullable=False)
