from test_identities import employee
from test_inventory import setup_company


def application(client, headers, base):
    response = client.post(
        base + "/applications",
        json={
            "name": "Customer platform",
            "vendor": "Northstar",
            "category": "CRM",
            "api_available": True,
        },
        headers=headers,
    )
    assert response.status_code == 201, response.text
    return response.json()


def test_application_ownership_and_connection_boundary(client):
    headers, base = setup_company(client)
    app = application(client, headers, base)
    person = employee(client, headers, base)
    assert (
        client.post(
            base + "/application-owners",
            json={
                "application_id": app["id"],
                "employee_id": person["id"],
                "owner_type": "business",
            },
            headers=headers,
        ).status_code
        == 201
    )
    assert "access_token" not in app
    assert (
        client.post(
            base + "/applications",
            json={"name": "Unauthorized", "vendor": "Vendor", "category": "CRM", "connected": True},
            headers=headers,
        ).status_code
        == 422
    )
