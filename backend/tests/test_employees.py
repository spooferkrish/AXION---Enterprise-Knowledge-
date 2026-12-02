from test_inventory import setup_company


def test_employee_does_not_create_an_axion_account(client):
    headers, base = setup_company(client)
    body = {
        "name": "Maya Fernando",
        "employee_code": "E-001",
        "work_email": "Maya@northstar.test",
        "job_title": "CTO",
    }
    response = client.post(base + "/employees", json=body, headers=headers)
    assert response.status_code == 201, response.text
    assert response.json()["work_email"] == "maya@northstar.test"
    assert (
        client.post(
            base + "/employees",
            json=body | {"employee_code": "E-002", "work_email": "maya@northstar.test"},
            headers=headers,
        ).status_code
        == 409
    )
    members = client.get(base + "/memberships", headers=headers).json()
    assert len(members) == 1
