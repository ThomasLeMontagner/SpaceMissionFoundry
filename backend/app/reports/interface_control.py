"""Printable draft interface control document for one stored mission snapshot."""

from html import escape

from app.domain.engineering_inputs import Quantity
from app.domain.interfaces import DataContract, validate_endpoints
from app.domain.models import Entity, Model

STYLE = """
* {box-sizing:border-box}
body {margin:0 auto;padding:clamp(16px,4vw,48px);max-width:980px;color:#192f42;
      background:white;font:15px/1.5 system-ui,sans-serif;overflow-wrap:anywhere}
header {border-top:5px solid #136a70;padding-top:12px}
small {font-weight:700;letter-spacing:.1em;color:#136a70;text-transform:uppercase}
h1,h2,h3 {line-height:1.2;margin:.6em 0}
h1 {font-size:clamp(24px,4vw,36px)} h2 {font-size:22px} h3 {font-size:16px}
section,footer {margin-top:24px;padding-top:16px;border-top:1px solid #b3c4cf}
p {margin:.5em 0} table {width:100%;border-collapse:collapse;table-layout:fixed;margin:12px 0}
th,td {padding:8px;text-align:left;vertical-align:top;border-bottom:1px solid #d6e0e6}
th {background:#eff5f7;width:28%}
aside {padding:12px 16px;margin-top:16px;background:#fff6e3;border-left:4px solid #b36500}
ul {padding-left:20px;margin:6px 0}
footer {font-size:13px;color:#41596b}
@media print {
  @page {margin:14mm}
  body {padding:0;font-size:10pt;line-height:1.35}
  h1 {font-size:20pt} h2 {font-size:15pt} h3 {font-size:12pt}
  h1,h2,h3,small {break-after:avoid}
  section,footer,aside {margin-top:12px;padding-top:8px}
  th,td {padding:4px 6px} table {margin:6px 0}
  tr,aside,li {break-inside:avoid}
  section+section {break-before:page}
}
"""


def text(value: object) -> str:
    if isinstance(value, list):
        return " · ".join(text(v) for v in value) or "Not declared"
    if value is None or not str(value).strip():
        return "Not declared"
    return escape(str(value))


def table(rows: list[tuple[str, object]]) -> str:
    body = "".join(
        f'<tr><th scope="row">{text(label)}</th><td>{text(value)}</td></tr>'
        for label, value in rows
    )
    return f"<table>{body}</table>"


def endpoint(model: Model, key: str) -> str:
    item = model.entities.get(key)
    if not item or item.kind != "Component":
        return f"{key} · unresolved component"
    if item.state != "accepted":
        return f"{key} · {item.state} · review required"
    return f"{item.title} ({key}) · {item.owner} · r{item.revision}"


def recorded_checks(
    model: Model, interface: Entity, ids: list[str], contract: DataContract | None
) -> tuple[str, str]:
    """Only show recorded outcomes bound to these exact declarations and components."""
    check = model.entities.get(f"interface-check-{interface.id}")
    components = [model.entities[key] for key in ids if key in model.entities]
    if any(item.state == "stale" for item in components) or (check and check.state == "stale"):
        return "stale", "Review changed components and recalculate the interface checks."
    if not check or check.kind != "VerificationItem" or check.state != "accepted":
        return (
            "unverified",
            "No approved check is available. Recalculate after reviewing the contract.",
        )
    data = check.data
    inputs = {key: interface.data.get(key) for key in ("endpoints", "data_contract")}
    evidence = [
        dict(id=item.id, kind=item.kind, state=item.state, revision=item.revision)
        for item in components
    ]
    if (
        data.get("interface") != interface.id
        or data.get("check_type") != "interface_consistency"
        or data.get("interface_revision") != interface.revision
        or data.get("inputs") != inputs
        or data.get("endpoint_evidence") != evidence
        or data.get("status") == "stale"
    ):
        return "stale", "Recorded evidence does not match this revision. Review and recalculate."
    rows = data.get("checks")
    status = data.get("status")
    if (
        status not in ("pass", "fail", "unverified")
        or not isinstance(data.get("source_revision"), int)
        or not 0 <= data["source_revision"] <= model.revision
        or data.get("tool") != "data-interface-consistency"
        or not data.get("tool_version")
        or not isinstance(rows, list)
        or not rows
        or not all(
            isinstance(row, dict)
            and isinstance(row.get("check"), str)
            and row.get("reason")
            and row.get("status") in ("pass", "fail", "unverified")
            for row in rows
        )
    ):
        return "unverified", "Recorded results are incomplete. Recalculate the interface checks."
    if status == "pass" and (
        len(set(ids)) != 2
        or len(ids) != 2
        or len(components) != 2
        or any(c.kind != "Component" or c.state != "accepted" for c in components)
        or not contract
        or {contract.source_endpoint, contract.sink_endpoint} != set(ids)
        or not (contract.source_protocol or "").strip()
        or not (contract.sink_protocol or "").strip()
        or contract.source_rate is None
        or contract.sink_capacity is None
        or {row.get("check") for row in rows} != {"endpoints", "direction", "protocol", "rate"}
        or any(row["status"] != "pass" for row in rows)
    ):
        return (
            "unverified",
            "Recorded results lack complete supporting evidence. Review and recalculate.",
        )
    details = [
        f"<p>{text(check.id)} · r{check.revision} · {text(data.get('tool'))} "
        f"v{text(data.get('tool_version'))} · source revision {text(data.get('source_revision'))}</p><ul>"
    ]
    for row in rows:
        details.append(
            f"<li><b>{text(row.get('check'))} · {text(row['status'])}</b> — {text(row['reason'])}"
        )
        if row.get("margin_bits_per_second") is not None:
            details.append(f" Margin {text(row['margin_bits_per_second'])} bit/s.")
        details.append("</li>")
    return str(status), "".join(details) + "</ul>"


