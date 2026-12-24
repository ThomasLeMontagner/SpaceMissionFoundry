from copy import deepcopy
from typing import Literal

from pydantic import Field, field_validator

from app.contracts import Payload
from app.domain.engineering_inputs import validate_inputs
from app.domain.function_allocation import allocated_function
from app.domain.interfaces import DataContract
from app.domain.models import Entity, Model, Relation, Strict
from app.domain.requirement_allocation import allocation_ids
from app.domain.requirement_checks import Criterion
from app.domain.requirement_links import parent_ids
from app.orchestration.scenario import Q, entity, inputs

CANDIDATES = ("wide", "selective")
BUDGET_TOOLS = ("mass", "power", "data", "link")
IMPACT_KINDS = {
    "Objective",
    "Requirement",
    "Assumption",
    "Parameter",
    "ArchitectureAlternative",
    "Function",
    "Component",
    "Interface",
    "Risk",
}


class EditChanges(Strict):
    allocation_ids: list[str] | None = Field(default=None, max_length=20)
    parent_ids: list[str] | None = Field(default=None, min_length=1, max_length=20)

    @field_validator("parent_ids", "allocation_ids")
    @classmethod
    def distinct_parents(cls, values: list[str] | None) -> list[str] | None:
        if values is not None and (
            any(not v.strip() or len(v) > 200 for v in values) or len(set(values)) != len(values)
        ):
            raise ValueError("Relationship IDs must be nonblank, bounded and distinct")
        return values

    data_contract: DataContract | None = None
    criterion: Criterion | None = None
    title: str | None = Field(default=None, min_length=1, max_length=2000)
    inputs: Payload | None = None
    rationale: str | None = Field(default=None, min_length=1, max_length=2000)
    impact: str | None = Field(default=None, min_length=1, max_length=2000)
    confidence: float | None = Field(default=None, ge=0, le=1)
    validation_plan: str | None = Field(default=None, min_length=1, max_length=2000)
    priority: Literal["must", "should", "could"] | None = None
    level: Literal["stakeholder", "system", "subsystem"] | None = None
    verification_method: (
        Literal["analysis", "test", "inspection", "demonstration", "review"] | None
    ) = None

    @field_validator("title", "rationale", "impact", "validation_plan")
    @classmethod
    def nonempty_text(cls, value: str | None) -> str | None:
        if value is not None:
            value = value.strip()
            if not value:
                raise ValueError("Engineering text cannot be blank")
        return value


def parameter_id(candidate: str, tool: str) -> str:
    return f"{candidate}-{tool}-inputs"


def access_values() -> Payload:
    def site(name: str, latitude: float, longitude: float) -> Payload:
        return dict(name=name, latitude=Q(latitude, "deg"), longitude=Q(longitude, "deg"))

    return dict(
        inclination=Q(97.6, "deg"),
        raan=Q(0, "deg"),
        argument_of_latitude=Q(0, "deg"),
        earth_rotation_angle=Q(0, "deg"),
        duration=Q(24, "hour"),
        step=Q(10, "s"),
        footprint_width=Q(200, "km"),
        minimum_elevation=Q(10, "deg"),
        targets=[
            site("Portugal sample", 38.7, -9.1),
            site("Italy sample", 41.9, 12.5),
            site("Greece sample", 38, 23.7),
        ],
        stations=[site("Illustrative Madrid station", 40.4, -3.7)],
    )


def access_parameter() -> Entity:
    return entity(
        parameter_id("mission", "access"),
        "Parameter",
        "mission · access inputs",
        refs=["orbit-assumption", "operations", "observation"],
        tool="access",
        candidate="mission",
        inputs=validate_inputs("access", access_values()),
        input_schema="1.0",
        rationale="Illustrative point targets and hypothetical station; shared circular geometry and relative epoch require owner approval. Not operational station availability.",
    )


def input_entities(model: Model | None = None) -> list[Entity]:
    """Seed only at proposal time, or explicitly lift a legacy run's recorded inputs."""
    records = []
    historical = model is not None and any(e.kind == "AnalysisRun" for e in model.entities.values())
    groups = [("mission", "orbit", {"altitude": Q(550, "km")}, ["orbit-assumption"])]
    if model is None or "mission-access-analysis" in model.entities:
        groups.append(
            (
                "mission",
                "access",
                access_values(),
                ["orbit-assumption", "operations", "observation"],
            )
        )
    for candidate in CANDIDATES:
        for tool, values in inputs(candidate).items():
            groups.append((candidate, tool, values, ["resources", "operations", "observation"]))
    for candidate, tool, values, refs in groups:
        if model is not None and historical:
            analysis = model.entities.get(f"{candidate}-{tool}-analysis")
            if not analysis or analysis.data.get("status") != "valid":
                raise ValueError(
                    "Legacy inputs are missing; no scenario defaults will be substituted"
                )
            values = deepcopy(analysis.data["inputs"])
            for derived in ("period", "eclipse", "demand"):
                values.pop(derived, None)
            if tool == "access":
                values.pop("altitude", None)
        records.append(
            entity(
                parameter_id(candidate, tool),
                "Parameter",
                f"{candidate} · {tool} inputs",
                refs=refs,
                tool=tool,
                candidate=candidate,
                inputs=validate_inputs(tool, values),
                input_schema="1.0",
                rationale="Illustrative point targets and hypothetical station, circular geometry and relative epoch; review before use"
                if tool == "access"
                else "Explicit sizing assumptions; reviewed before deterministic calculation",
            )
        )
    if model is None:
        records.extend(delivery_parameters())
    return records


