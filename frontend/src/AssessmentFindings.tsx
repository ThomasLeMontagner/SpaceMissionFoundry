import { useState } from "react";
import type { Entity, Model } from "./types";

type Props = {
  model: Model;
  busy: boolean;
  act: (path: string, body: object) => Promise<void>;
};

export function isAssessmentFinding(item: Entity) {
  return (
    item.kind === "ReviewFinding" &&
    item.data.record_type === "assessment_finding"
  );
}

export function blocksBaseline(item: Entity) {
  return (
    isAssessmentFinding(item) &&
    item.data.severity === "critical" &&
    ["open", "proposed"].includes(item.state)
  );
}

const stateLabel = (state: string) =>
  state === "proposed" ? "Resolution proposed" : state;
const actionLabels: Record<string, string> = {
  propose: "Propose resolution",
  return: "Return for revision",
  resolve: "Accept resolution",
  verify: "Verify resolution",
  close: "Close finding",
  reject: "Reject finding",
  waive: "Waive finding",
  reopen: "Reopen finding",
};

export function RaiseAssessmentFinding({
  model,
  claim,
  busy,
  act,
  onReview,
}: Props & { claim: Entity; onReview?: () => void }) {
  const [adding, setAdding] = useState(false);
  const [severity, setSeverity] = useState("major");
  const findings = Object.values(model.entities).filter(
    (item) => isAssessmentFinding(item) && item.data.assessment === claim.id,
  );
  const plan = model.entities[claim.data.plan];
  return (
    <section className="raise-finding" aria-label="Raise an assessment finding">
      {findings.length > 0 && (
        <div>
          <p>
            {findings.length} {findings.length === 1 ? "finding" : "findings"}{" "}
            recorded across assessment revisions.
          </p>
          {onReview && (
            <button className="text-button" onClick={onReview}>
              Manage in Conflicts &amp; review →
            </button>
          )}
        </div>
      )}
      {!model.baseline &&
        !model.archived &&
        (!adding ? (
          <button
            className="secondary"
            disabled={busy}
            onClick={() => setAdding(true)}
          >
            Raise finding
          </button>
        ) : (
          <form
            aria-label="New assessment finding"
            onSubmit={(event) => {
              event.preventDefault();
              if (busy) return;
              void act(
                `/requirements/${encodeURIComponent(claim.data.requirement)}/assessment-findings`,
                Object.fromEntries(new FormData(event.currentTarget).entries()),
              );
            }}
          >
            <h3>Raise a finding</h3>
            <p>
              Record an issue against assessment r{claim.revision}. You can
              manage it in Conflicts &amp; review.
            </p>
            <label>
              Issue
              <textarea
                name="issue"
                required
                minLength={3}
                maxLength={2000}
                rows={2}
                disabled={busy}
              />
            </label>
            <label>
              Severity
              <select
                name="severity"
                value={severity}
                onChange={(event) => setSeverity(event.target.value)}
                disabled={busy}
              >
                <option value="minor">Minor</option>
                <option value="major">Major</option>
                <option value="critical">Critical</option>
              </select>
            </label>
            {severity === "critical" && (
              <p className="plan-warning">
                This finding will block baseline approval until resolved or
                explicitly waived.
              </p>
            )}
            <label>
              Responsible person or role
              <input
                name="responsible"
                defaultValue={plan?.data.responsible}
                required
                minLength={2}
                maxLength={160}
                disabled={busy}
              />
            </label>
            <label>
              Review point
              <input
                name="review_point"
                defaultValue={plan?.data.review_point}
                required
                minLength={2}
                maxLength={160}
                disabled={busy}
              />
            </label>
            <label>
              Proposed resolution
              <textarea
                name="proposed_resolution"
                defaultValue={claim.data.follow_up}
                required
                minLength={3}
                maxLength={2000}
                rows={2}
                disabled={busy}
              />
            </label>
            <div className="actions">
              <button disabled={busy}>Open finding</button>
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
        ))}
    </section>
  );
}

type HistoryEntry = {
  action: string;
  state: string;
  reason: string;
  revision: number;
  actor: string;
  at: string;
};

