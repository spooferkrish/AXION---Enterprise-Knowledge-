import os
from types import SimpleNamespace

import pytest
from app.modules.dep.export import blocked_resource, profile_html
from test_inventory import setup_company


def test_json_exports_selected_snapshot_and_records_audit(client):
    headers, base = setup_company(client)
    version = client.post(base + "/dep-versions", json={}, headers=headers).json()
    response = client.get(
        base + "/dep-versions/" + version["id"] + "/export?format=json", headers=headers
    )
    assert response.status_code == 200, response.text
    assert response.json()["profile_snapshot"] == version["profile_snapshot"]
    assert "attachment" in response.headers["content-disposition"]
    assert any(
        row["action"] == "dep.exported"
        for row in client.get(base + "/audit-events", headers=headers).json()["items"]
    )


def test_export_escapes_user_content_and_blocks_all_fetches():
    version = SimpleNamespace(
        profile_snapshot={"tenant": {"name": "<script>bad()</script>"}},
        version_number=1,
        approval_status="pending",
        approval_reason="<img src=file:///secret>",
    )
    rendered = profile_html(version)
    assert "<script>bad()" not in rendered
    assert "<img src=" not in rendered
    assert "&lt;script&gt;" in rendered
    version.profile_snapshot = {
        "tenant": {
            "name": "Company",
            "fact_metadata": {"name": {"evidence_note": "<script>note</script>"}},
        }
    }
    assert "&lt;script&gt;note&lt;/script&gt;" in profile_html(version)
    with pytest.raises(ValueError):
        blocked_resource("file:///secret")
    with pytest.raises(ValueError):
        blocked_resource("https://example.test")


@pytest.mark.skipif(
    os.name == "nt", reason="Native PDF libraries are verified in the Linux Docker runtime"
)
def test_pdf_export_is_a_real_document(client):
    headers = {"Authorization": "Bearer exporter"}
    company = client.post("/api/demo-workspaces", json={}, headers=headers).json()
    base = "/api/tenants/" + company["id"]
    version = client.post(base + "/dep-versions", json={}, headers=headers).json()
    assert version["profile_snapshot"]["employees"]["total"] == 100
    response = client.get(
        base + "/dep-versions/" + version["id"] + "/export?format=pdf", headers=headers
    )
    assert response.status_code == 200, response.text
    assert response.content.startswith(b"%PDF-")
    assert response.headers["content-type"] == "application/pdf"
