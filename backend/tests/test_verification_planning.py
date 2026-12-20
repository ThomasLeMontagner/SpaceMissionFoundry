import pytest
from test_requirement_creation import pending, ready
from test_workflow import approve, command, to_ready, to_trade

from app.domain.models import Model, Proposal
from app.domain.protocol import validate

PLAN = "verification-plan-req-latency"
DRAFT = dict(
    method="test",
    level="system",
    success_criterion="Deliver each scene within 30 minutes of acquisition.",
    required_evidence="Time-correlated acquisition and receipt logs",
    responsible="Ground segment lead",
    review_point="System acceptance",
    rationale="Measure end-to-end delay under realistic load",
)


def submit(client, m, key="req-latency", **changes):
    return client.post(
        f"/api/missions/{m['id']}/requirements/{key}/verification-plan",
        json={"revision": m["revision"], **DRAFT, **changes},
    )


def test_review_replace_and_history(client):
    original = ready(client)
    proposed = submit(client, original, responsible="  Ground segment lead ").json()
    assert proposed["entities"] == original["entities"]
    assert pending(proposed)["operations"][0]["action"] == "add"
    accepted = approve(client, proposed)
    plan = accepted["entities"][PLAN]
    assert plan["state"] == "accepted"
    assert plan["relations"] == [{"type": "depends_on", "target": "req-latency"}]
    assert plan["data"] == {
        **DRAFT,
        "requirement": "req-latency",
        "requirement_revision": original["entities"]["req-latency"]["revision"],
    }
    assert submit(client, accepted).status_code == 409
    updated = submit(client, accepted, method="demonstration").json()
    assert pending(updated)["operations"][0]["action"] == "replace"
    assert updated["entities"][PLAN] == plan
    changed = approve(client, updated)
    assert changed["entities"][PLAN]["data"]["method"] == "demonstration"
    assert changed["entities"][PLAN]["created_at"] == plan["created_at"]
    root = f"/api/missions/{original['id']}"
    assert client.get(root).json() == changed
    assert client.get(f"{root}/revisions/{accepted['revision']}").json() == accepted


@pytest.mark.parametrize("action", ["reject", "challenge"])
def test_unapproved_replacement_preserves_plan(client, action):
    accepted = approve(client, submit(client, ready(client)).json())
    proposed = submit(client, accepted, level="component").json()
    p = pending(proposed)
    result = command(
        client, proposed, f"proposals/{p['id']}/decision", action=action, reason="Review the scope"
    )
    assert result["entities"][PLAN] == accepted["entities"][PLAN]
    if action == "challenge":
        assert submit(client, result).status_code == 409


def test_plan_invalidated_by_requirement_change_and_reapproved_after_recalculation(client):
    m = approve(client, submit(client, to_trade(client)).json())
    m = approve(
        client,
        command(
            client,
            m,
            "objects/req-latency/edit",
            changes={"priority": "should"},
            reason="Update criticality",
        ),
    )
    assert m["entities"][PLAN]["state"] == "superseded"
    if m["phase"] == "Impact review":
        m = command(client, m, "review-impact", confirm=True, reason="Reviewed dependencies")
    m = command(client, m, "advance")
    assert m["entities"][PLAN]["state"] == "superseded"
    renewed = approve(client, submit(client, m).json())
    assert renewed["entities"][PLAN]["state"] == "accepted"
    assert (
        renewed["entities"][PLAN]["data"]["requirement_revision"]
        == m["entities"]["req-latency"]["revision"]
    )
    assert renewed["entities"]["check-req-latency-selective"]["data"]["status"] == "unverified"


def test_planning_preserves_review_results_obligations_and_baseline(client):
    old = to_ready(client)
    proposed = submit(client, old).json()
    m = approve(client, proposed)
    assert (m["phase"], m["selected"]) == (old["phase"], old["selected"])
    assert all(m["entities"][key] == item for key, item in old["entities"].items())
    baseline = command(client, m, "baseline", name="Planned testing", confirm=True)
    assert (
        "req-latency"
        in baseline["entities"]["baseline-approval"]["data"]["outstanding_requirements"]
    )
    assert submit(client, baseline, method="review").status_code == 409
    root = f"/api/missions/{m['id']}/export"
    assert client.get(root + "/json").json() == baseline
    for fmt in ("csv", "md"):
        report = client.get(root + "/" + fmt).text
        assert "VerificationPlan" in report and DRAFT["required_evidence"] in report


def test_restore_never_rebinds_approved_or_pending_work_to_a_changed_requirement(client):
    accepted = approve(client, submit(client, ready(client)).json())
    proposed = submit(client, accepted, method="inspection").json()
    proposal_id = pending(proposed)["id"]
    rejected = command(
        client, proposed, f"proposals/{proposal_id}/decision", action="reject", reason="Keep test"
    )
    changed = approve(
        client,
        command(
            client,
            rejected,
            "objects/req-latency/edit",
            changes={"priority": "should"},
            reason="Update criticality",
        ),
    )
    restored = command(client, changed, "restore", source_revision=proposed["revision"])
    assert restored["entities"][PLAN]["state"] == "superseded"
    assert restored["proposals"][proposal_id]["status"] == "superseded"
    assert submit(client, restored).status_code == 200
    original = client.get(f"/api/missions/{proposed['id']}/revisions/{proposed['revision']}").json()
    assert original == proposed


def test_plan_guards_and_revalidation(client):
    m = ready(client)
    for key in ("objective", "missing"):
        assert submit(client, m, key).status_code == 409
    assert submit(client, m, revision=m["revision"] - 1).status_code == 409
    for changes in (
        {"responsible": "  "},
        {"level": "unknown"},
        {"method": "guess"},
        {"success_criterion": " "},
        {"required_evidence": "X" * 2001},
        {"status": "pass"},
        {"requirement_revision": 5},
        {"review_point": ""},
    ):
        assert submit(client, m, **changes).status_code == 422
    assert client.get(f"/api/missions/{m['id']}").json() == m
    proposed = submit(client, m).json()
    assert submit(client, proposed).status_code == 409
    model = Model.model_validate(proposed)
    proposal = Proposal.model_validate(pending(proposed))
    validate(model, proposal)
    for field, value in (("agent", "systems"), ("proposal_type", "design change")):
        with pytest.raises(ValueError):
            validate(model, proposal.model_copy(update={field: value}))
    forged = proposal.model_copy(deep=True)
    forged.operations[0].entity.data["status"] = "pass"
    with pytest.raises(ValueError):
        validate(model, forged)
    model.entities["req-latency"].revision += 1
    with pytest.raises(ValueError, match="current requirement"):
        validate(model, proposal)
    model.entities["req-latency"].state = "stale"
    with pytest.raises(ValueError, match="accepted requirement"):
        validate(model, proposal)
    archived = command(client, proposed, "archive", archived=True)
    assert submit(client, archived).status_code == 409
