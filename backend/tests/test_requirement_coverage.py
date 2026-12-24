import csv
import io

from test_assessment_findings import act, assessed, create_finding
from test_requirement_checks import criterion, revise
from test_traceability import model, node
from test_verification_assessment import submit as assess
from test_verification_evidence import submit as evidence
from test_verification_planning import submit as plan
from test_workflow import approve, to_trade

from app.domain.models import Model
from app.domain.traceability import report


def coverage(data, key="req-latency"):
    return next(row["coverage"] for row in data["requirements"] if row["id"] == key)


def test_empty_and_mixed_paths_count_requirements_once():
    empty = report(model())["coverage"]
    assert empty["total"] == empty["planned"] == 0
    assert sum(empty["checks"]["wide"].values()) == 0
    data = report(
        model(
            node("obj", "Objective"),
            node("good", parents=["obj"], allocations=["direct", "fn"]),
            node("child", parents=["good"]),
            node("stale", parents=["obj"], allocations=["direct"], state="stale"),
            node("cycle", parents=["cycle", "obj"], allocations=["direct"]),
            node("legacy", parents=["obj"], allocations=["missing", "direct"]),
            node("inactive", state="rejected"),
            node("fn", "Function", allocations=["direct"]),
            node("direct", "Component"),
        )
    )
    summary = data["coverage"]
    assert summary["total"] == 5 and summary["complete"] == 1
    assert coverage(data, "good")["complete"]
    assert not coverage(data, "child")["complete"]
    assert summary["checks"]["wide"] == {"pass": 0, "fail": 0, "unverified": 4, "stale": 1}


def test_current_sources_disputes_and_critical_issues_are_independent(client):
    m, key = create_finding(client, assessed(client))
    m, other = create_finding(client, m, issue="Ground coverage uncertain")
    root = f"/api/missions/{m['id']}"
    url = root + "/traceability"
    original = client.get(url).json()
    counts = original["coverage"]
    assert counts["planned"] == counts["evidenced"] == counts["assessed"] == counts["blocked"] == 1
    assert coverage(original)["conclusion"] == "supported"
    assert counts["checks"]["wide"]["pass"] == 0
    assert coverage(original)["critical_findings"] == sorted([key, other])
    pending = evidence(client, m, source="Run 13", finding="contradicts").json()
    assert client.get(url).json()["coverage"] == counts
    changed = approve(client, pending)
    current = client.get(url).json()
    assert current["coverage"]["assessed"] == 0
    assert current["coverage"]["evidenced"] == 1 and len(coverage(current)["sources"]) == 2
    assert coverage(current)["assessment"] is None
    reviewed = approve(client, assess(client, changed).json())
    reviewed = act(client, reviewed, key, "waive", confirm_waiver=True)
    reviewed = act(client, reviewed, other, "propose")
    disputed = client.get(url).json()
    assert coverage(disputed)["conclusion"] == "disputed"
    assert disputed["coverage"]["assessed"] == 1
    assert coverage(disputed)["critical_findings"] == [other]
    exported = client.get(url + "/export/csv").text
    rows = list(csv.DictReader(io.StringIO(exported)))
    assert len(rows) == counts["total"]
    row = next(r for r in rows if r["requirement_id"] == "req-latency")
    assert row["assessment_conclusion"] == "disputed"
    assert row["blocking_assessment_findings"] == other
    assert row["wide_check"] == row["selective_check"] == "unverified"
    assert client.get(root).json() == reviewed
    resolved = act(client, reviewed, other, "resolve")
    approve(client, plan(client, resolved, success_criterion="Updated timing criterion").json())
    latest = client.get(url).json()["coverage"]
    assert latest["planned"] == 1
    assert latest["evidenced"] == latest["assessed"] == latest["blocked"] == 0
    assert client.get(url + f"/export/json?revision={m['revision']}").json() == original


def test_candidate_results_use_the_recorded_evidence_without_recalculation(client):
    m = Model.model_validate(revise(client, to_trade(client), criterion()))
    original = m.model_dump()
    data = report(m)
    assert m.model_dump() == original
    assert coverage(data, "req-launch")["checks"] == {"wide": "pass", "selective": "pass"}
    assert data["coverage"]["checks"]["selective"]["pass"] == 1
    m.entities["wide-mass-analysis"].revision += 1
    del m.entities["selective-mass-analysis"]
    data = report(m)
    assert coverage(data, "req-launch")["checks"] == {"wide": "stale", "selective": "unverified"}
    assert data["coverage"]["checks"]["selective"]["pass"] == 0
