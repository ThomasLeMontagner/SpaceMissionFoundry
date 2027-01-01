from app.agents.definitions import AGENTS
from app.domain.assessment_findings import is_assessment_finding
from app.domain.engineering_inputs import validate_inputs
from app.domain.formalization import Formalization
from app.domain.function_allocation import reset_scope, validate_functions
from app.domain.interfaces import DataContract, validate_endpoints
from app.domain.models import Classification, Model, Proposal, now
from app.domain.requirement_allocation import validate_allocations
from app.domain.requirement_checks import Criterion
from app.domain.requirement_links import validate_links
from app.domain.verification_assessment import assessment_id, is_assessment, validate_assessment
from app.domain.verification_evidence import is_verification_evidence, validate_evidence
from app.domain.verification_planning import validate_plan
from app.engineering_tools.calculations import q


def validate(model: Model, proposal: Proposal) -> None:
    if proposal.target_revision != model.revision:
        raise ValueError("Stale target revision")
    human = proposal.agent == "human"
    if not human and (
        proposal.agent not in AGENTS
        or proposal.agent_version != AGENTS[proposal.agent].prompt_version
    ):
        raise ValueError("Unknown agent or version")
    if proposal.agent == "review":
        raise ValueError("Independent review submits findings, never model proposals")
    stages = {
        "assumptions": ("Brief", "science", {"Assumption"}),
        "requirements": ("Needs defined", "science", {"Objective", "Requirement"}),
        "architectures": (
            "Requirements approved",
            "systems",
            {"ArchitectureAlternative", "Function", "Component", "Interface", "Risk", "Parameter"},
        ),
    }
    if proposal.proposal_type in stages:
        phase, agent, kinds = stages[proposal.proposal_type]
        if (
            model.phase != phase
            or proposal.agent != agent
            or any(op.action != "add" or op.entity.kind not in kinds for op in proposal.operations)
        ):
            raise ValueError("Stage proposal does not match the current phase, agent or contents")
    if proposal.proposal_type == "calculation inputs" and any(
        op.action != "add" or op.entity.kind != "Parameter" or "inputs" not in op.entity.data
        for op in proposal.operations
    ):
        raise ValueError("Calculation input proposals may only add calculator input groups")
    if (
        any(
            op.action == "add" and op.entity.data.get("decomposition") for op in proposal.operations
        )
        and proposal.proposal_type != "requirement decomposition"
    ):
        raise ValueError("Derived children must use the reviewed decomposition workflow")
    if proposal.proposal_type == "requirement decomposition":
        from app.domain.decomposition import validate_submission

        validate_submission(model, proposal)
    if proposal.proposal_type == "manual requirement":
        from app.domain.requirement_creation import validate_creation

        validate_creation(model, proposal)
    if proposal.proposal_type == "verification plan":
        validate_plan(model, proposal)
    if proposal.proposal_type == "verification evidence":
        validate_evidence(model, proposal)
    if proposal.proposal_type == "verification assessment":
        validate_assessment(model, proposal)
    elif any(
        is_assessment(op.entity) or op.entity.id.startswith("verification-assessment-")
        for op in proposal.operations
    ):
        raise ValueError("Use the owner verification assessment workflow")
    validate_links(model, proposal)
    validate_allocations(model, proposal)
    validate_functions(model, proposal)
    ids = [op.entity.id for op in proposal.operations]
    if len(set(ids)) != len(ids):
        raise ValueError("Duplicate or conflicting operations")
    targets = set(model.entities) | set(ids)
    for ref in proposal.evidence_references + proposal.assumptions:
        if ref not in model.entities:
            raise ValueError("Missing evidence or assumption reference")
    for op in proposal.operations:
        e = op.entity
        allowed = (
            [
                "Assumption",
                "Requirement",
                "Parameter",
                "Interface",
                "Function",
                "VerificationPlan",
                "Evidence",
            ]
            if human
            else AGENTS[proposal.agent].authority
        )
        if (e.kind not in allowed and not is_assessment(e)) or e.owner != proposal.agent:
            raise ValueError("Agent lacks authority for object or owner")
        if human and not (
            (
                op.action == "replace"
                and proposal.proposal_type == "design change"
                and e.kind not in {"VerificationPlan", "Evidence"}
            )
            or (op.action == "add" and proposal.proposal_type == "manual requirement")
            or proposal.proposal_type
            in {"verification plan", "verification evidence", "verification assessment"}
        ):
            raise ValueError("Human proposals require an owner edit or manual requirement workflow")
        if op.action == "add" and e.id in model.entities:
            raise ValueError("Object already exists")
        if op.action == "replace" and e.id not in model.entities:
            raise ValueError("Cannot replace nonexistent object")
        if e.id in model.entities and model.entities[e.id].kind != e.kind:
            raise ValueError("Entity type is immutable")
        if any(r.target not in targets for r in e.relations):
            raise ValueError("Dangling traceability relationship")
        if len({(r.type, r.target) for r in e.relations}) != len(e.relations):
            raise ValueError("Duplicate relationship")
        if e.kind == "Requirement" and not any(r.type == "derives_from" for r in e.relations):
            raise ValueError("Requirement must trace to an objective or parent requirement")
        if e.kind == "Requirement" and e.data.get("criterion") is not None:
            Criterion.model_validate(e.data["criterion"])
        if e.kind == "Requirement" and e.data.get("formalization") is not None:
            Formalization.model_validate(e.data["formalization"])
        if e.kind == "Interface":
            validate_endpoints(e.data.get("endpoints"))
            if e.data.get("data_contract") is not None:
                DataContract.model_validate(e.data["data_contract"])
        if e.classification == Classification.CALCULATION:
            raise ValueError("Calculated conclusions must be generated by the tool service")
        if e.classification == Classification.HUMAN:
            raise ValueError("Agents cannot impersonate human decisions")
        if e.classification == Classification.FACT and not any(
            r.type == "evidenced_by"
            and r.target in model.entities
            and model.entities[r.target].kind == "Evidence"
            and not is_verification_evidence(model.entities[r.target])
            for r in e.relations
        ):
            raise ValueError("Sourced facts require existing evidence")
        if e.kind == "Parameter":
            if "inputs" in e.data:
                validate_inputs(e.data["tool"], e.data["inputs"])
                if op.action == "replace":
                    prior = model.entities[e.id]
                    if any(e.data.get(k) != prior.data.get(k) for k in ["tool", "candidate"]):
                        raise ValueError("Parameter tool and candidate are immutable")
            else:
                q(e.data["quantity"], e.data["dimension"])


