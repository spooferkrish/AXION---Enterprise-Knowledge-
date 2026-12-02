from test_identities import employee
from test_inventory import setup_company


def test_enterprise_roles_require_one_subject_and_do_not_grant_workspace_access(client):
    headers, base = setup_company(client)
    person = employee(client, headers, base)
    role = client.post(
        base + "/enterprise-roles", json={"name": "System administrator"}, headers=headers
    ).json()
    assert (
        client.post(
            base + "/enterprise-role-assignments", json={"role_id": role["id"]}, headers=headers
        ).status_code
        == 422
    )
    assert (
        client.post(
            base + "/enterprise-role-assignments",
            json={"role_id": role["id"], "employee_id": person["id"]},
            headers=headers,
        ).status_code
        == 201
    )
    assert len(client.get(base + "/memberships", headers=headers).json()) == 1
