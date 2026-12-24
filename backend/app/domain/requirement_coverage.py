"""Read-only coverage of the traceability report's active requirements."""

from collections import defaultdict

from app.contracts import Payload
from app.domain.assessment_findings import is_assessment_finding
from app.domain.models import Entity, Model
from app.domain.verification_assessment import assessment_id, is_assessment
from app.domain.verification_evidence import (
    find_current_plan,
    is_verification_evidence,
    matches_plan,
)

CANDIDATES = ("wide", "selective")


def recorded_check(model: Model, req: Entity, candidate: str) -> str:
    """Report the recorded outcome without running a new engineering analysis."""
    check = model.entities.get(f"check-{req.id}-{candidate}")
    if req.state == "stale" or (check and check.state == "stale"):
        return "stale"
    if (
        not check
        or check.kind != "VerificationItem"
        or check.state != "accepted"
        or check.data.get("requirement") != req.id
        or check.data.get("candidate") != candidate
    ):
        return "unverified"
    status = check.data.get("status")
    if status == "stale":
        return "stale"
    if not isinstance(status, str) or status not in ("pass", "fail"):
        return "unverified"
    if not req.data.get("criterion"):
        return "unverified"
    if check.data.get("criterion") != req.data.get("criterion") or req.revision > check.revision:
        return "stale"
    sources = [model.entities.get(r.target) for r in check.relations if r.type == "evidenced_by"]
    if len(sources) != 1 or not sources[0] or sources[0].kind != "AnalysisRun":
        return "unverified"
    source = sources[0]
    if source.state == "stale" or source.revision != check.data.get("evidence_revision"):
        return "stale"
    if source.state != "accepted" or source.data.get("status") != "valid":
        return "unverified"
    return status


def add_coverage(model: Model, rows: list[Payload]) -> Payload:
    sources = defaultdict(list)
    blockers = defaultdict(list)
    for item in model.entities.values():
        if is_verification_evidence(item):
            sources[item.data.get("requirement")].append(item)
        if (
            is_assessment_finding(item)
            and item.data.get("severity") == "critical"
            and item.state in {"open", "proposed"}
        ):
            blockers[item.data["requirement"]].append(item.id)

    counts = dict(complete=0, planned=0, evidenced=0, assessed=0, blocked=0)
    checks = {c: dict.fromkeys(("pass", "fail", "stale", "unverified"), 0) for c in CANDIDATES}
    for row in rows:
        req = model.entities[row["id"]]
        plan = find_current_plan(model, req)
        revisions = {
            e.id: e.revision for e in sources[req.id] if plan and matches_plan(e, req, plan)
        }
        claim = model.entities.get(assessment_id(req.id))
        assessed = bool(
            plan
            and revisions
            and claim
            and is_assessment(claim)
            and matches_plan(claim, req, plan)
            and claim.data.get("evidence_revisions") == revisions
        )
        coverage = row["coverage"] = dict(
            complete=not row["warnings"],
            plan=plan.id if plan else None,
            sources=sorted(revisions),
            assessment=claim.id if assessed and claim else None,
            conclusion=claim.data["conclusion"] if assessed and claim else None,
            critical_findings=sorted(blockers[req.id]),
            checks={c: recorded_check(model, req, c) for c in CANDIDATES},
        )
        counts["complete"] += coverage["complete"]
        counts["planned"] += bool(plan)
        counts["evidenced"] += bool(revisions)
        counts["assessed"] += assessed
        counts["blocked"] += bool(coverage["critical_findings"])
        for candidate, status in coverage["checks"].items():
            checks[candidate][status] += 1
    return dict(total=len(rows), **counts, checks=checks)
