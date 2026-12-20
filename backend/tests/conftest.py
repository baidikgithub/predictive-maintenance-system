"""Pytest fixtures: a small trained model, an in-memory database and an API client."""
import joblib
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.api.deps import get_db, get_predictor
from app.db.init_db import init_db
from app.main import app
from ml.predictor import Predictor
from ml.synthetic import generate_dataset
from ml.train import train_models


@pytest.fixture(scope="session")
def predictor(tmp_path_factory) -> Predictor:
    df = generate_dataset(n_machines=12, hours=1000, seed=1, failure_rate=1 / 150)
    bundle, _ = train_models(df, quick=True, verbose=False)
    path = tmp_path_factory.mktemp("model") / "model.joblib"
    joblib.dump(bundle, path)
    p = Predictor(path)
    assert p.load()
    return p


@pytest.fixture()
def db_session():
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    init_db(engine)
    Session = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)
    yield Session
    engine.dispose()


@pytest.fixture()
def client(db_session, predictor):
    def override_db():
        db = db_session()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_db
    app.dependency_overrides[get_predictor] = lambda: predictor
    # Not used as a context manager, so the startup hook (real DB + model) doesn't run.
    yield TestClient(app)
    app.dependency_overrides.clear()
