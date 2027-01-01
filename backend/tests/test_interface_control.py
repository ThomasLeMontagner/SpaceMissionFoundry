from copy import deepcopy

import pytest
from test_interface_checks import contract, model
from test_iteration import edit
from test_workflow import approve, command, create, to_ready, to_trade

from app.reports.interface_control import document
from app.services.interface_checks import refresh_interfaces


def test_document_includes_only_accepted_interfaces_and_escapes_all_declarations():
    m = model()
    m.name = "<script>alert(1)</script>"
    item = m.entities["interface"]
    item.data["constraints"] = ["<img src=x onerror=alert(1)>"]
    item.data["data_contract"] = contract()
    m.entities["imager"].title = "Camera & detector"
    for state in ("rejected", "proposed", "superseded", "stale"):
        other = item.model_copy(update={"id": state, "title": f"Hidden {state}", "state": state})
        m.entities[state] = other
    refresh_interfaces(m)
    original = m.model_copy(deep=True)
    html = document(m)
    assert m == original
    assert "Accepted interfaces · 1" in html and "Hidden" not in html
    assert "stale interface omitted" in html
    assert "<script>" not in html and "<img" not in html
    assert "&lt;script&gt;" in html and "&lt;img" in html
    assert "Camera &amp; detector" in html and "Image packets" in html
    assert "SpaceWire" in html and "20000 kbit/s" in html and "20 Mbit/s" in html
    assert "Margin 0.0 bit/s" in html and "Recorded consistency · pass" in html


@pytest.mark.parametrize("change", ["endpoint", "contract", "check", "missing", "incomplete"])
def test_obsolete_or_incomplete_evidence_never_shows_a_prior_pass(change):
    m = model()
    item = m.entities["interface"]
    item.data["data_contract"] = contract()
    refresh_interfaces(m)
    check = m.entities["interface-check-interface"]
    if change == "endpoint":
        m.entities["imager"].revision += 1
    elif change == "contract":
        item.data["data_contract"] = deepcopy(contract())
        item.data["data_contract"]["sink_protocol"] = "CAN"
    elif change == "check":
        check.state = "stale"
    elif change == "missing":
        del m.entities[check.id]
    else:
        check.data["checks"] = []
    html = document(m)
    assert "· pass" not in html and "Margin" not in html
    assert "Open review items" in html
    assert ("unverified" if change in {"missing", "incomplete"} else "stale") in html


def test_snapshot_is_read_only_excludes_pending_data_and_retains_failures(client):
    m = to_trade(client)
    path = f"/api/missions/{m['id']}/interface-control"
    revision = m["revision"]
    response = client.get(path, params={"revision": revision})
    assert response.status_code == 200 and response.headers["content-type"].startswith("text/html")
    assert f"interface-control-r{revision}.html" in response.headers["content-disposition"]
    assert "Recorded consistency · unverified" in response.text
    proposed = {**contract(), "sink_protocol": "CAN"}
    m = edit(client, m, "interface", {"data_contract": proposed})
    assert "CAN" not in client.get(path).text
    m = approve(client, m)
    assert "Recorded consistency · stale" in client.get(path).text
    m = command(client, m, "advance")
    current = client.get(path).text
    assert "protocol · fail" in current and "CAN" in current
    assert client.get(path, params={"revision": revision}).content == response.content
    assert client.get(f"/api/missions/{m['id']}").json() == m
    assert client.get(path, params={"revision": m["revision"] + 1}).status_code == 404
    assert client.get(path, params={"revision": -1}).status_code == 422


def test_baseline_is_mission_scoped_and_immutable_after_reopening(client, monkeypatch):
    m = command(client, to_ready(client), "baseline", name="Control snapshot", confirm=True)
    path = f"/api/missions/{m['id']}/interface-control"
    params = {"baseline_id": m["baseline"]}
    saved = client.get(path, params=params)
    assert saved.status_code == 200 and "Baseline Control snapshot" in saved.text
    assert client.get(path, params={**params, "revision": 0}).status_code == 422
    command(client, m, "reopen", reason="Revisit interface choices")
    assert client.get(path, params=params).content == saved.content
    assert "Baseline Control snapshot" not in client.get(path).text
    other = create(client)
    other_path = f"/api/missions/{other['id']}/interface-control"
    assert client.get(other_path, params=params).status_code == 409
    assert "No accepted interfaces" in client.get(other_path).text
    monkeypatch.setenv("MISSION_OWNER_TOKEN", "private")
    assert client.get(path).status_code == 401
    assert (
        client.get(path, params=params, headers={"Authorization": "Bearer private"}).content
        == saved.content
    )


def test_multiple_interfaces_preserve_rate_precision_and_limit_endpoint_details():
    m = model()
    item = m.entities["interface"]
    item.data["data_contract"] = contract()
    item.data["data_contract"]["source_rate"]["value"] = 19.99999997
    other = item.model_copy(deep=True)
    other.id = "aux"
    other.title = "Auxiliary bus"
    other.data.update(endpoints=["imager", "unapproved"], data_contract=None)
    m.entities["aux"] = other
    m.entities["unapproved"] = m.entities["bus-component"].model_copy(
        update={"id": "unapproved", "title": "Secret proposed title", "state": "proposed"}
    )
    refresh_interfaces(m)
    html = document(m)
    assert "Accepted interfaces · 2" in html
    assert html.index("Auxiliary bus") < html.index(item.title)
    assert "unapproved · proposed · review required" in html
    assert "Secret proposed title" not in html
    assert "19.99999997 Mbit/s" in html
    assert "Recorded consistency · unverified" in html
    assert "Recorded consistency · pass" in html
