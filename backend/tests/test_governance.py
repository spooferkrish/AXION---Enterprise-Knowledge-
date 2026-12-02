from test_inventory import setup_company


def test_governance_accepts_unknown_values_without_claiming_verification(client):
    headers, base = setup_company(client)
    body = {
        "name": "Customer privacy policy",
        "policy_type": "privacy",
        "policy_text": "Access is reviewed by the data owner.",
    }
    response = client.post(base + "/governance-policies", json=body, headers=headers)
    assert response.status_code == 201, response.text
    assert response.json()["retention_days"] is None
    assert response.json()["fact_metadata"]["policy_text"]["verification_state"] == "unknown"
    assert (
        client.post(
            base + "/governance-policies", json=body | {"retention_days": -1}, headers=headers
        ).status_code
        == 422
    )
