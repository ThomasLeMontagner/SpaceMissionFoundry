import csv
import io
from types import SimpleNamespace

from test_workflow import approve, command, to_ready, to_trade

from app.domain.models import Relation
from app.domain.traceability import csv_report, report
from app.orchestration.scenario import entity


def node(key, kind="Requirement", parents=(), allocations=(), state="accepted", title=None):
    data = (
        dict(
            rationale="Test rationale",
            source="Owner",
            level="system",
            priority="must",
            verification_method="review",
        )
        if kind == "Requirement"
        else {}
    )
    item = entity(key, kind, title or key, **data)
    item.state = state
    item.relations = [Relation(type="derives_from", target=target) for target in parents] + [
        Relation(type="allocated_to", target=target) for target in allocations
    ]
    return item


def model(*items):
    return SimpleNamespace(
        id="mission",
        name="Test mission",
        revision=7,
        baseline=None,
        entities={item.id: item for item in items},
    )


def test_explicit_paths_shared_ancestors_and_no_inherited_allocations():
    m = model(
        node("obj", "Objective"),
        node("parent", parents=["obj"], allocations=["direct"]),
        node("a", parents=["parent"]),
        node("b", parents=["parent"]),
        node("req", parents=["a", "b"], allocations=["fn", "direct"]),
        node("fn", "Function", allocations=["via"]),
        node("via", "Component"),
        node("direct", "Component"),
        node("child", parents=["req"]),
    )
    data = report(m)
    row = next(r for r in data["requirements"] if r["id"] == "req")
    assert row["objectives"] == ["obj"]
    assert row["ancestors"] == ["a", "b", "parent"]
    assert row["direct_components"] == ["direct"]
    assert row["component_paths"] == [dict(function="fn", component="via")]
    assert not row["warnings"]
    child = next(r for r in data["requirements"] if r["id"] == "child")
    assert child["functions"] == [] and child["direct_components"] == []
    assert "No explicit responsibility allocation" in child["warnings"]


def test_cycles_invalid_stale_and_legacy_links_are_not_satisfaction():
    fn = node("fn", "Function", allocations=["inactive"])
    fn.data["allocated_element"] = "component"
    data = report(
        model(
            node("req", parents=["loop", "missing"], allocations=["fn", "wrong"]),
            node("loop", parents=["req"], state="stale"),
            fn,
            node("inactive", "Component", state="rejected"),
            node("wrong", "Objective"),
            node("component", "Component"),
            node("excluded", state="rejected"),
        )
    )
    row = next(r for r in data["requirements"] if r["id"] == "req")
    assert row["component_paths"] == []
    assert {
        "Circular parent derivation",
        "Invalid or inactive parent link",
        "Stale requirement or ancestor",
        "Invalid or inactive responsibility target",
        "Legacy function declaration is not an explicit link",
    } <= set(row["warnings"])
    assert not any(r["id"] == "excluded" for r in data["requirements"])
    assert any(not edge["valid"] for edge in data["edges"])


def test_long_parent_chain_is_iterative():
    items = [node("objective", "Objective")]
    for i in range(1050):
        items.append(node(str(i), parents=[str(i - 1) if i else "objective"]))
    data = report(model(*items))
    assert next(r for r in data["requirements"] if r["id"] == "1049")["objectives"] == ["objective"]


def test_csv_quotes_and_escapes_formula_cells_without_changing_json():
    title = '=1+1,"quoted"\nnext line'
    data = report(model(node("req", title=title)))
    parsed = list(csv.reader(io.StringIO(csv_report(data))))
    assert parsed[1][3] == "'" + title
    assert data["requirements"][0]["title"] == title
    assert "revision" in parsed[0]


def test_revision_bound_exports_are_read_only(client):
    m = to_trade(client)
    root = f"/api/missions/{m['id']}"
    path = root + f"/traceability?revision={m['revision']}"
    original = client.get(path).json()
    assert original["revision"] == m["revision"] and original["advisory"]
    assert client.get(root).json() == m
    json_export = client.get(root + f"/traceability/export/json?revision={m['revision']}")
    assert json_export.json() == original
    assert (
        client.get(root + "/traceability/export/csv").headers["content-type"].startswith("text/csv")
    )
    proposed = command(
        client,
        m,
        "objects/req-observe/edit",
        changes=dict(allocation_ids=["detect"]),
        reason="Review traceability",
    )
    accepted = approve(client, proposed)
    assert client.get(path).json() == original
    current = client.get(root + "/traceability").json()
    assert current["revision"] == accepted["revision"]
    assert next(r for r in current["requirements"] if r["id"] == "req-observe")["functions"] == [
        "detect"
    ]
    assert client.get(root + "/traceability?revision=-1").status_code == 422
    assert client.get(root + "/traceability?revision=999999").status_code == 404
    assert client.get(root + "/traceability/export/pdf").status_code == 404


def test_baseline_and_archived_traceability_remain_read_only(client):
    m = command(client, to_ready(client), "baseline", name="Traceability snapshot", confirm=True)
    root = f"/api/missions/{m['id']}"
    baseline = client.get(root + "/export/json").json()
    first = client.get(root + f"/traceability?revision={m['revision']}").json()
    archived = command(client, m, "archive", archived=True)
    assert client.get(root + "/traceability").json()["revision"] == archived["revision"]
    assert client.get(root + f"/traceability?revision={m['revision']}").json() == first
    assert client.get(root + "/export/json").json() == baseline
