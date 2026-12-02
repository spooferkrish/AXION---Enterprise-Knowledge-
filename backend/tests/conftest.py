import os
from uuid import uuid4

import pytest
from app.core import security
from app.database.session import get_session
from app.main import app
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session


@pytest.fixture
def runtime_engine():
    url = os.environ.get("AXION_TEST_DATABASE_URL")
    if not url:
        pytest.skip(
            "Set AXION_TEST_DATABASE_URL to a migrated, disposable PostgreSQL test database"
        )
    engine = create_engine(
        url, pool_size=4, max_overflow=0, hide_parameters=True, connect_args={"connect_timeout": 5}
    )
    yield engine
    engine.dispose()


@pytest.fixture
def client(runtime_engine, monkeypatch):
    prefix = str(uuid4())
    monkeypatch.setattr(
        security,
        "validate_token",
        lambda token: {"sub": prefix + token, "email": token + "@example.test"},
    )

    def session():
        with Session(runtime_engine) as db, db.begin():
            yield db

    app.dependency_overrides[get_session] = session
    with TestClient(app) as client:
        yield client
    app.dependency_overrides.clear()
