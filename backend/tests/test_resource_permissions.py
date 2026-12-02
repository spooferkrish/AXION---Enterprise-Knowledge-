from test_applications import application
from test_identities import employee
from test_inventory import setup_company


def permission(client, headers, base):
    person = employee(client, headers, base)
    app = application(client, headers, base)
    body = {
        "name": "CRM read access",
        "employee_id": person["id"],
        "application_id": app["id"],
        "access_level": "read",
    }
    response = client.post(base + "/resource-permissions", json=body, headers=headers)
    assert response.status_code == 201, response.text
    return response.json()


def test_access_rules_require_exactly_one_subject(client):
    headers, base = setup_company(client)
    app = application(client, headers, base)
    response = client.post(
        base + "/resource-permissions",
        json={"name": "Unknown subject", "application_id": app["id"], "access_level": "read"},
        headers=headers,
    )
    assert response.status_code == 422
    rule = permission(client, headers, base)
    assert rule["fact_metadata"]["access_level"]["verification_state"] == "unknown"
