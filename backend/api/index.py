"""Vercel entry point: exposes the FastAPI app as a serverless function."""
from app.api.deps import predictor
from app.db.init_db import init_db
from app.main import app  # noqa: F401  (Vercel looks for `app`)

# Set up the database tables and model here too, in case the platform skips FastAPI's startup hook.
init_db()
predictor.load()
