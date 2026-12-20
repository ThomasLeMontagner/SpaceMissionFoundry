import { useState } from "react";
import type { Entity, Model } from "./types";

export function evidenceByPlan(model: Model) {
  const groups = new Map<string, Entity[]>();
  for (const entity of Object.values(model.entities)) {
    if (
      entity.kind !== "Evidence" ||
      entity.data.record_type !== "verification_evidence"
    )
      continue;
    const id = entity.data.plan;
    const records = groups.get(id) ?? [];
    records.push(entity);
    groups.set(id, records);
  }
  return groups;
}

export function evidenceForPlan(
  records: Entity[],
  req: Entity,
  plan: Entity,
  currentPlan: boolean,
) {
  const current: Entity[] = [],
    previous: Entity[] = [];
  for (const record of records) {
    const matches =
      currentPlan &&
      record.state === "accepted" &&
      record.data.requirement === req.id &&
      record.data.requirement_revision === req.revision &&
      record.data.plan === plan.id &&
      record.data.plan_revision === plan.revision;
    (matches ? current : previous).push(record);
  }
  const findings = new Set(current.map((record) => record.data.finding));
  return {
    current,
    previous,
    conflict: findings.has("supports") && findings.has("contradicts"),
  };
}

type Register = ReturnType<typeof evidenceForPlan>;
const textFields = {
  source: ["Source and version", "Document title, ID or URL and revision"],
  locator: ["Source location", "Page, section, table, row or data item"],
  excerpt: [
    "Excerpt or data reference",
    "Quote the observation or identify the exact data",
  ],
  provenance: ["Provenance", "Who produced it and how it was obtained"],
  trust_assessment: [
    "Trust assessment",
    "Reliability, limitations and applicable conditions",
  ],
  rationale: [
    "Finding rationale",
    "Explain how the source relates to the success criterion",
  ],
} as const;
const fieldKeys = Object.keys(textFields) as (keyof typeof textFields)[];
const findings = {
  supports: "Supports",
  contradicts: "Contradicts",
  inconclusive: "Inconclusive",
};
type Finding = keyof typeof findings;

export function EvidenceSummary({ record }: { record: Entity }) {
  const data = record.data;
  return (
    <dl className="plan-summary">
      <dt>Applies to</dt>
      <dd>
        {data.requirement} r{data.requirement_revision} · plan r
        {data.plan_revision}
      </dd>
      <dt>Owner finding</dt>
      <dd>{findings[data.finding as Finding]}</dd>
      <dt>Access date</dt>
      <dd>{data.accessed_on}</dd>
      {fieldKeys.map((key) => (
        <div key={key}>
          <dt>{textFields[key][0]}</dt>
          <dd>{data[key]}</dd>
        </div>
      ))}
    </dl>
  );
}

type EvidenceProps = {
  requirementId: string;
  evidence: Register;
  editable: boolean;
  busy: boolean;
  act: (path: string, body: object) => Promise<void>;
};

function EvidenceForm({ requirementId, busy, act }: EvidenceProps) {
  const [adding, setAdding] = useState(false);
  if (!adding)
    return (
      <button
        className="secondary"
        disabled={busy}
        onClick={() => setAdding(true)}
      >
        Add evidence
      </button>
    );
  return (
    <form
      aria-label="New evidence record"
      onSubmit={(event) => {
        event.preventDefault();
        if (busy) return;
        const body = Object.fromEntries(
          new FormData(event.currentTarget).entries(),
        );
        void act(
          `/requirements/${encodeURIComponent(requirementId)}/verification-evidence`,
          body,
        );
      }}
    >
      <p>
        Record a reference to the source. Files and links stay external. Leave
        out credentials and confidential material.
      </p>
      {fieldKeys.slice(0, 2).map((key) => (
        <label key={key}>
          {textFields[key][0]}
          <input
            name={key}
            required
            minLength={key === "source" ? 2 : 3}
            maxLength={key === "source" ? 160 : 2000}
            placeholder={textFields[key][1]}
            disabled={busy}
          />
        </label>
      ))}
      <div className="plan-pair">
        <label>
          Access date
          <input type="date" name="accessed_on" required disabled={busy} />
        </label>
        <label>
          Finding against criterion
          <select name="finding" defaultValue="inconclusive" disabled={busy}>
            {Object.entries(findings).map(([key, text]) => (
              <option key={key} value={key}>
                {text}
              </option>
            ))}
          </select>
        </label>
      </div>
      {fieldKeys.slice(2).map((key) => (
        <label key={key}>
          {textFields[key][0]}
          <textarea
            name={key}
            rows={2}
            required
            minLength={3}
            maxLength={2000}
            placeholder={textFields[key][1]}
            disabled={busy}
          />
        </label>
      ))}
      <div className="actions">
        <button disabled={busy}>Propose evidence</button>
        <button
          type="button"
          className="secondary"
          disabled={busy}
          onClick={() => setAdding(false)}
        >
          Cancel
        </button>
      </div>
    </form>
  );
}

export default function VerificationEvidence(props: EvidenceProps) {
  const { current, previous, conflict } = props.evidence;
  const entry = (record: Entity) => (
    <details key={record.id} className="source-entry">
      <summary>
        <span
          className={
            "badge " +
            (record.data.finding === "contradicts" ? "stale" : "unknown")
          }
        >
          {findings[record.data.finding as Finding]}
        </span>{" "}
        {record.data.source} · {record.data.locator}
      </summary>
      <EvidenceSummary record={record} />
    </details>
  );
  return (
    <section
      className="verification-evidence"
      aria-label="Verification evidence"
    >
      <h3>Verification evidence</h3>
      <p>
        These are owner assessments. Recording a source leaves calculated checks
        and outstanding obligations unchanged.
      </p>
      {conflict && (
        <p className="plan-warning" role="status">
          <strong>Conflicting evidence.</strong> Current sources both support
          and contradict the success criterion. Review their conditions and
          limitations.
        </p>
      )}
      {current.length > 0
        ? current.map(entry)
        : props.editable && (
            <p className="muted">
              No evidence recorded for this plan revision.
            </p>
          )}
      {previous.length > 0 && (
        <details>
          <summary>Earlier evidence ({previous.length})</summary>
          <p>These records apply to earlier plan or requirement revisions.</p>
          {previous.map(entry)}
        </details>
      )}
      {props.editable && <EvidenceForm key={current.length} {...props} />}
    </section>
  );
}
