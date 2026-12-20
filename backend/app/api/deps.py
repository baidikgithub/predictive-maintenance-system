"""Shared FastAPI dependencies."""
from collections.abc import Generator

from sqlalchemy.orm import Session

from app.core.config import settings
from app.db.session import SessionLocal
from ml.predictor import Predictor

# One model instance per process, loaded at startup (see app.main lifespan).
predictor = Predictor(settings.MODEL_PATH)


def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def get_predictor() -> Predictor:
    return predictor
