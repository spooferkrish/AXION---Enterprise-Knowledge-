from test_inventory import setup_company


def upload(client, base, headers, content, suffix=""):
    return client.post(
        base + "/imports/employees" + suffix,
        files={"file": ("employees.csv", content, "text/csv")},
        headers=headers,
    )


def test_csv_preview_is_read_only_and_import_preserves_provenance(client):
    headers, base = setup_company(client)
    csv = "name,employee_code,work_email\nMaya Fernando,E1,maya@northstar.test\n"
    response = upload(client, base, headers, csv, "/preview")
    assert response.status_code == 200, response.text
    assert response.json()["valid"] == 1
    assert client.get(base + "/employees", headers=headers).json()["total"] == 0
    assert upload(client, base, headers, csv).json()["imported"] == 1
    row = client.get(base + "/employees", headers=headers).json()["items"][0]
    assert row["fact_metadata"]["name"]["source_provenance"] == "csv_import"
    assert row["fact_metadata"]["name"]["verification_state"] == "unknown"


def test_invalid_csv_import_is_atomic(client):
    headers, base = setup_company(client)
    csv = (
        "name,employee_code,work_email\nMaya,E1,maya@northstar.test\nRavi,E1,ravi@northstar.test\n"
    )
    assert upload(client, base, headers, csv).status_code == 422
    assert client.get(base + "/employees", headers=headers).json()["total"] == 0


def test_csv_rejects_duplicate_headers_and_large_body(client):
    headers, base = setup_company(client)
    assert (
        upload(
            client, base, headers, "name,name,work_email\nMaya,E1,maya@northstar.test\n"
        ).status_code
        == 422
    )
    assert upload(client, base, headers, b"x" * (5 * 1024 * 1024 + 65537)).status_code == 413
