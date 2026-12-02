from uuid import UUID

import pytest
from app.database.context import set_context
from app.modules.dep import service
from sqlalchemy import text
from sqlalchemy.exc import DBAPIError
from sqlalchemy.orm import Session
from test_inventory import setup_company


def test_profiles_are_versioned_snapshots_and_facts_are_preserved(client, runtime_engine):
    headers, base = setup_company(client)
    first = client.post(base + "/dep-versions", json={}, headers=headers)
    assert first.status_code == 201, first.text
    v1 = first.json()
    assert v1["version_number"] == 1
    assert v1["profile_snapshot"]["schema_version"] == 1
    client.post(base + "/organizations", json={"name": "Engineering"}, headers=headers)
    second = client.post(base + "/dep-versions", json={}, headers=headers)
    assert second.status_code == 201, second.text
    assert second.json()["version_number"] == 2
    assert (
        client.get(base + "/dep-versions/" + v1["id"], headers=headers).json()["profile_snapshot"]
        == v1["profile_snapshot"]
    )
    with Session(runtime_engine) as session, session.begin():
        set_context(session, tenant_id=UUID(v1["tenant_id"]))
        assert (
            session.scalar(
                text("SELECT count(*) FROM dep_facts WHERE dep_version_id=:id"),
                {"id": UUID(v1["id"])},
            )
            == 7
        )
    with Session(runtime_engine) as session, pytest.raises(DBAPIError):
        with session.begin():
            set_context(session, tenant_id=UUID(v1["tenant_id"]))
            session.execute(
                text("UPDATE dep_versions SET profile_snapshot='{}'::jsonb WHERE id=:id"),
                {"id": UUID(v1["id"])},
            )


def test_failed_profile_generation_preserves_failure_and_does_not_consume_version(
    client, monkeypatch
):
    headers, base = setup_company(client)

    def fail(*args):
        raise RuntimeError("private internal error")

    monkeypatch.setattr(service, "build_document", fail)
    response = client.post(base + "/dep-versions", json={}, headers=headers)
    assert response.status_code == 500
    run = client.get("/api/discovery-runs/" + response.json()["run_id"], headers=headers).json()
    assert run["status"] == "failed"
    assert client.get(base + "/profile", headers=headers).json()["next_dep_version"] == 1
