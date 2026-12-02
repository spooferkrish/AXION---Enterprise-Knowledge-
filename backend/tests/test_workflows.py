from test_inventory import setup_company


def test_workflow_steps_are_ordered_unique_and_visualizable(client):
    headers, base = setup_company(client)
    org = client.post(base + "/organizations", json={"name": "Operations"}, headers=headers).json()
    dept = client.post(
        base + "/departments",
        json={"name": "Customer success", "organization_id": org["id"]},
        headers=headers,
    ).json()
    workflow = client.post(
        base + "/workflows",
        json={"name": "Customer onboarding", "department_id": dept["id"]},
        headers=headers,
    ).json()
    body = {"name": "Review request", "workflow_id": workflow["id"], "step_order": 2}
    assert client.post(base + "/workflow-steps", json=body, headers=headers).status_code == 201
    assert client.post(base + "/workflow-steps", json=body, headers=headers).status_code == 409
    assert (
        client.post(
            base + "/workflow-steps",
            json=body | {"name": "Receive request", "step_order": 1},
            headers=headers,
        ).status_code
        == 201
    )
    result = client.get(base + "/workflow-map/" + workflow["id"], headers=headers).json()
    assert [step["step_order"] for step in result["steps"]] == [1, 2]
