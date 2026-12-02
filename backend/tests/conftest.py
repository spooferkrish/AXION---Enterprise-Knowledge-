import os
import pytest
from sqlalchemy import create_engine


@pytest.fixture
def runtime_engine():
    url = os.environ.get("AXION_TEST_DATABASE_URL")
    if not url:
        pytest.skip("Set AXION_TEST_DATABASE_URL to a migrated, disposable PostgreSQL test database")
    engine = create_engine(url, pool_size=4, max_overflow=0, hide_parameters=True, connect_args={"connect_timeout":5})
    yield engine
    engine.dispose()
