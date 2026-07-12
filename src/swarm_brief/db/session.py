"""SQLAlchemy engine and session factory configuration."""

from sqlalchemy import Engine, create_engine
from sqlalchemy.orm import Session, sessionmaker

from swarm_brief.settings import get_settings


def create_database_engine(url: str | None = None) -> Engine:
    """Create a small, resilient pool suitable for a Lambda execution environment."""
    database_url = url or get_settings().cockroach_database_url
    return create_engine(
        database_url,
        pool_pre_ping=True,
        pool_size=1,
        max_overflow=0,
        pool_recycle=300,
    )


def create_session_factory(engine: Engine) -> sessionmaker[Session]:
    return sessionmaker(bind=engine, expire_on_commit=False, autoflush=False)
