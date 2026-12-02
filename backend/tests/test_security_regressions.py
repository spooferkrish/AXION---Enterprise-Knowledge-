from concurrent.futures import ThreadPoolExecutor
from uuid import UUID, uuid4

import pytest
from app.database.context import set_context
from app.modules.discovery import resources
from sqlalchemy import text
from sqlalchemy.exc import DBAPIError
from sqlalchemy.orm import Session
from test_inventory import setup_company


def test_foreign_workspace_denied_across_inventory_and_exports(client):
    headers, base = setup_company(client)
    foreign = {"Authorization": "Bearer stranger"}
    for resource in resources.values():
        assert client.get(base + "/" + resource.path, headers=foreign).status_code == 404
    version = client.post(base + "/dep-versions", json={}, headers=headers).json()
    for suffix in ("", "/export?format=json", "/export?format=pdf"):
        assert (
            client.get(
                base + "/dep-versions/" + version["id"] + suffix, headers=foreign
            ).status_code
            == 404
        )


def test_database_rejects_cross_tenant_relationship(client, runtime_engine):
    headers, base = setup_company(client)
    organization = client.post(
        base + "/organizations", json={"name": "Foreign unit"}, headers=headers
    ).json()
    other = client.post("/api/tenants", json={"name": "Other company"}, headers=headers).json()
    with Session(runtime_engine) as session, pytest.raises(DBAPIError):
        with session.begin():
            set_context(session, tenant_id=UUID(other["id"]))
            session.execute(
                text(
                    "INSERT INTO departments (id,tenant_id,name,organization_id,description,revision,archived,approval_status,fact_metadata) VALUES (:id,:tenant,'Invalid',:organization,'',1,false,'pending','{}')"
                ),
                {
                    "id": uuid4(),
                    "tenant": UUID(other["id"]),
                    "organization": UUID(organization["id"]),
                },
            )


def test_all_tenant_tables_force_row_security(runtime_engine):
    with runtime_engine.connect() as connection:
        rows = connection.execute(
            text(
                "SELECT c.relname,c.relrowsecurity,c.relforcerowsecurity FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace JOIN pg_attribute a ON a.attrelid=c.oid WHERE n.nspname='public' AND c.relkind='r' AND a.attname='tenant_id'"
            )
        ).all()
        assert len(rows) >= 20
        assert all(enabled and forced for _, enabled, forced in rows)


def test_concurrent_generation_assigns_unique_versions(client):
    headers, base = setup_company(client)
    editor_headers = {"Authorization": "Bearer other_editor"}
    editor = client.get("/api/me", headers=editor_headers).json()
    assert (
        client.put(
            base + "/memberships", json={"user_id": editor["id"], "role": "editor"}, headers=headers
        ).status_code
        == 200
    )
    with ThreadPoolExecutor(max_workers=2) as pool:
        responses = list(
            pool.map(
                lambda actor: client.post(base + "/dep-versions", json={}, headers=actor),
                [headers, editor_headers],
            )
        )
    assert [response.status_code for response in responses] == [201, 201]
    assert sorted(response.json()["version_number"] for response in responses) == [1, 2]
