from test_inventory import setup_company


def test_viewers_only_see_approved_versions_and_revocation_is_immediate(client):
    headers, base = setup_company(client)
    viewer_headers = {"Authorization": "Bearer viewer"}
    viewer = client.get("/api/me", headers=viewer_headers).json()
    client.put(
        base + "/memberships", json={"user_id": viewer["id"], "role": "viewer"}, headers=headers
    )
    response = client.post(base + "/dep-versions", json={}, headers=headers)
    assert response.status_code == 201, response.text
    version = response.json()
    assert client.get(base + "/dep-versions", headers=viewer_headers).json()["total"] == 0
    assert (
        client.get(base + "/dep-versions/" + version["id"], headers=viewer_headers).status_code
        == 404
    )
    assert (
        client.get(
            base + "/dep-versions/" + version["id"] + "/export?format=json", headers=viewer_headers
        ).status_code
        == 404
    )
    body = {"decision": "approved", "reason": "Reviewed with documented gaps", "revision": 1}
    result = client.post(
        base + "/dep-versions/" + version["id"] + "/approval", json=body, headers=headers
    )
    assert result.status_code == 200, result.text
    assert result.json()["profile_snapshot"] == version["profile_snapshot"]
    assert client.get(base + "/dep-versions", headers=viewer_headers).json()["total"] == 1
    assert (
        client.post(
            base + "/dep-versions/" + version["id"] + "/approval", json=body, headers=viewer_headers
        ).status_code
        == 403
    )
    client.put(
        base + "/memberships",
        json={"user_id": viewer["id"], "role": "viewer", "active": False},
        headers=headers,
    )
    assert (
        client.get(base + "/dep-versions/" + version["id"], headers=viewer_headers).status_code
        == 404
    )
