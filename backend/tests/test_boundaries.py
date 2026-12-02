from concurrent.futures import ThreadPoolExecutor

from app.core import security
from app.database.context import set_context
from app.modules.discovery import facts
from app.modules.tenants.models import User
from sqlalchemy import select
from sqlalchemy.orm import Session
from test_inventory import setup_company


def test_reads_do_not_lock_the_user_for_the_transaction(client, runtime_engine):
    headers, _ = setup_company(client)
    subject = security.validate_token("discoverer")["sub"]
    with ThreadPoolExecutor(max_workers=1) as pool:
        with Session(runtime_engine) as session, session.begin():
            set_context(session, subject=subject)
            session.scalar(select(User).where(User.subject == subject).with_for_update())
            response = pool.submit(client.get, "/api/me", headers=headers).result(timeout=5)
            assert response.status_code == 200


def test_nonfinite_json_is_rejected_and_request_ids_are_generated(client):
    headers, base = setup_company(client)
    response = client.post(
        base + "/organizations",
        content='{"name":"Unit","value":NaN}',
        headers={**headers, "Content-Type": "application/json", "X-Request-ID": "untrusted"},
    )
    assert response.status_code == 400

    assert response.headers["x-request-id"] != "untrusted"
    response = client.post(
        base + "/organizations",
        content=b"\xff",
        headers={**headers, "Content-Type": "application/json"},
    )
    assert response.status_code == 400


def test_missing_evidence_does_not_invent_an_observation_time():
    missing = facts({"name": "Legacy value"}, source="unknown")["name"]
    assert missing["last_observed_at"] is None
    assert missing["source_provenance"] == "unknown"
    assert missing["verification_state"] == "unknown"


def test_listing_resolves_only_current_tenant_references(client):
    headers, base = setup_company(client)
    organization = client.post(
        base + "/organizations", json={"name": "Engineering"}, headers=headers
    ).json()
    assert (
        client.post(
            base + "/departments",
            json={"name": "Platform", "organization_id": organization["id"]},
            headers=headers,
        ).status_code
        == 201
    )
    response = client.get(base + "/departments", headers=headers)
    assert response.json()["reference_labels"] == {organization["id"]: "Engineering"}
