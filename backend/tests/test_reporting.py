from test_inventory import setup_company


def test_reporting_cycles_are_rejected(client):
    headers, base = setup_company(client)
    data = {"name": "Maya", "employee_code": "E1", "work_email": "maya@northstar.test"}
    first = client.post(base + "/employees", json=data, headers=headers).json()
    response = client.post(
        base + "/employees",
        json=data
        | {
            "name": "Ravi",
            "employee_code": "E2",
            "work_email": "ravi@northstar.test",
            "manager_id": first["id"],
        },
        headers=headers,
    )
    assert response.status_code == 201, response.text
    second = response.json()
    result = client.put(
        base + "/employees/" + first["id"],
        json=data | {"manager_id": second["id"], "revision": 1},
        headers=headers,
    )
    assert result.status_code == 422
    assert len(client.get(base + "/hierarchy/employees", headers=headers).json()) == 2
