"""Store sensor readings and fetch history."""
from datetime import timedelta

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import SensorReading
from app.schemas.sensor import SensorReadingIn
from app.utils.helpers import to_naive_utc, utcnow


def add_reading(db: Session, data: SensorReadingIn) -> SensorReading:
    values = data.model_dump(exclude={"timestamp"})
    reading = SensorReading(**values, timestamp=to_naive_utc(data.timestamp) if data.timestamp else utcnow())
    db.add(reading)
    db.flush()  # assigns reading.id without committing
    return reading


def get_readings(db: Session, machine_id: int, limit: int = 100, hours: int | None = None) -> list[SensorReading]:
    """Most recent readings for a machine, returned oldest first."""
    stmt = select(SensorReading).where(SensorReading.machine_id == machine_id)
    if hours is not None:
        latest = db.scalar(select(func.max(SensorReading.timestamp)).where(SensorReading.machine_id == machine_id))
        if latest is not None:
            stmt = stmt.where(SensorReading.timestamp >= latest - timedelta(hours=hours))
    stmt = stmt.order_by(SensorReading.timestamp.desc(), SensorReading.id.desc()).limit(limit)
    return list(reversed(db.scalars(stmt).all()))


def get_window(db: Session, machine_id: int, n: int, up_to: SensorReading | None = None) -> list[SensorReading]:
    """The last n readings (oldest first), optionally ending at a given reading."""
    stmt = select(SensorReading).where(SensorReading.machine_id == machine_id)
    if up_to is not None:
        stmt = stmt.where(SensorReading.timestamp <= up_to.timestamp)
    stmt = stmt.order_by(SensorReading.timestamp.desc(), SensorReading.id.desc()).limit(n)
    return list(reversed(db.scalars(stmt).all()))


def count_since(db: Session, hours: int) -> int:
    since = utcnow() - timedelta(hours=hours)
    return db.scalar(select(func.count(SensorReading.id)).where(SensorReading.timestamp >= since)) or 0
