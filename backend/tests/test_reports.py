from test_workspaces import client  # noqa: F401
from test_inventory import setup_company
from test_resource_permissions import permission

def test_empty_workspace_scores_zero_and_records_unknown_evidence(client):
    headers,base=setup_company(client)
    response=client.get(base+"/discovery-report",headers=headers)
    assert response.status_code==200,response.text
    data=response.json()
    assert data["completeness"]["percentage"]==0
    assert data["verification"]["unknown"]==1
    assert data["counts"]["employees"]==0
    assert data["gaps"]

def test_access_risks_are_derived_from_unverified_active_rules(client):
    headers,base=setup_company(client)
    permission(client,headers,base)
    data=client.get(base+"/discovery-report",headers=headers).json()
    assert any("access rule is not verified" in risk["message"] for risk in data["risks"])
    assert data["fact_verification"]["confirmed"]==0
    assert data["completeness"]["percentage"]>0
