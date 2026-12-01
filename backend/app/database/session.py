from functools import lru_cache
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from app.core.config import settings


@lru_cache
def engine():
    return create_engine(settings().database_url, pool_pre_ping=True, connect_args={"connect_timeout": 5})


def get_session():
    with Session(engine()) as session:
        with session.begin():
            yield session
