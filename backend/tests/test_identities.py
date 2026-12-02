from test_inventory import setup_company


def employee(client, headers, base, code="E1"):
    response = client.post(
        base + "/employees",
        json={
            "name": "Maya Fernando",
            "employee_code": code,
            "work_email": code.lower() + "@northstar.test",
        },
        headers=headers,
    )
    assert response.status_code == 201, response.text
    return response.json()


def test_identity_inventory_does_not_connect_providers(client):
    headers, base = setup_company(client)
    person = employee(client, headers, base)
    provider = client.post(
        base + "/identity-providers",
        json={"name": "Company directory", "provider_type": "entra"},
        headers=headers,
    ).json()
    payload = {
        "name": "Maya directory account",
        "employee_id": person["id"],
        "provider_id": provider["id"],
        "external_subject": "directory-user-1",
    }
    response = client.post(base + "/identity-accounts", json=payload, headers=headers)
    assert response.status_code == 201, response.text
    assert "access_token" not in response.json()
    assert (
        client.post(base + "/identity-accounts", json=payload, headers=headers).status_code == 409
    )
