def test_workspace_creation_and_foreign_access(client):
    a = {"Authorization": "Bearer a"}
    b = {"Authorization": "Bearer b"}
    response = client.post("/api/tenants", json={"name": "Northstar Software"}, headers=a)
    assert response.status_code == 201, response.text
    tenant = response.json()["id"]
    assert client.get("/api/tenants", headers=a).json()[0]["role"] == "admin"
    assert client.get(f"/api/tenants/{tenant}/profile", headers=b).status_code == 404
    assert client.get(f"/api/tenants/{tenant}/profile", headers=a).status_code == 200
