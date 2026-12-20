"""ORM model: Prediction."""
from datetime import datetime

from sqlalchemy import JSON, DateTime, Float, ForeignKey, Index, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.utils.helpers import utcnow


class Prediction(Base):
    __tablename__ = "predictions"
    __table_args__ = (Index("ix_predictions_machine_time", "machine_id", "timestamp"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    machine_id: Mapped[int] = mapped_column(ForeignKey("machines.id", ondelete="CASCADE"))
    reading_id: Mapped[int | None] = mapped_column(ForeignKey("sensor_readings.id", ondelete="SET NULL"))
    timestamp: Mapped[datetime] = mapped_column(DateTime, default=utcnow)
    failure_probability: Mapped[float] = mapped_column(Float)
    predicted_failure_type: Mapped[str] = mapped_column(String(50))
    risk_level: Mapped[str] = mapped_column(String(20))
    class_probabilities: Mapped[dict] = mapped_column(JSON, default=dict)
    model_version: Mapped[str] = mapped_column(String(50))

    machine = relationship("Machine", back_populates="predictions")