def accept(model: Model, proposal: Proposal) -> None:
    validate(model, proposal)
    changed = {op.entity.id for op in proposal.operations if op.action == "replace"}
    for op in proposal.operations:
        e = op.entity.model_copy(deep=True)
        e.state = "accepted"
        e.revision = model.revision + 1
        e.modified_at = now()
        if e.id in model.entities:
            e.created_at = model.entities[e.id].created_at
        model.entities[e.id] = e
        # A newly added source was not linked by the earlier claim. Reassess
        # the complete set even when the new finding agrees with the old ones.
        if is_verification_evidence(e):
            prior = model.entities.get(assessment_id(e.data["requirement"]))
            if prior and is_assessment(prior) and prior.state == "accepted":
                prior.state = "superseded"
                changed.add(prior.id)
    affected = invalidate_dependents(model, changed)
    if any(op.action == "replace" and op.entity.kind == "Function" for op in proposal.operations):
        reset_scope(model, affected - changed)
    proposal.status = "accepted"


def invalidate_dependents(model: Model, changed: set[str]) -> set[str]:
    # Transitive dependency invalidation; historical snapshots retain the previous states.
    visited = set(changed)
    while changed:
        downstream = {
            e.id
            for e in model.entities.values()
            if e.id not in visited
            and e.kind not in ["Baseline", "AgentRun", "AgentDefinition"]
            # Findings address a pinned assessment revision. Recalculation must
            # never retire an unresolved critical issue when its source changes.
            and not is_assessment_finding(e)
            and e.state != "superseded"
            and any(r.target in changed for r in e.relations)
        }
        for key in downstream:
            # Retain earlier intentions for replanning without creating a new baseline gate.
            model.entities[key].state = (
                "superseded"
                if model.entities[key].kind == "VerificationPlan"
                or is_verification_evidence(model.entities[key])
                or is_assessment(model.entities[key])
                else "stale"
            )
            if (
                model.entities[key].data.get("requirement")
                or model.entities[key].data.get("check_type") == "interface_consistency"
            ) and model.entities[key].kind == "VerificationItem":
                model.entities[key].data["status"] = "stale"
            model.entities[key].revision = model.revision + 1
            model.entities[key].modified_at = now()
        visited |= downstream
        changed = downstream
    return visited
