from copy import deepcopy

import pytest
from test_workflow import approve, command, to_ready, to_trade

from app.domain.function_allocation import report
from app.domain.models import Model, Proposal, Relation
from app.domain.protocol import validate


def propose(client, m, targets):
    return client.post(
        f"/api/missions/{m['id']}/objects/detect/edit",
        json=dict(
            revision=m["revision"],
            changes=dict(allocation_ids=targets),
            reason="Review physical implementation responsibility",
        ),
    )


def pending(m):
    return next(p for p in m["proposals"].values() if p["status"] == "submitted")


def test_legacy_adoption_approval_removal_and_history(client):
    m = to_trade(client)
    original = deepcopy(m)
    r = propose(client, m, ["imager"])
    assert r.status_code == 200, r.text
    proposed = r.json()
    assert proposed["entities"] == original["entities"]
    m = approve(client, proposed)
    item = m["entities"]["detect"]
    assert "allocated_element" not in item["data"]
    assert item["data"]["inputs"] == original["entities"]["detect"]["data"]["inputs"]
    assert dict(type="allocated_to", target="imager") in item["relations"]
    assert dict(type="depends_on", target="req-observe") in item["relations"]
    assert m["phase"] == "Impact review"
    m = command(
        client,
        m,
        "review-impact",
        confirm=True,
        reason="Review physical implementation and interfaces",
    )
    m = command(client, m, "advance")
    m = approve(client, propose(client, m, []).json())
    assert not any(r["type"] == "allocated_to" for r in m["entities"]["detect"]["relations"])
    assert (
        client.get(f"/api/missions/{m['id']}/revisions/{original['revision']}").json() == original
    )


@pytest.mark.parametrize(
    "targets", [["missing"], ["detect"], ["objective"], ["imager", "imager"], [""]]
)
def test_invalid_targets_do_not_mutate(client, targets):
    m = to_trade(client)
    assert propose(client, m, targets).status_code in {409, 422}
    assert client.get(f"/api/missions/{m['id']}").json() == m


@pytest.mark.parametrize("action", ["reject", "challenge"])
def test_unapproved_function_assignment_preserves_legacy(client, action):
    m = to_trade(client)
    original = deepcopy(m["entities"])
    m = propose(client, m, ["imager"]).json()
    p = pending(m)
    m = command(
        client,
        m,
        f"proposals/{p['id']}/decision",
        action=action,
        reason="Implementation needs further review",
    )
    assert all(m["entities"][key] == value for key, value in original.items())


def test_raw_proposal_authority_and_acceptance_revalidation(client):
    m = to_trade(client)
    proposed = propose(client, m, ["imager"]).json()
    source = Model.model_validate(proposed)
    p = Proposal.model_validate(pending(proposed))
    p.operations[0].entity.data["performance"] = "Guaranteed"
    with pytest.raises(ValueError, match="only change allocation"):
        validate(source, p)
    p = Proposal.model_validate(pending(proposed))
    source.entities["imager"].state = "rejected"
    with pytest.raises(ValueError, match="accepted or stale"):
        validate(source, p)
    r = client.post(
        f"/api/missions/{m['id']}/objects/detect/edit",
        json=dict(
            revision=m["revision"], changes=dict(title="Alter function"), reason="Not allocation"
        ),
    )
    assert r.status_code == 409


def test_allocated_requirement_scope_is_reset(client):
    m = to_trade(client)
    m = command(
        client,
        m,
        "objects/req-observe/edit",
        changes=dict(allocation_ids=["detect"]),
        reason="Assign detection responsibility",
    )
    m = approve(client, m)
    m = command(client, m, "review-impact", confirm=True, reason="Review responsibility")
    m = command(client, m, "advance")
    before = deepcopy(m["entities"]["req-observe"])
    m = approve(client, propose(client, m, ["imager"]).json())
    req = m["entities"]["req-observe"]
    assert req["state"] == "stale"
    assert req["title"] == before["title"]
    assert req["data"]["formalization"]["coverage"] == "partial"
    assert "Function allocation changed" in req["data"]["formalization"]["basis"]
    m = command(client, m, "review-impact", confirm=True, reason="Reassess new physical allocation")
    m = command(client, m, "advance")
    assert m["entities"]["check-req-observe-selective"]["data"]["status"] == "unverified"


def test_report_is_advisory_and_read_only(client):
    m = to_trade(client)
    path = f"/api/missions/{m['id']}"
    first = client.get(path + "/function-allocations").json()
    assert first == client.get(path + "/function-allocations").json()
    assert client.get(path).json() == m
    assert {f["code"] for f in first["findings"]} >= {
        "legacy_declaration",
        "unallocated_function",
        "no_function",
    }
    source = Model.model_validate(m)
    source.entities["detect"].data.pop("allocated_element")
    assert report(source)["revision"] == m["revision"]
    source.entities["detect"].relations.append(Relation(type="allocated_to", target="imager"))
    source.entities["imager"].state = "stale"
    assert any(f["code"] == "stale_target" for f in report(source)["findings"])
    source.entities["imager"].state = "rejected"
    assert any(f["code"] == "invalid_target" for f in report(source)["findings"])


def test_baseline_guards_and_export_preserved(client):
    m = command(
        client, to_ready(client), "baseline", name="Before physical allocation", confirm=True
    )
    root = f"/api/missions/{m['id']}"
    original = client.get(root + "/export/json").json()
    assert propose(client, m, ["imager"]).status_code == 409
    reopened = command(client, m, "reopen", reason="Assess physical allocation")
    approve(client, propose(client, reopened, ["imager"]).json())
    assert client.get(root + f"/export/json?baseline_id={m['baseline']}").json() == original
