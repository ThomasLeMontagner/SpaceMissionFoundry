import { useEffect, useRef, useState } from "react";
import { download, request } from "./api";
import type { Model } from "./types";
import RequirementCoverage, {
  type Coverage,
  type RowCoverage,
  type CoverageFilter,
  filters,
  matchesFilter,
} from "./RequirementCoverage";

type Row = {
  coverage: RowCoverage;
  id: string;
  title: string;
  state: string;
  parents: string[];
  ancestors: string[];
  objectives: string[];
  functions: string[];
  direct_components: string[];
  component_paths: { function: string; component: string }[];
  warnings: string[];
};
type Report = {
  coverage: Coverage;
  mission_id: string;
  revision: number;
  scope: string;
  objects: Record<string, { title: string }>;
  requirements: Row[];
};
export default function TraceabilityView({
  model,
  onInspect,
  onPlan,
}: {
  model: Model;
  onInspect: (id: string) => void;
  onPlan: (id: string) => void;
}) {
  const [data, setData] = useState<Report | null>(null),
    [error, setError] = useState("");
  const [query, setQuery] = useState(""),
    [filter, setFilter] = useState<CoverageFilter>("all"),
    [retry, setRetry] = useState(0);
  const detailHeading = useRef<HTMLHeadingElement>(null);
  const [selected, setSelected] = useState("");
  useEffect(() => {
    let active = true;
    setData(null);
    setError("");
    request(`/missions/${model.id}/traceability?revision=${model.revision}`)
      .then((value) => {
        if (active) setData(value);
      })
      .catch((e) => {
        if (active) setError(String(e));
      });
    return () => {
      active = false;
    };
  }, [model.id, model.revision, retry]);
  if (error && !data)
    return (
      <section className="panel">
        <p role="alert">{error}</p>
        <button onClick={() => setRetry((value) => value + 1)}>
          Retry traceability
        </button>
      </section>
    );
  if (!data || data.mission_id !== model.id || data.revision !== model.revision)
    return <p>Loading traceability…</p>;
  const objectName = (id: string) => data.objects[id]?.title || id;
  const rows = data.requirements.filter(
    (row) =>
      matchesFilter(row.coverage, filter) &&
      [
        row.id,
        row.title,
        row.state,
        ...row.warnings,
        ...row.parents,
        ...row.ancestors,
        ...row.objectives,
        ...row.functions,
        ...row.direct_components,
        ...row.component_paths.flatMap((p) => [p.function, p.component]),
        ...row.parents.map(objectName),
        ...row.ancestors.map(objectName),
        ...row.objectives.map(objectName),
        ...row.functions.map(objectName),
        ...row.direct_components.map(objectName),
        ...row.component_paths.flatMap((p) => [
          objectName(p.function),
          objectName(p.component),
        ]),
      ]
        .join(" ")
        .toLowerCase()
        .includes(query.toLowerCase()),
  );
  const selectedRow = rows.find((row) => row.id === selected) || rows[0];
  const detail = selectedRow?.coverage;
  const inspect = (id: string) =>
    model.entities[id] ? (
      <button key={id} onClick={() => onInspect(id)}>
        {objectName(id)}
      </button>
    ) : (
      <span key={id}>{id} (missing)</span>
    );
  const list = (ids: string[]) =>
    ids.length ? (
      <ul>
        {ids.map((id) => (
          <li key={id}>{inspect(id)}</li>
        ))}
      </ul>
    ) : (
      <span>None recorded</span>
    );
  async function exportReport(format: string) {
    setError("");
    try {
      await download(
        `/missions/${model.id}/traceability/export/${format}?revision=${model.revision}`,
        format,
        `traceability-r${model.revision}.${format}`,
      );
    } catch {
      setError("Traceability export failed. Reload the report and retry.");
    }
  }
  return (
    <section className="panel" aria-label="Traceability explorer">
      <h2>Requirement traceability</h2>
      <p role="status">
        Revision {data.revision} · {rows.length} of {data.requirements.length}{" "}
        requirements shown.
      </p>
      <RequirementCoverage
        summary={data.coverage}
        filter={filter}
        onFilter={setFilter}
      />
      <div className="plan-pair">
        <label>
          Search traceability
          <input
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Requirement, objective, function or component…"
          />
        </label>
        <label>
          Coverage filter
          <select
            value={filter}
            onChange={(e) => setFilter(e.target.value as CoverageFilter)}
          >
            {Object.entries(filters).map(([key, label]) => (
              <option key={key} value={key}>
                {label}
              </option>
            ))}
          </select>
        </label>
      </div>
      <div className="actions">
        <button onClick={() => void exportReport("json")}>
          Export traceability JSON
        </button>
        <button onClick={() => void exportReport("csv")}>
          Export traceability CSV
        </button>
      </div>
      <details className="traceability-notes">
        <summary>Exports include all rows for this revision</summary>
        <p>CSV escapes formula-like cells. JSON preserves exact text.</p>
        <p>{data.scope}</p>
      </details>
      {error && <p role="alert">{error}</p>}
      <div style={{ overflowX: "auto" }}>
        <table className="traceability-table">
          <caption>Explicit requirement responsibility paths</caption>
          <thead>
            <tr>
              <th>Requirement</th>
              <th>Originating objectives</th>
              <th>Functions</th>
              <th>Direct components</th>
              <th>Components via functions</th>
              <th>Findings</th>
            </tr>
          </thead>
          <tbody>
            {rows.map((row) => (
              <tr key={row.id} data-selected={row.id === selectedRow?.id}>
                <td>
                  <button
                    aria-pressed={row.id === selectedRow?.id}
                    onClick={() => {
                      setSelected(row.id);
                      detailHeading.current?.focus();
                    }}
                  >
                    {row.title}
                  </button>
                  <small>
                    {row.id} · {row.state}
                  </small>
                  <small>
                    {row.coverage.conclusion ||
                      (row.coverage.sources.length
                        ? "Awaiting assessment"
                        : row.coverage.plan
                          ? "Awaiting evidence"
                          : "No current plan")}
                  </small>
                  <small>
                    Wide-area · {row.coverage.checks.wide}
                    <br />
                    Event-selective · {row.coverage.checks.selective}
                  </small>
                  {row.coverage.critical_findings.length > 0 && (
                    <small className="fail">Blocks baseline</small>
                  )}
                </td>
                <td>{list(row.objectives)}</td>
                <td>{list(row.functions)}</td>
                <td>{list(row.direct_components)}</td>
                <td>
                  {row.component_paths.length ? (
                    <ul>
                      {row.component_paths.map((p) => (
                        <li key={p.function + ":" + p.component}>
                          {inspect(p.function)} → {inspect(p.component)}
                        </li>
                      ))}
                    </ul>
                  ) : (
                    "None recorded"
                  )}
                </td>
                <td>
                  {row.warnings.length
                    ? row.warnings.join("; ")
                    : "No structural findings"}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      {rows.length === 0 && (
        <p>
          No matching requirements. Approve requirements or change the filters.
        </p>
      )}
      {selectedRow && detail && (
        <article
          className="traceability-detail"
          aria-label="Selected traceability row"
        >
          <h3 tabIndex={-1} ref={detailHeading}>
            {selectedRow.title}
          </h3>
          <div className="actions">
            <button onClick={() => onInspect(selectedRow.id)}>
              Inspect requirement
            </button>
            <button
              className="secondary"
              onClick={() => onPlan(selectedRow.id)}
            >
              Open verification planning
            </button>
          </div>
          <dl className="plan-summary">
            <dt>Plan</dt>
            <dd>{detail.plan ? "Current" : "No current plan"}</dd>
            <dt>Approved sources</dt>
            <dd>{detail.sources.length}</dd>
            <dt>Assessment</dt>
            <dd>{detail.conclusion || "No current assessment"}</dd>
            {detail.critical_findings.length > 0 && (
              <>
                <dt>Blocking findings</dt>
                <dd>
                  {detail.critical_findings.map((id) => (
                    <button
                      key={id}
                      className="text-button"
                      onClick={() => onInspect(id)}
                    >
                      {model.entities[id]?.data.issue ?? id}
                    </button>
                  ))}
                </dd>
              </>
            )}
          </dl>
          <h4>Direct parents</h4>
          {list(selectedRow.parents)}
          <h4>Ancestor requirements</h4>
          {list(selectedRow.ancestors)}
          <h4>Advisory findings</h4>
          {selectedRow.warnings.length ? (
            <ul>
              {selectedRow.warnings.map((w) => (
                <li key={w}>{w}</li>
              ))}
            </ul>
          ) : (
            <p>
              No structural findings. This does not establish completeness or
              satisfaction.
            </p>
          )}
        </article>
      )}
    </section>
  );
}
