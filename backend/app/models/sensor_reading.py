"""ORM model: SensorReading."""
from datetime import datetime

from sqlalchemy import DateTime, Float, ForeignKey, Index, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.utils.helpers import utcnow


class SensorReading(Base):
    __tablename__ = "sensor_readings"
    __table_args__ = (Index("ix_readings_machine_time", "machine_id", "timestamp"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    machine_id: Mapped[int] = mapped_column(ForeignKey("machines.id", ondelete="CASCADE"))
    timestamp: Mapped[datetime] = mapped_column(DateTime, default=utcnow)
    temperature: Mapped[float] = mapped_column(Float)
    vibration: Mapped[float] = mapped_column(Float)
    pressure: Mapped[float] = mapped_column(Float)
    voltage: Mapped[float] = mapped_column(Float)
    rotational_speed: Mapped[float] = mapped_column(Float)
    # Recorded outcome from the source data (sensor_data.csv), when known. Live readings leave these empty.
    failure_type: Mapped[str | None] = mapped_column(String(50))
    hours_to_failure: Mapped[float | None] = mapped_column(Float)

    machine = relationship("Machine", back_populates="readings")

    def values(self) -> dict[str, float]:
        return {
            "temperature": self.temperature,
            "vibration": self.vibration,
            "pressure": self.pressure,
            "voltage": self.voltage,
            "rotational_speed": self.rotational_speed,
        }
