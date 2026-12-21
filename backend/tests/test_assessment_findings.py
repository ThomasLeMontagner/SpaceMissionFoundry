from test_verification_assessment import KEY, sourced
from test_verification_assessment import submit as assess
from test_verification_evidence import submit as evidence
from test_verification_planning import submit as plan
from test_workflow import approve, command, to_ready

PATH = "requirements/req-latency/assessment-findings"
ISSUE = dict(
    issue="The test excludes peak traffic",
    responsible="Ground team",
    severity="critical",
    review_point="System acceptance",
    proposed_resolution="Repeat under peak load",
)


def assessed(client):
    return approve(client, assess(client, sourced(client)).json())


def post(client, model, path, **body):
    return client.post(
        f"/api/missions/{model['id']}/{path}",
        json={"revision": model["revision"], **body},
    )


def create_finding(client, m, **overrides):
    updated = command(client, m, PATH, **{**ISSUE, **overrides})
    (key,) = updated["entities"].keys() - m["entities"].keys()
    return updated, key


def act(client, m, key, action, **extra):
    return command(
        client,
        m,
        f"assessment-findings/{key}/actions",
        action=action,
        reason=f"Owner review for {action}",
        **extra,
    )


def test_resolution_history_and_revision_binding(client):
    original = assessed(client)
    m, key = create_finding(client, original)
    f = m["entities"][key]
    assert f["kind"] == "ReviewFinding" and f["state"] == "open"
    assert f["data"]["assessment_revision"] == original["entities"][KEY]["revision"]
    assert f["relations"] == [{"type": "depends_on", "target": KEY}]
    assert "reject" not in f["data"]["available_actions"]
    assert post(client, m, PATH, **ISSUE).status_code == 409
    steps = [
        ("propose", "proposed"),
        ("return", "open"),
        ("propose", "proposed"),
        ("resolve", "resolved"),
        ("verify", "verified"),
        ("close", "closed"),
        ("reopen", "open"),
    ]
    first = m
    for action, state in steps:
        m = act(client, m, key, action)
        finding = m["entities"][key]
        assert finding["state"] == state
        assert finding["data"]["history"][-1]["revision"] == m["revision"]
        assert finding["data"]["history"][-1]["actor"] == "human"
        assert m["entities"][KEY] == original["entities"][KEY]
    assert [entry["action"] for entry in finding["data"]["history"]] == [
        "raise",
        *[s[0] for s in steps],
    ]
    assert finding["data"]["resolution"] == ""
    root = f"/api/missions/{m['id']}"
    assert client.get(root).json() == m
    assert client.get(f"{root}/revisions/{first['revision']}").json() == first


def test_baseline_gate_survives_evidence_change_waiver_and_reopening(client):
    m = to_ready(client)
    m = approve(client, plan(client, m).json())
    m = approve(client, evidence(client, m).json())
    m = approve(client, assess(client, m).json())
    m, key = create_finding(client, m)

    def blocked(m):
        response = post(client, m, "baseline", name="Concept", confirm=True)
        assert response.status_code == 409 and "critical" in response.text

    blocked(m)
    m = approve(client, evidence(client, m, source="Peak load run", finding="contradicts").json())
    assert m["entities"][KEY]["state"] == "superseded"
    assert m["entities"][key]["state"] == "open"
    assert post(client, m, PATH, **{**ISSUE, "issue": "Different issue"}).status_code == 409
    m = approve(client, assess(client, m).json())
    assert m["entities"][key]["data"]["conclusion"] == "supported"
    assert m["entities"][KEY]["data"]["conclusion"] == "disputed"
    m = act(client, m, key, "propose")
    blocked(m)
    m = act(client, m, key, "waive", confirm_waiver=True)
    baseline = command(client, m, "baseline", name="Owner waiver", confirm=True)
    decision = baseline["entities"]["baseline-approval"]["data"]
    assert decision["assessment_findings"] == [
        {"id": key, "severity": "critical", "state": "waived"}
    ]
    assert "req-latency" in decision["outstanding_requirements"]
    assert (
        post(
            client,
            baseline,
            f"assessment-findings/{key}/actions",
            action="reopen",
            reason="Revisit waiver",
        ).status_code
        == 409
    )
    reopened = command(client, baseline, "reopen", reason="Revisit risk")
    reopened = act(client, reopened, key, "reopen")
    blocked(reopened)
    root = f"/api/missions/{m['id']}/export"
    assert (
        client.get(root + "/json", params={"baseline_id": baseline["baseline"]}).json() == baseline
    )
    for fmt in ["md", "csv"]:
        assert (
            ISSUE["issue"]
            in client.get(root + "/" + fmt, params={"baseline_id": baseline["baseline"]}).text
        )


def test_invalid_actions_and_unauthorized_targets_are_atomic(client):
    before = sourced(client)
    assert post(client, before, PATH, **ISSUE).status_code == 409
    m = approve(client, assess(client, before).json())
    for overrides in [
        {"severity": "fatal"},
        {"issue": "   "},
        {"review_point": " "},
        {"assessment_revision": 1},
        {"owner": "review"},
    ]:
        assert post(client, m, PATH, **{**ISSUE, **overrides}).status_code == 422
    m, key = create_finding(client, m)
    path = f"assessment-findings/{key}/actions"
    for overrides in [
        {"action": "close"},
        {"action": "reject"},
        {"action": "waive"},
        {"action": "resolve"},
        {"confirm_waiver": True},
        {"revision": 0},
        {"reason": "  "},
        {"state": "closed"},
    ]:
        assert post(
            client, m, path, **{"action": "propose", "reason": "Investigate", **overrides}
        ).status_code in {409, 422}
    assert (
        post(
            client,
            m,
            f"assessment-findings/{KEY}/actions",
            action="waive",
            reason="No authority",
            confirm_waiver=True,
        ).status_code
        == 409
    )
    assert client.get(f"/api/missions/{m['id']}").json() == m
    pending = assess(client, m, limitations="More work needed").json()
    assert post(client, pending, path, action="propose", reason="Repeat test").status_code == 409
    archived = command(client, pending, "archive", archived=True)
    assert post(client, archived, path, action="propose", reason="Repeat test").status_code == 409


def test_noncritical_rejection_and_independent_findings_protected(client):
    m, key = create_finding(client, assessed(client), severity="major")
    m = act(client, m, key, "reject")
    assert m["entities"][key]["state"] == "rejected"
    assert act(client, m, key, "reopen")["entities"][key]["state"] == "open"
    ready = to_ready(client)
    assert (
        post(
            client,
            ready,
            "assessment-findings/review-latency/actions",
            action="reopen",
            reason="Change independent decision",
        ).status_code
        == 409
    )
