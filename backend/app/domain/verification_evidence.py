"""Owner-reviewed source records. Text is inert and carries no verification authority."""

from datetime import date
from typing import Literal

from pydantic import Field, field_validator

from app.domain.models import Classification, Entity, Model, Operation, Proposal, Relation, Strict
from app.domain.verification_planning import Description, Label


class EvidenceDraft(Strict):
    source: Label
    locator: Description
    excerpt: Description
    provenance: Description
    accessed_on: date
    trust_assessment: Description
    finding: Literal["supports", "contradicts", "inconclusive"]
    rationale: Description

    @field_validator("accessed_on", mode="before")
    @classmethod
    def calendar_date(cls, value: str) -> str:
        if not isinstance(value, str) or date.fromisoformat(value).isoformat() != value:
            raise ValueError("Use a calendar date in YYYY-MM-DD format")
        return value


class EvidenceData(EvidenceDraft):
    record_type: Literal["verification_evidence"]
    requirement: str
    requirement_revision: int = Field(strict=True, ge=0)
    plan: str
    plan_revision: int = Field(strict=True, ge=0)


def is_verification_evidence(item: Entity) -> bool:
    return item.kind == "Evidence" and item.data.get("record_type") == "verification_evidence"


def matches_plan(item: Entity, req: Entity, plan: Entity) -> bool:
    return (
        item.state == "accepted"
        and item.data.get("requirement") == req.id
        and item.data.get("requirement_revision") == req.revision
        and item.data.get("plan") == plan.id
        and item.data.get("plan_revision") == plan.revision
    )


def find_current_plan(model: Model, req: Entity | None) -> Entity | None:
    if not req:
        return None
    plan = model.entities.get(f"verification-plan-{req.id}")
    if (
        req.kind != "Requirement"
        or req.state != "accepted"
        or not plan
        or plan.kind != "VerificationPlan"
        or plan.state != "accepted"
        or plan.data.get("requirement") != req.id
        or plan.data.get("requirement_revision") != req.revision
    ):
        return None
    return plan


def current_plan(model: Model, requirement_id: str) -> tuple[Entity, Entity]:
    if not isinstance(requirement_id, str):
        raise ValueError("A requirement identifier is required")
    req = model.entities.get(requirement_id)
    plan = find_current_plan(model, req)
    if not req or not plan:
        raise ValueError("Approve a current verification plan for this requirement first")
    return req, plan


def evidence_operation(
    model: Model, requirement_id: str, draft: EvidenceDraft, proposal_id: str
) -> Operation:
    req, plan = current_plan(model, requirement_id)
    data = draft.model_dump(mode="json", include=set(EvidenceDraft.model_fields))
    data.update(
        record_type="verification_evidence",
        requirement=req.id,
        requirement_revision=req.revision,
        plan=plan.id,
        plan_revision=plan.revision,
    )
    if any(is_verification_evidence(e) and e.data == data for e in model.entities.values()):
        raise ValueError("This evidence record already exists for the current plan")
    return Operation(
        action="add",
        entity=Entity(
            id=f"verification-evidence-{proposal_id}",
            kind="Evidence",
            title=f"Verification evidence for {req.id} · {draft.finding}",
            owner="human",
            state="proposed",
            classification=Classification.UNKNOWN,
            relations=[
                Relation(type="depends_on", target=plan.id),
                Relation(type="depends_on", target=req.id),
            ],
            data=data,
        ),
    )


def validate_evidence(model: Model, proposal: Proposal) -> None:
    if proposal.agent != "human" or len(proposal.operations) != 1:
        raise ValueError("Verification evidence requires one owner-authored source record")
    op = proposal.operations[0]
    data = EvidenceData.model_validate(op.entity.data)
    expected = evidence_operation(model, data.requirement, data, proposal.id)
    exclude = {"entity": {"created_at", "modified_at"}}
    if proposal.rationale != data.rationale or op.model_dump(
        exclude=exclude
    ) != expected.model_dump(exclude=exclude):
        raise ValueError("Evidence must match the current requirement and plan revisions")


def review_restored_evidence(snapshot: Model, current: Model) -> None:
    # Store.save assigns a new revision to any restored plan differing from the head.
    changed = {
        key
        for key, item in snapshot.entities.items()
        if item.kind == "VerificationPlan" and item != current.entities.get(key)
    }
    for item in snapshot.entities.values():
        if is_verification_evidence(item) and item.data["plan"] in changed:
            item.state = "superseded"
    for proposal in snapshot.proposals.values():
        if (
            proposal.proposal_type == "verification evidence"
            and proposal.status in {"submitted", "challenged"}
            and proposal.operations[0].entity.data["plan"] in changed
        ):
            proposal.status = "superseded"
