from test_inventory import setup_company
from test_resource_permissions import permission


def test_matrix_preserves_unknown_state_and_excludes_revoked_rules(client):
    headers, base = setup_company(client)
    rule = permission(client, headers, base)
    matrix = client.get(base + "/access-matrix", headers=headers).json()
    assert matrix["total"] == 1
    assert matrix["items"][0]["verification_state"] == "unknown"
    assert matrix["items"][0]["resource"] == "Customer platform"
    keys = (
        "name",
        "employee_id",
        "group_id",
        "role_id",
        "application_id",
        "access_model",
        "access_level",
        "conditions",
    )
    body = {key: rule[key] for key in keys} | {"active": False, "revision": 1}
    assert (
        client.put(
            base + "/resource-permissions/" + rule["id"], json=body, headers=headers
        ).status_code
        == 200
    )
    assert client.get(base + "/access-matrix", headers=headers).json()["total"] == 0
