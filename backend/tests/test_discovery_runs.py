from app.modules.runs import service
from test_inventory import setup_company


def test_runs_save_reports_and_hide_foreign_tenants(client):
    headers, base = setup_company(client)
    response = client.post(base + "/discovery-runs", json={}, headers=headers)
    assert response.status_code == 201, response.text
    run = response.json()
    assert run["status"] == "completed"
    assert run["report"]["completeness"]["percentage"] == 0
    assert client.get("/api/discovery-runs/" + run["id"], headers=headers).status_code == 200
    assert (
        client.get(
            "/api/discovery-runs/" + run["id"], headers={"Authorization": "Bearer stranger"}
        ).status_code
        == 404
    )


def test_failed_validation_is_durable_and_visible(client, monkeypatch):
    headers, base = setup_company(client)

    def fail(*args):
        raise RuntimeError("internal detail not for the client")

    monkeypatch.setattr(service, "analyze_inventory", fail)
    response = client.post(base + "/discovery-runs", json={}, headers=headers)
    assert response.status_code == 201, response.text
    run = response.json()
    assert run["status"] == "failed"
    assert "internal detail" not in run["error_message"]
    assert (
        client.get("/api/discovery-runs/" + run["id"], headers=headers).json()["status"] == "failed"
    )
