"""Mission-wide verification intentions, separate from calculated results."""

from typing import Annotated, Literal

from pydantic import Field, StringConstraints

from app.domain.models import Entity, Model, Operation, Proposal, Relation, Strict

Description = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=3, max_length=2000)
]
Label = Annotated[str, StringConstraints(strip_whitespace=True, min_length=2, max_length=160)]


class PlanDraft(Strict):
    method: Literal["analysis", "test", "inspection", "demonstration", "review"]
    level: Literal["mission", "system", "subsystem", "component"]
    success_criterion: Description
    required_evidence: Description
    responsible: Label
    review_point: Label
    rationale: Description


class PlanData(PlanDraft):
    requirement: str
    requirement_revision: int = Field(strict=True, ge=0)


def plan_operation(model: Model, requirement_id: str, draft: PlanDraft) -> Operation:
    requirement = model.entities.get(requirement_id)
    if not requirement or requirement.kind != "Requirement" or requirement.state != "accepted":
        raise ValueError("Verification planning requires an accepted requirement")
    key = f"verification-plan-{requirement_id}"
    prior = model.entities.get(key)
    data = PlanData(
        requirement=requirement_id,
        requirement_revision=requirement.revision,
        **draft.model_dump(include=set(PlanDraft.model_fields)),
    ).model_dump()
    if prior:
        if prior.kind != "VerificationPlan":
            raise ValueError("Verification plan identifier already in use")
        if prior.state == "accepted" and prior.data == data:
            raise ValueError("The verification plan is unchanged")
    return Operation(
        action="replace" if prior else "add",
        entity=Entity(
            id=key,
            kind="VerificationPlan",
            title=f"Verification plan for {requirement_id} · {requirement.title}",
            owner="human",
            state="proposed",
            relations=[Relation(type="depends_on", target=requirement_id)],
            data=data,
        ),
    )


def validate_plan(model: Model, proposal: Proposal) -> None:
    if proposal.agent != "human" or len(proposal.operations) != 1:
        raise ValueError("Verification planning requires one owner-authored plan")
    op = proposal.operations[0]
    data = PlanData.model_validate(op.entity.data)
    expected = plan_operation(model, data.requirement, data)
    exclude = {"entity": {"created_at", "modified_at"}}
    if proposal.rationale != data.rationale or op.model_dump(
        exclude=exclude
    ) != expected.model_dump(exclude=exclude):
        raise ValueError("Plan must match the current requirement revision and owner proposal")


def review_restored_plans(snapshot: Model, current: Model) -> None:
    # Store.save assigns a new revision to every restored object that differs
    # from the current head. Never silently rebind an old approval to that revision.
    changed = {
        key
        for key, item in snapshot.entities.items()
        if item.kind == "Requirement" and item != current.entities.get(key)
    }
    for item in snapshot.entities.values():
        if item.kind == "VerificationPlan" and item.data["requirement"] in changed:
            item.state = "superseded"
    for proposal in snapshot.proposals.values():
        if (
            proposal.proposal_type == "verification plan"
            and proposal.status in {"submitted", "challenged"}
            and proposal.operations[0].entity.data["requirement"] in changed
        ):
            proposal.status = "superseded"
