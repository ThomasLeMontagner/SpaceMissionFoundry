"""Owner-managed findings pinned to a reviewed assessment snapshot."""

from typing import Literal
from uuid import uuid4

from pydantic import Field, StrictBool

from app.domain.models import Classification, Entity, EntityState, Model, Relation, Strict, now
from app.domain.verification_assessment import assessment_id, is_assessment
from app.domain.verification_planning import Description, Label


class RaiseFinding(Strict):
    revision: int = Field(ge=0)
    issue: Description
    severity: Literal["minor", "major", "critical"]
    responsible: Label
    review_point: Label
    proposed_resolution: Description


class FindingAction(Strict):
    revision: int = Field(ge=0)
    action: Literal["propose", "return", "resolve", "verify", "close", "reject", "waive", "reopen"]
    reason: Description
    confirm_waiver: StrictBool = False


TRANSITIONS: dict[str, dict[str, EntityState]] = {
    "open": {"propose": "proposed", "reject": "rejected", "waive": "waived"},
    "proposed": {"return": "open", "resolve": "resolved", "waive": "waived"},
    "resolved": {"verify": "verified", "reopen": "open"},
    "verified": {"close": "closed", "reopen": "open"},
    "closed": {"reopen": "open"},
    "rejected": {"reopen": "open"},
    "waived": {"reopen": "open"},
}


def is_assessment_finding(item: Entity) -> bool:
    return item.kind == "ReviewFinding" and item.data.get("record_type") == "assessment_finding"


def record(item: Entity, action: str, state: EntityState, reason: str, revision: int) -> None:
    item.state = state
    item.data["history"].append(
        dict(action=action, state=state, reason=reason, revision=revision, actor="human", at=now())
    )
    actions = list(TRANSITIONS[state])
    if item.data["severity"] == "critical" and "reject" in actions:
        actions.remove("reject")
    item.data["available_actions"] = actions


def raise_finding(model: Model, requirement_id: str, body: RaiseFinding) -> Entity:
    claim = model.entities.get(assessment_id(requirement_id))
    if not claim or not is_assessment(claim) or claim.state != "accepted":
        raise ValueError("Approve a current assessment before raising a finding")
    if any(
        is_assessment_finding(f)
        and f.data["assessment"] == claim.id
        and f.data["assessment_revision"] == claim.revision
        and f.data["issue"].casefold() == body.issue.casefold()
        for f in model.entities.values()
    ):
        raise ValueError("This finding already exists. Review or reopen the existing finding.")
    item = Entity(
        id=f"assessment-finding-{uuid4()}",
        kind="ReviewFinding",
        title=f"Assessment finding for {requirement_id}",
        owner="human",
        classification=Classification.HUMAN,
        relations=[Relation(type="depends_on", target=claim.id)],
        data=dict(
            record_type="assessment_finding",
            requirement=requirement_id,
            assessment=claim.id,
            assessment_revision=claim.revision,
            criterion=claim.data["success_criterion"],
            conclusion=claim.data["conclusion"],
            resolution="",
            history=[],
            **body.model_dump(exclude={"revision"}),
        ),
    )
    record(item, "raise", "open", body.issue, model.revision + 1)
    model.entities[item.id] = item
    return item


def apply_action(model: Model, finding_id: str, body: FindingAction) -> None:
    item = model.entities.get(finding_id)
    if not item or not is_assessment_finding(item):
        raise ValueError("Only owner-raised assessment findings can be managed here")
    state = TRANSITIONS.get(item.state, {}).get(body.action)
    if not state or (body.action == "reject" and item.data["severity"] == "critical"):
        raise ValueError(
            "This action is not available for the finding's current state and severity"
        )
    if body.confirm_waiver != (body.action == "waive"):
        raise ValueError("Explicit owner confirmation is required only for a waiver")
    if body.action == "propose":
        item.data["resolution"] = body.reason
    elif body.action in {"reopen", "return"}:
        item.data["resolution"] = ""
    record(item, body.action, state, body.reason, model.revision + 1)
