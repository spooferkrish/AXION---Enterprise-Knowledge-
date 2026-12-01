from test_workspaces import client  # noqa: F401
from test_inventory import setup_company
from test_identities import employee

def test_enterprise_group_membership_is_unique(client):
    headers,base=setup_company(client)
    person=employee(client,headers,base)
    group=client.post(base+"/groups",json={"name":"Engineering"},headers=headers).json()
    body={"employee_id":person["id"],"group_id":group["id"]}
    response=client.post(base+"/group-memberships",json=body,headers=headers)
    assert response.status_code==201,response.text
    assert client.post(base+"/group-memberships",json=body,headers=headers).status_code==409