def delivery_parameters() -> list[Entity]:
    return [
        entity(
            parameter_id(candidate, "delivery"),
            "Parameter",
            f"{candidate} · delivery inputs",
            refs=["operations", "observation"],
            tool="delivery",
            candidate=candidate,
            input_schema="1.0",
            inputs=validate_inputs(
                "delivery",
                dict(
                    onboard_delay=Q(60, "s"),
                    ground_delay=Q(120, "s"),
                    dissemination_delay=Q(30, "s"),
                ),
            ),
            rationale="Illustrative fixed delays; one FIFO radio and independent target-window products. Review before use.",
        )
        for candidate in CANDIDATES
    ]


def read_inputs(model: Model, candidate: str, tool: str) -> Payload:
    parameter = model.entities.get(parameter_id(candidate, tool))
    if not parameter or parameter.kind != "Parameter" or parameter.state != "accepted":
        raise ValueError(f"Missing or unreviewed input group: {candidate} / {tool}")
    if parameter.data.get("tool") != tool or parameter.data.get("candidate") != candidate:
        raise ValueError("Input group identity mismatch")
    return validate_inputs(tool, parameter.data["inputs"])


def edited_entity(prior: Entity, changes: EditChanges) -> Entity:
    allowed = {
        "Function": {"allocation_ids"},
        "Interface": {"data_contract"},
        "Parameter": {"inputs"},
        "Assumption": {"title", "rationale", "impact", "confidence", "validation_plan"},
        "Requirement": {
            "title",
            "rationale",
            "priority",
            "level",
            "verification_method",
            "criterion",
            "parent_ids",
            "allocation_ids",
        },
    }
    values = changes.model_dump(exclude_unset=True)
    if not values or any(
        v is None and k not in ["criterion", "data_contract"] for k, v in values.items()
    ):
        raise ValueError("Provide at least one nonempty edit")
    if prior.kind not in allowed or set(values) - allowed[prior.kind]:
        raise ValueError("This field is not editable for this object type")
    e = prior.model_copy(deep=True)
    for key, value in values.items():
        if key == "allocation_ids":
            e.relations = [r for r in e.relations if r.type != "allocated_to"] + [
                Relation(type="allocated_to", target=target) for target in sorted(value)
            ]
        elif key == "parent_ids":
            e.relations = [r for r in e.relations if r.type != "derives_from"] + [
                Relation(type="derives_from", target=target) for target in sorted(value)
            ]
        elif key == "title":
            e.title = value.strip()
        else:
            e.data[key] = value
    if e.kind == "Function":
        e = allocated_function(e, allocation_ids(e))
    if e.kind == "Requirement" and parent_ids(e) != parent_ids(prior):
        e.data["formalization"] = dict(
            statement=e.title,
            criterion=e.data.get("criterion"),
            coverage="partial",
            basis="Parent links changed; applicability must be reassessed against the new originating needs.",
            open_questions=[
                "Does the criterion cover the revised parent context and all inherited obligations?"
            ],
            clarification_ids=[],
        )
    if e.kind == "Requirement" and allocation_ids(e) != allocation_ids(prior):
        e.data["formalization"] = dict(
            statement=e.title,
            criterion=e.data.get("criterion"),
            coverage="partial",
            basis="Responsibility allocations changed; reassess the criterion and all earlier scope obligations against the current parent and target context.",
            open_questions=[
                "Do the criterion and evidence cover the allocated responsibilities, current parents and previously unresolved obligations?"
            ],
            clarification_ids=[],
        )
    if (
        e.data == prior.data
        and e.title == prior.title
        and parent_ids(e) == parent_ids(prior)
        and allocation_ids(e) == allocation_ids(prior)
    ):
        raise ValueError("No design changes were supplied")
    if e.kind == "Parameter":
        e.data["inputs"] = validate_inputs(e.data["tool"], e.data["inputs"])
    e.owner = "human"
    e.state = "proposed"
    return e
