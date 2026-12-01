import pytest
from sqlalchemy import text
from sqlalchemy.exc import DBAPIError
from test_workspaces import client  # noqa: F401


def test_mutations_emit_audit_events(client):
    headers={"Authorization":"Bearer auditor"}
    tenant=client.post("/api/tenants",json={"name":"Northstar"},headers=headers).json()["id"]
    data=client.get(f"/api/tenants/{tenant}/audit-events",headers=headers).json()
    assert data["total"]==1
    assert data["items"][0]["action"]=="workspace.created"


def test_runtime_cannot_rewrite_audit(runtime_engine):
    with runtime_engine.begin() as connection,pytest.raises(DBAPIError):
        connection.execute(text("DELETE FROM audit_events"))
