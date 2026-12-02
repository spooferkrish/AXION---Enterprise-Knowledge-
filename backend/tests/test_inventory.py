def setup_company(client):
    headers = {"Authorization": "Bearer discoverer"}
    tenant = client.post(
        "/api/tenants", json={"name": "Northstar Software"}, headers=headers
    ).json()["id"]
    return headers, "/api/tenants/" + tenant


def test_organization_crud_cycles_and_concurrent_edits(client):
    headers, base = setup_company(client)
    created = client.post(base + "/organizations", json={"name": "Product"}, headers=headers)
    assert created.status_code == 201, created.text
    row = created.json()
    second = client.post(
        base + "/organizations",
        json={"name": "Engineering", "parent_id": row["id"]},
        headers=headers,
    ).json()
    assert (
        client.put(
            base + "/organizations/" + row["id"],
            json={"name": "Product", "parent_id": second["id"], "revision": 1},
            headers=headers,
        ).status_code
        == 422
    )
    assert (
        client.put(
            base + "/organizations/" + row["id"],
            json={"name": "Platform", "revision": 1},
            headers=headers,
        ).status_code
        == 200
    )
    assert (
        client.put(
            base + "/organizations/" + row["id"],
            json={"name": "Old edit", "revision": 1},
            headers=headers,
        ).status_code
        == 409
    )
    assert (
        client.delete(
            base + "/organizations/" + row["id"] + "?revision=2", headers=headers
        ).status_code
        == 409
    )
