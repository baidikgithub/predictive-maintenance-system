"""Create database tables."""
from sqlalchemy import inspect, text
from sqlalchemy.engine import Engine

import app.models  # noqa: F401  (registers all models on Base.metadata)
from app.db.base import Base
from app.db.session import engine as default_engine


# Columns added after the first release: (table, column, SQL type). create_all does not add
# columns to tables that already exist, so they are added here.
_ADDED_COLUMNS = [
    ("sensor_readings", "failure_type", "VARCHAR(50)"),
    ("sensor_readings", "hours_to_failure", "FLOAT"),
]


def _add_missing_columns(engine: Engine) -> None:
    inspector = inspect(engine)
    with engine.begin() as conn:
        for table, column, sql_type in _ADDED_COLUMNS:
            if not inspector.has_table(table):
                continue
            if column not in {c["name"] for c in inspector.get_columns(table)}:
                conn.execute(text(f"ALTER TABLE {table} ADD COLUMN {column} {sql_type}"))


def init_db(engine: Engine = default_engine) -> None:
    Base.metadata.create_all(bind=engine)
    _add_missing_columns(engine)


def reset_db(engine: Engine = default_engine) -> None:
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
