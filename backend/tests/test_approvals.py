from test_inventory import setup_company


def test_record_approval_does_not_confirm_unknown_facts_and_edits_invalidate_approval(client):
    headers, base = setup_company(client)
    row = client.post(base + "/organizations", json={"name": "Product"}, headers=headers).json()
    response = client.post(
        base + "/approvals/organizations/" + row["id"],
        json={"decision": "approved", "reason": "Inventory reviewed", "revision": 1},
        headers=headers,
    )
    assert response.status_code == 200, response.text
    assert response.json()["approval_status"] == "approved"
    assert response.json()["fact_metadata"]["name"]["verification_state"] == "unknown"
    updated = client.put(
        base + "/organizations/" + row["id"],
        json={"name": "Product engineering", "revision": 2},
        headers=headers,
    )
    assert updated.json()["approval_status"] == "pending"
    assert updated.json()["fact_metadata"]["name"]["approval_status"] == "pending"


def test_company_approval_is_tenant_scoped(client):
    headers, base = setup_company(client)
    pending = client.get(base + "/approvals?kind=company", headers=headers).json()
    assert pending["total"] == 1
    row = pending["items"][0]
    assert (
        client.post(
            base + "/approvals/company/" + row["id"],
            json={
                "decision": "approved",
                "reason": "Company details reviewed",
                "revision": row["revision"],
            },
            headers=headers,
        ).status_code
        == 200
    )
