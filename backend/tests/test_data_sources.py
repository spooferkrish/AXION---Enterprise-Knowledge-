from test_identities import employee
from test_inventory import setup_company


def source(client, headers, base):
    person = employee(client, headers, base)
    response = client.post(
        base + "/data-sources",
        json={
            "name": "Customer records",
            "source_type": "database",
            "owner_employee_id": person["id"],
        },
        headers=headers,
    )
    assert response.status_code == 201, response.text
    return response.json(), person


def test_source_permissions_target_one_resource_and_inventory_has_no_credentials(client):
    headers, base = setup_company(client)
    row, person = source(client, headers, base)
    body = {
        "name": "Customer records read",
        "employee_id": person["id"],
        "data_source_id": row["id"],
        "access_level": "read",
    }
    response = client.post(base + "/resource-permissions", json=body, headers=headers)
    assert response.status_code == 201, response.text
    assert (
        client.get(base + "/access-matrix", headers=headers).json()["items"][0]["resource"]
        == "Customer records"
    )
    assert (
        client.post(
            base + "/data-sources",
            json={"name": "Unsafe", "source_type": "database", "password": "secret"},
            headers=headers,
        ).status_code
        == 422
    )
