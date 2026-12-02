from test_inventory import setup_company


def test_fact_review_preserves_provenance_and_invalidates_after_changes(client):
    headers, base = setup_company(client)
    row = client.post(base + "/organizations", json={"name": "Engineering"}, headers=headers).json()
    body = {
        "revision": 1,
        "fields": ["name"],
        "verification_state": "confirmed",
        "reason": "Confirmed with administrator",
    }
    response = client.post(
        base + "/evidence/organizations/" + row["id"], json=body, headers=headers
    )
    assert response.status_code == 200, response.text
    meta = response.json()["fact_metadata"]["name"]
    assert meta["verification_state"] == "confirmed"
    assert meta["confidence"] is None
    assert meta["source_provenance"] == "admin_entry"
    assert (
        client.post(
            base + "/evidence/organizations/" + row["id"], json=body, headers=headers
        ).status_code
        == 409
    )
    changed = client.put(
        base + "/organizations/" + row["id"],
        json={"name": "Platform", "revision": 2},
        headers=headers,
    )
    assert changed.json()["fact_metadata"]["name"]["verification_state"] == "unknown"


def test_editor_cannot_confirm_facts(client):
    headers, base = setup_company(client)
    editor_headers = {"Authorization": "Bearer editor"}
    editor = client.get("/api/me", headers=editor_headers).json()
    assert (
        client.put(
            base + "/memberships", json={"user_id": editor["id"], "role": "editor"}, headers=headers
        ).status_code
        == 200
    )
    row = client.post(base + "/organizations", json={"name": "Engineering"}, headers=headers).json()
    body = {
        "revision": 1,
        "fields": ["name"],
        "verification_state": "confirmed",
        "reason": "Editor review",
    }
    assert (
        client.post(
            base + "/evidence/organizations/" + row["id"], json=body, headers=editor_headers
        ).status_code
        == 403
    )
    assert (
        client.post(
            base + "/evidence/organizations/" + row["id"],
            json=body | {"verification_state": "inferred"},
            headers=editor_headers,
        ).status_code
        == 200
    )
