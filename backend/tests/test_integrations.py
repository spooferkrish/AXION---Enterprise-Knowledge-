from test_applications import application
from test_inventory import setup_company


def test_consent_never_connects_and_target_edits_invalidate_consent(client):
    headers, base = setup_company(client)
    app = application(client, headers, base)
    payload = {
        "name": "Directory request",
        "application_id": app["id"],
        "connector_type": "directory",
    }
    row = client.post(base + "/integrations", json=payload, headers=headers).json()
    assert row["consent_status"] == "pending"
    result = client.post(
        base + "/integrations/" + row["id"] + "/consent",
        json={
            "decision": "approved",
            "reason": "Record approval for future connection",
            "revision": 1,
        },
        headers=headers,
    )
    assert result.status_code == 200, result.text
    assert result.json()["health_status"] == "not_connected"
    update = client.put(
        base + "/integrations/" + row["id"],
        json=payload | {"connector_type": "changed", "revision": 2},
        headers=headers,
    )
    assert update.json()["consent_status"] == "pending"
