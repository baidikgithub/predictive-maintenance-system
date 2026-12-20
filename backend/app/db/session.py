"""Database engine and session factory."""
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.config import settings

if settings.is_sqlite:
    engine = create_engine(settings.DATABASE_URL, connect_args={"check_same_thread": False})
else:
    # Serverless Postgres (Neon) closes idle connections and can scale to zero, so check each
    # pooled connection before use and recycle them before the server drops them.
    engine = create_engine(
        settings.DATABASE_URL,
        pool_pre_ping=True,
        pool_recycle=300,
        pool_size=5,
        max_overflow=5,
        connect_args={"connect_timeout": 15},
    )

SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)
