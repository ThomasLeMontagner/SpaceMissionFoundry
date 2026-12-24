"""Reviewed functional-to-physical responsibility links and structural diagnostics."""

from collections.abc import Iterable

from app.contracts import Payload
from app.domain.models import Entity, Model, Proposal, Relation
from app.domain.requirement_allocation import allocation_ids

ACTIVE = {"accepted", "stale"}


def allocated_function(prior: Entity, targets: Iterable[str]) -> Entity:
    item = prior.model_copy(deep=True)
    item.data.pop("allocated_element", None)
    item.relations = [r for r in item.relations if r.type != "allocated_to"] + [
        Relation(type="allocated_to", target=key) for key in sorted(targets)
    ]
    return item


def validate_functions(model: Model, proposal: Proposal) -> None:
    replacements = {op.entity.id: op.entity for op in proposal.operations}
    graph = {**model.entities, **replacements}
    for op in proposal.operations:
        item = op.entity
        if item.kind != "Function":
            continue
        prior = model.entities.get(item.id)
        targets = allocation_ids(item)
        if proposal.agent == "human":
            if op.action != "replace" or not prior or prior.state not in ACTIVE:
                raise ValueError("Owners may only allocate existing active functions")
            expected = allocated_function(prior, targets)
            if (
                item.title != expected.title
                or item.data != expected.data
                or item.relations != expected.relations
                or item.classification != prior.classification
            ):
                raise ValueError(
                    "Function edits may only change allocation links and remove the legacy allocation field"
                )
        if prior and targets == allocation_ids(prior) and proposal.agent != "human":
            continue
        if len(targets) > 20:
            raise ValueError("A function may have at most twenty component allocations")
        for key in targets:
            target = graph.get(key)
            if not target or target.kind != "Component":
                raise ValueError("Functions may only be allocated to components in this mission")
            states = ACTIVE | {"proposed"} if key in replacements else ACTIVE
            if target.state not in states:
                raise ValueError("Component allocation targets must be accepted or stale")


def reset_scope(model: Model, affected: set[str]) -> None:
    for key in affected:
        item = model.entities[key]
        if item.kind == "Requirement":
            item.data["formalization"] = dict(
                statement=item.title,
                criterion=item.data.get("criterion"),
                coverage="partial",
                basis="Function allocation changed; reassess implementation applicability and previously unresolved obligations.",
                open_questions=[
                    "Does the criterion cover the revised function/component allocation and all previous scope obligations?"
                ],
                clarification_ids=[],
            )


def report(model: Model) -> Payload:
    functions = [e for e in model.entities.values() if e.kind == "Function" and e.state in ACTIVE]
    components = [e for e in model.entities.values() if e.kind == "Component" and e.state in ACTIVE]
    component_ids = {e.id for e in components}
    findings = []
    rows = []
    for item in functions:
        targets = sorted(allocation_ids(item))
        invalid = [key for key in targets if key not in component_ids]
        stale = [
            key for key in targets if key in component_ids and model.entities[key].state == "stale"
        ]
        for code, message, refs in [
            ("unallocated_function", "No explicit component allocation is recorded.", []),
            ("invalid_target", "An allocated component is missing or inactive.", invalid),
            ("stale_target", "An allocated component needs impact review.", stale),
        ]:
            if (code == "unallocated_function" and not targets) or refs:
                findings.append(
                    dict(
                        id=f"{item.id}:{code}",
                        object_id=item.id,
                        code=code,
                        message=message,
                        related_ids=refs,
                    )
                )
        if item.data.get("allocated_element"):
            findings.append(
                dict(
                    id=f"{item.id}:legacy",
                    object_id=item.id,
                    code="legacy_declaration",
                    message="A legacy allocation declaration needs explicit review; it is not an accepted allocation link.",
                    related_ids=[],
                )
            )
        rows.append(
            dict(
                id=item.id,
                title=item.title,
                state=item.state,
                targets=targets,
                legacy_target=item.data.get("allocated_element"),
            )
        )
    component_rows = []
    for item in components:
        incoming = sorted(e.id for e in functions if item.id in allocation_ids(e))
        if not incoming:
            findings.append(
                dict(
                    id=f"{item.id}:no_function",
                    object_id=item.id,
                    code="no_function",
                    message="No active function is explicitly allocated to this component; assess its justification.",
                    related_ids=[],
                )
            )
        component_rows.append(
            dict(id=item.id, title=item.title, state=item.state, functions=incoming)
        )
    return dict(
        revision=model.revision,
        functions=rows,
        components=component_rows,
        findings=findings,
        advisory=True,
    )
