"""Reviewed synthesis of all current owner findings for one plan criterion."""

from app.domain.models import Classification, Entity, Model, Operation, Proposal, Relation, Strict
from app.domain.verification_evidence import current_plan, is_verification_evidence, matches_plan
from app.domain.verification_planning import Description


class AssessmentDraft(Strict):
    rationale: Description
    limitations: Description
    follow_up: Description


def is_assessment(item: Entity) -> bool:
    return item.kind == "Claim" and item.data.get("record_type") == "verification_assessment"


def assessment_id(requirement_id: str) -> str:
    return f"verification-assessment-{requirement_id}"


def conclusion(findings: set[str]) -> str:
    if {"supports", "contradicts"} <= findings:
        return "disputed"
    if findings == {"supports"}:
        return "supported"
    if findings == {"contradicts"}:
        return "contradicted"
    return "inconclusive"


def assessment_operation(model: Model, requirement_id: str, draft: AssessmentDraft) -> Operation:
    req, plan = current_plan(model, requirement_id)
    sources = sorted(
        (
            e
            for e in model.entities.values()
            if is_verification_evidence(e) and matches_plan(e, req, plan)
        ),
        key=lambda e: e.id,
    )
    if not sources:
        raise ValueError("Approve evidence for the current plan before assessing it")
    key = assessment_id(req.id)
    prior = model.entities.get(key)
    outcome = conclusion({source.data["finding"] for source in sources})
    data = dict(
        record_type="verification_assessment",
        requirement=req.id,
        requirement_revision=req.revision,
        plan=plan.id,
        plan_revision=plan.revision,
        success_criterion=plan.data["success_criterion"],
        evidence_revisions={source.id: source.revision for source in sources},
        conclusion=outcome,
        **draft.model_dump(include=set(AssessmentDraft.model_fields)),
    )
    if prior:
        if not is_assessment(prior):
            raise ValueError("Verification assessment identifier already in use")
        if prior.state == "accepted" and prior.data == data:
            raise ValueError("The verification assessment is unchanged")
    return Operation(
        action="replace" if prior else "add",
        entity=Entity(
            id=key,
            kind="Claim",
            title=f"Evidence assessment for {req.id} · {outcome}",
            owner="human",
            state="proposed",
            classification=Classification.UNKNOWN,
            relations=[
                Relation(type="depends_on", target=req.id),
                Relation(type="depends_on", target=plan.id),
                *(Relation(type="evidenced_by", target=source.id) for source in sources),
            ],
            data=data,
        ),
    )


def validate_assessment(model: Model, proposal: Proposal) -> None:
    if proposal.agent != "human" or len(proposal.operations) != 1:
        raise ValueError("Verification assessments require one owner-authored claim")
    op = proposal.operations[0]
    draft = AssessmentDraft.model_validate(
        {key: op.entity.data.get(key) for key in AssessmentDraft.model_fields}
    )
    requirement_id = op.entity.data.get("requirement")
    if not isinstance(requirement_id, str):
        raise ValueError("A requirement identifier is required")
    expected = assessment_operation(model, requirement_id, draft)
    exclude = {"entity": {"created_at", "modified_at"}}
    if (
        proposal.rationale != draft.rationale
        or proposal.evidence_references != list(expected.entity.data["evidence_revisions"])
        or op.model_dump(exclude=exclude) != expected.model_dump(exclude=exclude)
    ):
        raise ValueError("Assessment must reflect all current evidence and their revisions")


def review_restored_assessments(snapshot: Model, current: Model) -> None:
    # Restoring a changed source assigns it a new revision, even if the plan is unchanged.
    changed = {
        key
        for key, item in snapshot.entities.items()
        if (is_verification_evidence(item) or item.kind in {"Requirement", "VerificationPlan"})
        and item != current.entities.get(key)
    }
    for item in snapshot.entities.values():
        if is_assessment(item) and any(r.target in changed for r in item.relations):
            item.state = "superseded"
    for proposal in snapshot.proposals.values():
        if (
            proposal.proposal_type == "verification assessment"
            and proposal.status in {"submitted", "challenged"}
            and any(r.target in changed for r in proposal.operations[0].entity.relations)
        ):
            proposal.status = "superseded"
