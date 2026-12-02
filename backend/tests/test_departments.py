from test_inventory import setup_company


def test_department_references_are_tenant_scoped(client):
    headers, base = setup_company(client)
    organization = client.post(
        base + "/organizations", json={"name": "Product"}, headers=headers
    ).json()
    department = client.post(
        base + "/departments",
        json={"name": "Engineering", "organization_id": organization["id"]},
        headers=headers,
    )
    assert department.status_code == 201, department.text
    other = client.post("/api/tenants", json={"name": "Other company"}, headers=headers).json()
    response = client.post(
        "/api/tenants/" + other["id"] + "/departments",
        json={"name": "Foreign", "organization_id": organization["id"]},
        headers=headers,
    )
    assert response.status_code == 404
