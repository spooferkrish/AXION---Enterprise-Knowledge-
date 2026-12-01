from uuid import uuid4
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session
from app.core import security
from app.database.session import get_session
from app.main import app
import pytest


@pytest.fixture
def client(runtime_engine,monkeypatch):
    prefix=str(uuid4())
    monkeypatch.setattr(security,"validate_token",lambda token:{"sub":prefix+token,"email":token+"@example.test"})
    def session():
        with Session(runtime_engine) as db, db.begin():
            yield db
    app.dependency_overrides[get_session]=session
    with TestClient(app) as client:
        yield client
    app.dependency_overrides.clear()


def test_workspace_creation_and_foreign_access(client):
    a={"Authorization":"Bearer a"}
    b={"Authorization":"Bearer b"}
    response=client.post("/api/tenants",json={"name":"Northstar Software"},headers=a)
    assert response.status_code==201,response.text
    tenant=response.json()["id"]
    assert client.get("/api/tenants",headers=a).json()[0]["role"]=="admin"
    assert client.get(f"/api/tenants/{tenant}/profile",headers=b).status_code==404
    assert client.get(f"/api/tenants/{tenant}/profile",headers=a).status_code==200