function FindingActions({
  finding,
  busy,
  act,
}: Pick<Props, "busy" | "act"> & { finding: Entity }) {
  const [action, setAction] = useState("");
  const [reason, setReason] = useState("");
  const [confirm, setConfirm] = useState(false);
  const valid =
    action && reason.trim().length >= 3 && (action !== "waive" || confirm);
  return (
    <form
      className="finding-actions"
      onSubmit={(event) => {
        event.preventDefault();
        if (!valid || busy) return;
        void act(
          `/assessment-findings/${encodeURIComponent(finding.id)}/actions`,
          { action, reason, confirm_waiver: confirm },
        );
      }}
    >
      <label>
        Review action
        <select
          disabled={busy}
          value={action}
          onChange={(event) => {
            setAction(event.target.value);
            setReason("");
            setConfirm(false);
          }}
        >
          <option value="">Choose an action</option>
          {finding.data.available_actions.map((key: string) => (
            <option key={key} value={key}>
              {actionLabels[key]}
            </option>
          ))}
        </select>
      </label>
      {action && (
        <>
          <label>
            {action === "propose"
              ? "Resolution for review"
              : "Decision rationale"}
            <textarea
              disabled={busy}
              required
              minLength={3}
              maxLength={2000}
              rows={2}
              value={reason}
              onChange={(event) => setReason(event.target.value)}
            />
          </label>
          {action === "waive" && (
            <label className="check">
              <input
                type="checkbox"
                checked={confirm}
                disabled={busy}
                onChange={(event) => setConfirm(event.target.checked)}
              />
              I explicitly waive this finding and accept the residual risk.
            </label>
          )}
          <button disabled={busy || !valid}>{actionLabels[action]}</button>
        </>
      )}
    </form>
  );
}

export default function AssessmentFindings({
  model,
  busy,
  act,
  onInspect,
}: Props & { onInspect: (id: string) => void }) {
  const [selected, setSelected] = useState("");
  const findings = Object.values(model.entities)
    .filter(isAssessmentFinding)
    .sort(
      (a, b) =>
        Number(blocksBaseline(b)) - Number(blocksBaseline(a)) ||
        b.revision - a.revision,
    );
  if (!findings.length) return null;
  const item = findings.find((f) => f.id === selected) ?? findings[0];
  const data = item.data;
  const source = model.entities[data.assessment];
  const current =
    source?.state === "accepted" &&
    source.revision === data.assessment_revision;
  return (
    <section
      className="panel assessment-findings"
      aria-label="Assessment findings"
    >
      <h2>Assessment findings</h2>
      <p>
        These findings track follow-up work. Resolving one leaves the assessment
        and verification checks unchanged.
      </p>
      <label>
        Finding to review
        <select
          value={item.id}
          onChange={(event) => setSelected(event.target.value)}
        >
          {findings.map((f) => (
            <option key={f.id} value={f.id}>
              {f.data.severity} · {stateLabel(f.state)} · {f.data.requirement} ·{" "}
              {f.data.issue}
            </option>
          ))}
        </select>
      </label>
      <div className="row">
        <span className="eyebrow">
          {data.requirement} · assessment r{data.assessment_revision} ·{" "}
          {data.conclusion}
        </span>
        <span className="badge">
          {data.severity} · {stateLabel(item.state)}
        </span>
      </div>
      <h3>{data.issue}</h3>
      {blocksBaseline(item) && (
        <p className="plan-warning">
          Baseline approval is blocked until you accept a resolution or waive
          this critical finding.
        </p>
      )}
      {!current && (
        <p className="plan-warning">
          This finding refers to an earlier assessment. Check the original scope
          before deciding.
        </p>
      )}
      <dl className="plan-summary">
        <dt>Criterion</dt>
        <dd>{data.criterion}</dd>
        <dt>Responsible</dt>
        <dd>{data.responsible}</dd>
        <dt>Review point</dt>
        <dd>{data.review_point}</dd>
        <dt>Original proposal</dt>
        <dd>{data.proposed_resolution}</dd>
        {data.resolution && (
          <>
            <dt>Resolution</dt>
            <dd>{data.resolution}</dd>
          </>
        )}
      </dl>
      {current && (
        <button className="text-button" onClick={() => onInspect(source.id)}>
          Inspect source assessment
        </button>
      )}
      <details>
        <summary>Finding history ({data.history.length})</summary>
        {data.history.map((entry: HistoryEntry) => (
          <div className="timeline" key={entry.revision}>
            <b>r{entry.revision}</b>
            <div>
              {entry.action === "raise"
                ? "Finding opened"
                : actionLabels[entry.action]}{" "}
              · {stateLabel(entry.state)}
              <small>
                {entry.actor} · {new Date(entry.at).toLocaleString()}
              </small>
              <p>{entry.reason}</p>
            </div>
          </div>
        ))}
      </details>
      {model.baseline || model.archived ? (
        <p>This snapshot is read-only.</p>
      ) : (
        <FindingActions
          key={item.id + ":" + item.revision}
          finding={item}
          busy={busy}
          act={act}
        />
      )}
    </section>
  );
}
