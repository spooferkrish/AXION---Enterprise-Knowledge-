import html
import json


def blocked_resource(url, **kwargs):
    raise ValueError("External resources and local files are not allowed in profile exports")


def profile_html(version):
    snapshot = version.profile_snapshot
    names = {}

    def index(value):
        if isinstance(value, list):
            for item in value:
                index(item)
        elif isinstance(value, dict):
            if value.get("id") and value.get("name"):
                names[str(value["id"])] = str(value["name"])
            for item in value.values():
                index(item)

    index(snapshot)

    def escaped(value):
        if value is None or value == "":
            return "Not recorded"
        if isinstance(value, bool):
            return "Yes" if value else "No"
        if isinstance(value, (dict, list)):
            return html.escape(json.dumps(value, ensure_ascii=False))
        return html.escape(names.get(str(value), str(value)))

    def render(value):
        if isinstance(value, list):
            return "".join(render(item) for item in value) or "<p>None recorded.</p>"
        if not isinstance(value, dict):
            return escaped(value)
        metadata = value.get("fact_metadata", {})
        rows = []
        children = []
        for key, item in value.items():
            if key in ("id", "tenant_id", "fact_metadata", "revision", "archived", "updated_at"):
                continue
            if isinstance(item, (dict, list)) and key not in metadata:
                children.append(
                    "<h3>" + html.escape(key.replace("_", " ")) + "</h3>" + render(item)
                )
                continue
            evidence = metadata.get(key)
            note = ""
            if evidence:
                note = (
                    "<small>"
                    + " · ".join(
                        html.escape(label) + ": " + escaped(evidence.get(field))
                        for label, field in (
                            ("Source", "source_provenance"),
                            ("Verification", "verification_state"),
                            ("Owner", "owner_id"),
                            ("Observed", "last_observed_at"),
                            ("Approval", "approval_status"),
                            ("Confidence", "confidence"),
                        )
                    )
                    + "</small>"
                )
            rows.append(
                "<tr><th>"
                + html.escape(key.replace("_", " "))
                + "</th><td>"
                + escaped(item)
                + note
                + "</td></tr>"
            )
        heading = "<h3>" + escaped(value["name"]) + "</h3>" if value.get("name") else ""
        return heading + "<table>" + "".join(rows) + "</table>" + "".join(children)

    body = "".join(
        "<section><h2>"
        + html.escape(key.replace("_", " "))
        + "</h2>"
        + render(value)
        + "</section>"
        for key, value in snapshot.items()
        if key != "schema_version"
    )
    return (
        """<!doctype html><html lang="en"><head><meta charset="utf-8"><style>
    @page { size:A4; margin:16mm; @bottom-center { content:"AXION · " counter(page); font-size:8pt; } }
    body {font-family:DejaVu Sans,sans-serif;font-size:9pt;color:#172a22;line-height:1.35}
    h1 {font-size:24pt} h2 {font-size:17pt;margin-top:20pt} h3 {font-size:11pt;margin-top:14pt}
    table {width:100%;border-collapse:collapse;margin-bottom:10pt;table-layout:fixed}
    th,td {text-align:left;vertical-align:top;padding:4pt;border-bottom:0.5pt solid #dce5df;overflow-wrap:anywhere}
    th {width:25%;font-weight:normal;color:#3e5b4d} small {display:block;font-size:7pt;color:#476352;margin-top:3pt}
    </style></head><body><h1>Digital Environment Profile</h1>"""
        + "<p>Version "
        + str(version.version_number)
        + " · "
        + html.escape(version.approval_status)
        + "</p><p>"
        + html.escape(version.approval_reason or "Awaiting administrator review.")
        + "</p><p>Approval and factual verification are separate. Evidence states are preserved as observed at generation.</p>"
        + body
        + "</body></html>"
    )


def render_pdf(version):
    from weasyprint import HTML

    return HTML(string=profile_html(version), url_fetcher=blocked_resource).write_pdf()
