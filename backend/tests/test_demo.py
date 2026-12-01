from test_workspaces import client  # noqa: F401

def test_demo_is_explicit_and_counts_reconcile(client):
    headers={"Authorization":"Bearer demo-admin"}
    response=client.post("/api/demo-workspaces",json={},headers=headers)
    assert response.status_code==201,response.text
    tenant=response.json()
    assert tenant["name"].startswith("[DEMO]")
    base="/api/tenants/"+tenant["id"]
    report=client.get(base+"/discovery-report",headers=headers).json()
    assert report["counts"]["employees"]==100
    assert sum(report["employee_status"].values())==100
    assert report["employee_status"]["active"]==90
    assert report["counts"]["applications"]==3
    assert report["verification"]["confirmed"]==0
    rows=client.get(base+"/employees",headers=headers).json()["items"]
    assert rows[0]["fact_metadata"]["name"]["source_provenance"]=="demo_seed"
    assert len(client.get(base+"/memberships",headers=headers).json())==1
