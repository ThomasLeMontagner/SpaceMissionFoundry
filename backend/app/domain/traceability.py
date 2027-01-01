"""Read-only structural traceability; links are never proof of verification."""

import csv
import io

from app.contracts import Payload
from app.domain.models import Model
from app.domain.requirement_coverage import add_coverage

ACTIVE = {"accepted", "stale"}
KINDS = {"Objective", "Requirement", "Function", "Component"}


def report(model: Model) -> Payload:
    nodes = {key: item for key, item in model.entities.items() if item.kind in KINDS}
    active = {key: item for key, item in nodes.items() if item.state in ACTIVE}
    edges = []
    links: dict[tuple[str, str], list[tuple[str, bool]]] = {}
    for key, item in sorted(active.items()):
        for rel in item.relations:
            allowed = None
            if item.kind == "Requirement" and rel.type == "derives_from":
                allowed = {"Objective", "Requirement"}
            elif item.kind == "Requirement" and rel.type == "allocated_to":
                allowed = {"Function", "Component"}
            elif item.kind == "Function" and rel.type == "allocated_to":
                allowed = {"Component"}
            if allowed is None:
                continue
            endpoint = model.entities.get(rel.target)
            valid = bool(endpoint and endpoint.kind in allowed and endpoint.state in ACTIVE)
            edges.append(dict(source=key, target=rel.target, relation=rel.type, valid=valid))
            links.setdefault((key, rel.type), []).append((rel.target, valid))
    rows = []
    for key, item in sorted(active.items()):
        if item.kind != "Requirement":
            continue
        warnings = set()
        objectives, ancestors = set(), set()
        # Iterative DFS distinguishes cycles from shared ancestors in a DAG.
        visiting: set[str] = set()
        done: set[str] = set()
        pending = [(key, False)]
        while pending:
            current, leaving = pending.pop()
            if leaving:
                visiting.remove(current)
                done.add(current)
                continue
            if current in visiting:
                warnings.add("Circular parent derivation")
                continue
            if current in done:
                continue
            visiting.add(current)
            pending.append((current, True))
            if active[current].state == "stale":
                warnings.add("Stale requirement or ancestor")
            for target, valid in links.get((current, "derives_from"), []):
                if not valid:
                    warnings.add("Invalid or inactive parent link")
                elif active[target].kind == "Objective":
                    objectives.add(target)
                    if active[target].state == "stale":
                        warnings.add("Stale requirement or ancestor")
                else:
                    ancestors.add(target)
                    pending.append((target, False))
        ancestors.discard(key)
        functions, direct, via = set(), set(), set()
        for target, valid in links.get((key, "allocated_to"), []):
            if not valid:
                warnings.add("Invalid or inactive responsibility target")
                continue
            if active[target].state == "stale":
                warnings.add("Stale responsibility target")
            if active[target].kind == "Component":
                direct.add(target)
                continue
            functions.add(target)
            count = 0
            for component, component_valid in links.get((target, "allocated_to"), []):
                if not component_valid:
                    warnings.add("Invalid or inactive function component")
                    continue
                count += 1
                via.add((target, component))
                if active[component].state == "stale":
                    warnings.add("Stale responsibility target")
            if not count:
                warnings.add("Allocated function has no explicit active component")
            if active[target].data.get("allocated_element"):
                warnings.add("Legacy function declaration is not an explicit link")
        if not objectives:
            warnings.add("No originating objective reachable")
        if not functions and not direct:
            warnings.add("No explicit responsibility allocation")
        if not direct and not via:
            warnings.add("No explicit component path")
        rows.append(
            dict(
                id=key,
                title=item.title,
                state=item.state,
                parents=sorted({target for target, _ in links.get((key, "derives_from"), [])}),
                ancestors=sorted(ancestors),
                objectives=sorted(objectives),
                functions=sorted(functions),
                direct_components=sorted(direct),
                component_paths=[
                    dict(function=fn, component=component) for fn, component in sorted(via)
                ],
                warnings=sorted(warnings),
            )
        )
    return dict(
        mission_id=model.id,
        mission_name=model.name,
        revision=model.revision,
        baseline=model.baseline,
        advisory=True,
        scope="Explicit active links only; parent allocations and legacy declarations are not inherited. Paths do not prove satisfaction, verification or candidate applicability.",
        objects={
            key: dict(id=key, title=item.title, kind=item.kind, state=item.state)
            for key, item in sorted(nodes.items())
        },
        edges=edges,
        coverage=add_coverage(model, rows),
        requirements=rows,
    )


def csv_report(data: Payload) -> str:
    stream = io.StringIO(newline="")
    writer = csv.writer(stream)
    writer.writerow(
        [
            "mission_id",
            "revision",
            "requirement_id",
            "statement",
            "state",
            "parents",
            "originating_objectives",
            "ancestor_requirements",
            "allocated_functions",
            "direct_components",
            "function_to_component_paths",
            "advisory_findings",
            "complete_trace",
            "current_plan",
            "current_sources",
            "current_assessment",
            "assessment_conclusion",
            "blocking_assessment_findings",
            "wide_check",
            "selective_check",
        ]
    )

    def safe(value: object) -> str:
        text = str(value)
        return (
            "'" + text
            if text.lstrip().startswith(("=", "+", "-", "@")) or text.startswith(("\t", "\r", "\n"))
            else text
        )

    for row in data["requirements"]:
        coverage = row["coverage"]
        values = [
            data["mission_id"],
            data["revision"],
            row["id"],
            row["title"],
            row["state"],
            " | ".join(row["parents"]),
            " | ".join(row["objectives"]),
            " | ".join(row["ancestors"]),
            " | ".join(row["functions"]),
            " | ".join(row["direct_components"]),
            " | ".join(f"{p['function']} -> {p['component']}" for p in row["component_paths"]),
            " | ".join(row["warnings"]),
            coverage["complete"],
            coverage["plan"] or "",
            " | ".join(coverage["sources"]),
            coverage["assessment"] or "",
            coverage["conclusion"] or "",
            " | ".join(coverage["critical_findings"]),
            coverage["checks"]["wide"],
            coverage["checks"]["selective"],
        ]
        writer.writerow([safe(value) for value in values])
    return stream.getvalue()
