"""Shared shapes for records passed between backend layers."""

from typing import Any, NotRequired, TypeAlias, TypedDict

# Open-ended JSON objects, such as user-defined entity data and tool-specific inputs.
Payload: TypeAlias = dict[str, Any]


class Usage(TypedDict):
    tokens: int | None
    cost: float | None
    basis: NotRequired[str]


class QuantityValue(TypedDict):
    value: float
    unit: str


class AnalysisRecord(TypedDict):
    tool: str
    version: str
    inputs: Payload
    source_revision: int
    assumptions: list[str]
    timestamp: str
    warnings: list[str]
    errors: list[str]
    outputs: Payload
    status: str
    elapsed_seconds: NotRequired[float]


class BaselineSummary(TypedDict):
    id: str
    name: str
    revision: int


class MissionSummary(TypedDict):
    id: str
    name: str
    revision: int
    archived: bool


class SavedStudy(TypedDict):
    id: str
    name: str
    created_at: str
    mission_id: str
    result: Payload


class StudySummary(TypedDict):
    id: str
    name: str
    created_at: str
    source_revision: int
    candidate: str
    parameter: str
