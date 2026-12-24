type Check = "pass" | "fail" | "unverified" | "stale";
type Candidate = "wide" | "selective";
export type RowCoverage = {
  complete: boolean;
  plan: string | null;
  sources: string[];
  assessment: string | null;
  conclusion: string | null;
  critical_findings: string[];
  checks: Record<Candidate, Check>;
};

const stages = {
  complete: "Complete traces",
  planned: "Current plans",
  evidenced: "Approved evidence",
  assessed: "Current assessments",
};
export type Coverage = Record<keyof typeof stages, number> & {
  total: number;
  blocked: number;
  checks: Record<Candidate, Record<Check, number>>;
};

export const filters = {
  all: "All requirements",
  complete: "Structural findings",
  planned: "No current plan",
  evidenced: "No current evidence",
  assessed: "No current assessment",
  disputed: "Disputed assessments",
  blocked: "Blocking assessment findings",
  wide: "Wide-area checks without a pass",
  selective: "Event-selective checks without a pass",
  failed: "Failed checks on either concept",
  stale: "Stale checks on either concept",
};
export type CoverageFilter = keyof typeof filters;
export function matchesFilter(c: RowCoverage, filter: CoverageFilter) {
  switch (filter) {
    case "all":
      return true;
    case "complete":
      return !c.complete;
    case "planned":
      return !c.plan;
    case "evidenced":
      return !c.sources.length;
    case "assessed":
      return !c.assessment;
    case "disputed":
      return c.conclusion === "disputed";
    case "blocked":
      return c.critical_findings.length > 0;
    case "wide":
    case "selective":
      return c.checks[filter] !== "pass";
    case "failed":
      return Object.values(c.checks).includes("fail");
    case "stale":
      return Object.values(c.checks).includes("stale");
  }
}

export default function RequirementCoverage({
  summary,
  filter,
  onFilter,
}: {
  summary: Coverage;
  filter: CoverageFilter;
  onFilter: (filter: CoverageFilter) => void;
}) {
  const { total, blocked } = summary;
  if (!total)
    return <p>Approve requirements to see coverage for this mission.</p>;
  const tile = (
    key: keyof typeof stages | Candidate,
    label: string,
    count: number,
    checks?: Record<Check, number>,
  ) => {
    const percent = (100 * count) / total;
    const displayed = Number(percent.toFixed(1));
    const breakdown = checks
      ? `${checks.fail} failed · ${checks.stale} stale · ${checks.unverified} unverified`
      : "";
    return (
      <button
        type="button"
        className="coverage-tile"
        key={key}
        aria-label={`${label}, ${count} of ${total} (${displayed}%). ${breakdown} Show gaps · ${filters[key]}`}
        aria-pressed={key === filter}
        onClick={() => onFilter(key === filter ? "all" : key)}
      >
        <span>{label}</span>
        <span className="row">
          <strong>
            {count} / {total}
          </strong>
          <span>{displayed}%</span>
        </span>
        <span className="coverage-track">
          <span style={{ width: percent + "%" }} />
        </span>
        {checks && <small>{breakdown}</small>}
      </button>
    );
  };
  return (
    <section className="requirement-coverage" aria-label="Requirement coverage">
      <h3>Requirement coverage</h3>
      <p>
        Select a metric to show gaps. Totals include every accepted or stale
        requirement.
      </p>
      <div className="coverage-grid">
        {(Object.keys(stages) as (keyof typeof stages)[]).map((key) =>
          tile(key, stages[key], summary[key]),
        )}
        {(["wide", "selective"] as const).map((c) =>
          tile(
            c,
            c === "wide"
              ? "Wide-area · checks passed"
              : "Event-selective · checks passed",
            summary.checks[c].pass,
            summary.checks[c],
          ),
        )}
      </div>
      <p>
        A complete trace reaches an objective and a component with no structural
        warnings. Assessment counts include disputes. Only recorded calculations
        count toward passes.
      </p>
      {blocked > 0 && (
        <div className="plan-warning">
          {blocked} {blocked === 1 ? "requirement has" : "requirements have"}{" "}
          critical assessment findings blocking baseline approval.{" "}
          <button className="text-button" onClick={() => onFilter("blocked")}>
            Show affected requirements
          </button>
        </div>
      )}
    </section>
  );
}
