from test_workspaces import client  # noqa: F401
from test_inventory import setup_company
from test_data_sources import source
from app.modules.data_sources.schemas import DataSourceInput

def test_unknown_retention_and_privacy_are_not_assumed_safe(client):
    headers,base=setup_company(client)
    row,_=source(client,headers,base)
    assert row["classification"]=="unknown"
    assert row["contains_personal_data"]=="unknown"
    assert row["retention_days"] is None
    body={key:row[key] for key in DataSourceInput.model_fields}
    body|={"classification":"restricted","retention_days":0,"revision":1}
    result=client.put(base+"/data-sources/"+row["id"],json=body,headers=headers)
    assert result.status_code==200,result.text
    assert result.json()["retention_days"]==0
