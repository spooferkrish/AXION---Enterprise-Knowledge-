def test_last_admin_cannot_be_demoted(client):
    headers = {"Authorization": "Bearer owner"}
    tenant = client.post("/api/tenants", json={"name": "Northstar"}, headers=headers).json()["id"]
    user = client.get("/api/me", headers=headers).json()["id"]
    response = client.put(
        f"/api/tenants/{tenant}/memberships",
        json={"user_id": user, "role": "viewer"},
        headers=headers,
    )
    assert response.status_code == 409
