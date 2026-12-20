import pytest
from test_requirement_creation import pending
from test_verification_evidence import planned, records
from test_verification_evidence import submit as evidence
from test_verification_planning import PLAN
from test_verification_planning import submit as plan
from test_workflow import approve, command, to_ready

from app.domain.models import Model, Proposal
from app.domain.protocol import validate
from app.domain.verification_assessment import conclusion

KEY = "verification-assessment-req-latency"
NOTES = dict(
    rationale="Compared acquisition and receipt timestamps",
    limitations="Only bench conditions were exercised",
    follow_up="Repeat the test with representative network loads",
)


def submit(client, m, **overrides):
    return client.post(
        f"/api/missions/{m['id']}/requirements/req-latency/verification-assessment",
        json={"revision": m["revision"], **NOTES, **overrides},
    )


def sourced(client):
    return approve(client, evidence(client, planned(client)).json())


@pytest.mark.parametrize(
    "findings, result",
    [
        ({"supports"}, "supported"),
        ({"contradicts"}, "contradicted"),
        ({"inconclusive"}, "inconclusive"),
        ({"supports", "inconclusive"}, "inconclusive"),
        ({"contradicts", "inconclusive"}, "inconclusive"),
        ({"supports", "contradicts", "inconclusive"}, "disputed"),
    ],
)
def test_conservative_conclusions(findings, result):
    assert conclusion(findings) == result


def test_disputed_assessment_and_baseline_preserve_all_sources_and_obligations(client):
    m = approve(client, plan(client, to_ready(client)).json())
    m = approve(client, evidence(client, m).json())
    m = approve(
        client,
        evidence(
            client, m, source="Run 13", finding="contradicts", excerpt="35 minutes measured"
        ).json(),
    )
    proposed = submit(client, m).json()
    assert proposed["entities"] == m["entities"]
    refs = {e["id"]: e["revision"] for e in records(m)}
    assert pending(proposed)["evidence_references"] == sorted(refs)
    accepted = approve(client, proposed)
    claim = accepted["entities"][KEY]
    assert claim["kind"] == "Claim" and claim["classification"] == "Unknown"
    assert claim["state"] == "accepted" and claim["owner"] == "human"
    assert claim["data"]["conclusion"] == "disputed"
    assert claim["data"]["evidence_revisions"] == refs
    assert {r["target"] for r in claim["relations"] if r["type"] == "evidenced_by"} == set(refs)
    assert claim["data"]["plan_revision"] == m["entities"][PLAN]["revision"]
    assert claim["data"]["requirement_revision"] == m["entities"]["req-latency"]["revision"]
    assert all(accepted["entities"][k] == v for k, v in m["entities"].items())
    assert (accepted["selected"], accepted["phase"]) == (m["selected"], m["phase"])
    baseline = command(client, accepted, "baseline", name="Disputed assessment", confirm=True)
    assert (
        "req-latency"
        in baseline["entities"]["baseline-approval"]["data"]["outstanding_requirements"]
    )
    assert submit(client, baseline, follow_up="Repeat").status_code == 409
    root = f"/api/missions/{m['id']}/export"
    assert client.get(root + "/json").json() == baseline
    for fmt in ["md", "csv"]:
        report = client.get(root + "/" + fmt).text
        assert KEY in report and "disputed" in report and NOTES["limitations"] in report


def test_new_source_requires_reassessment_and_keeps_prior_snapshot(client):
    old = approve(client, submit(client, sourced(client)).json())
    assert submit(client, old).status_code == 409
    proposed = evidence(client, old, source="New run").json()
    assert proposed["entities"][KEY] == old["entities"][KEY]
    rejected = command(
        client,
        proposed,
        f"proposals/{pending(proposed)['id']}/decision",
        action="reject",
        reason="Wrong run",
    )
    assert rejected["entities"][KEY] == old["entities"][KEY]
    updated = approve(client, evidence(client, rejected, source="Another run").json())
    assert updated["entities"][KEY]["state"] == "superseded"
    reassessed = approve(client, submit(client, updated).json())
    assert reassessed["entities"][KEY]["state"] == "accepted"
    assert len(reassessed["entities"][KEY]["data"]["evidence_revisions"]) == 2
    revised = approve(client, submit(client, reassessed, follow_up="Additional review").json())
    assert revised["entities"][KEY]["data"]["follow_up"] == "Additional review"
    assert client.get(f"/api/missions/{old['id']}/revisions/{old['revision']}").json() == old


@pytest.mark.parametrize("action", ["reject", "challenge"])
def test_unapproved_revisions_leave_claim_unchanged(client, action):
    m = approve(client, submit(client, sourced(client)).json())
    proposed = submit(client, m, rationale="Updated assessment").json()
    result = command(
        client,
        proposed,
        f"proposals/{pending(proposed)['id']}/decision",
        action=action,
        reason="Clarify assumptions",
    )
    assert result["entities"][KEY] == m["entities"][KEY]


def test_guards_and_revalidation_at_approval(client):
    m = planned(client)
    assert submit(client, m).status_code == 409
    m = approve(client, evidence(client, m).json())
    for changes in (
        {"conclusion": "supported"},
        {"evidence_revisions": {}},
        {"follow_up": "   "},
        {"limitations": "x" * 2001},
    ):
        assert submit(client, m, **changes).status_code == 422
    assert submit(client, m, revision=0).status_code == 409
    proposed = submit(client, m).json()
    assert submit(client, proposed).status_code == 409
    model = Model.model_validate(proposed)
    p = Proposal.model_validate(pending(proposed))
    validate(model, p)
    for field, value in (
        ("agent", "systems"),
        ("proposal_type", "design change"),
        ("evidence_references", []),
    ):
        with pytest.raises(ValueError):
            validate(model, p.model_copy(update={field: value}))
    forged = p.model_copy(deep=True)
    forged.operations[0].entity.data["conclusion"] = "pass"
    with pytest.raises(ValueError):
        validate(model, forged)
    model.entities[p.evidence_references[0]].revision += 1
    with pytest.raises(ValueError, match="all current evidence"):
        validate(model, p)
    archived = command(client, proposed, "archive", archived=True)
    assert submit(client, archived).status_code == 409


@pytest.mark.parametrize("edit", ["plan", "requirement"])
def test_changed_dependencies_and_restore_cannot_rebind_assessments(client, edit):
    m = approve(client, submit(client, sourced(client)).json())
    proposed = submit(client, m, limitations="Updated limits").json()
    pid = pending(proposed)["id"]
    rejected = command(
        client, proposed, f"proposals/{pid}/decision", action="reject", reason="Wrong scope"
    )
    if edit == "plan":
        change = plan(client, rejected, method="inspection").json()
    else:
        change = command(
            client,
            rejected,
            "objects/req-latency/edit",
            changes={"priority": "should"},
            reason="Change priority",
        )
    changed = approve(client, change)
    assert changed["entities"][KEY]["state"] == "superseded"
    assert submit(client, changed).status_code == 409
    restored = command(client, changed, "restore", source_revision=proposed["revision"])
    assert restored["entities"][KEY]["state"] == "superseded"
    assert restored["proposals"][pid]["status"] == "superseded"