def contract_table(contract: DataContract) -> str:
    def rate(value: Quantity | None) -> str | None:
        if value is None:
            return None
        return f"{str(value.value).removesuffix('.0')} {value.unit}"

    return table(
        [
            ("Sender", contract.source_endpoint),
            ("Sender protocol", contract.source_protocol),
            ("Peak rate", rate(contract.source_rate)),
            ("Receiver", contract.sink_endpoint),
            ("Receiver protocol", contract.sink_protocol),
            ("Capacity", rate(contract.sink_capacity)),
        ]
    )


def document(model: Model) -> str:
    interfaces = sorted(
        (item for item in model.entities.values() if item.kind == "Interface"),
        key=lambda item: item.id,
    )
    sections: list[str] = []
    actions: list[str] = []
    for item in interfaces:
        if item.state == "stale":
            actions.append(f"{text(item.id)} · stale interface omitted. Review its design inputs.")
        if item.state != "accepted":
            continue
        data = item.data
        try:
            ids = validate_endpoints(data.get("endpoints"))
        except ValueError:
            ids = []
        try:
            contract = DataContract.model_validate(data.get("data_contract"))
            declaration = contract_table(contract)
        except ValueError:
            contract = None
            declaration = (
                "<p>No valid approved data contract. Protocols and rates remain unspecified.</p>"
            )
        status, checks = recorded_checks(model, item, ids, contract)
        if status != "pass":
            action = {
                "stale": "Review changed inputs and recalculate.",
                "unverified": "Complete the data contract and recalculate.",
                "fail": "Resolve failed checks before selecting or approving a concept.",
            }[status]
            actions.append(f"{text(item.id)} · {status} — {action}")
        definition = table(
            [
                ("Interface ID", item.id),
                ("Responsible owner", item.owner),
                ("Classification", item.classification),
                ("Endpoints", [endpoint(model, key) for key in ids]),
                ("Exchanges", data.get("exchanges")),
                ("Direction", data.get("direction")),
                ("Medium", data.get("medium")),
                ("Constraints", data.get("constraints")),
            ]
        )
        sections.append(f"""<section><small>Interface {len(sections) + 1:02d} · r{item.revision}</small>
<h2>{text(item.title)}</h2>{definition}
<h3>Approved data contract</h3>{declaration}
<h3>Recorded consistency · {status}</h3><div>{checks}</div></section>""")
    outstanding = "<ul>" + "".join(f"<li>{action}</li>" for action in actions) + "</ul>"
    baseline = model.entities.get(model.baseline) if model.baseline else None
    source = (
        f"Baseline {text(baseline.title)} · {text(model.baseline)}"
        if baseline
        else "Working revision"
    )
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Interface control document · {text(model.name)} · r{model.revision}</title>
<style>{STYLE}</style></head><body>
<header><small>Mission Foundry · Concept draft · Revision {model.revision}</small>
<h1>Interface control document</h1><h2>{text(model.name)}</h2>
<p>{source} · Mission {text(model.id)}</p>
<p>Selected concept · {text(model.selected)} &nbsp; / &nbsp; Accepted interfaces · {len(sections)}</p>
</header>
{"<aside><b>Open review items</b>" + outstanding + "</aside>" if actions else ""}
{"".join(sections) or "<p>No accepted interfaces in this revision. Approve architecture interfaces first.</p>"}
<footer>Scope · Accepted interface declarations only. Both reference concepts share these interfaces.
Recorded checks cover endpoint roles, protocol names and declared peak rates.
Electrical, mechanical, thermal, timing and packet-level compatibility require separate verification.
This draft grants no approval or verification credit.</footer></body></html>"""
