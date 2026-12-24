import { useEffect, useRef, useState } from "react";
import type { Entity, Model } from "./types";
import {
  RaiseAssessmentFinding,
  isAssessmentFinding,
} from "./AssessmentFindings";
import VerificationAssessment, {
  assessmentFor,
} from "./VerificationAssessment";
import VerificationEvidence, {
  evidenceByPlan,
  evidenceForPlan,
} from "./VerificationEvidence";

const methods = ["analysis", "test", "inspection", "demonstration", "review"];
const levels = ["mission", "system", "subsystem", "component"];
const fields = {
  success_criterion: "Success criterion",
  required_evidence: "Required evidence",
  responsible: "Responsible person or role",
  review_point: "Review milestone",
  rationale: "Plan rationale",
};
const keys = Object.keys(fields) as (keyof typeof fields)[];
type Props = {
  model: Model;
  busy: boolean;
  act: (path: string, body: object) => Promise<void>;
  onInspect: (id: string) => void;
  onReview?: () => void;
};

function planningRow(
  model: Model,
  req: Entity,
  sources: Map<string, Entity[]>,
) {
  const item = model.entities[`verification-plan-${req.id}`];
  const plan = item?.kind === "VerificationPlan" ? item : undefined;
  const status = !plan
    ? "Unplanned"
    : req.state === "accepted" &&
        plan.state === "accepted" &&
        plan.data.requirement_revision === req.revision
      ? "Planned"
      : "Needs review";
  const checks = ["wide", "selective"].map((candidate) => {
    const check = model.entities[`check-${req.id}-${candidate}`];
    const result =
      req.state === "stale" || check?.state === "stale"
        ? "stale"
        : check?.kind === "VerificationItem" && check.state === "accepted"
          ? check.data.status
          : "unverified";
    return { candidate, result };
  });
  const unresolved = checks.some(
    ({ candidate, result }) =>
      (!model.selected || candidate === model.selected) && result !== "pass",
  );
  const evidence =
    plan &&
    evidenceForPlan(
      sources.get(plan.id) ?? [],
      req,
      plan,
      status === "Planned",
    );
  const assessment =
    plan && evidence && assessmentFor(model, req, plan, evidence.current);
  return { req, plan, status, checks, unresolved, evidence, assessment };
}

type Row = ReturnType<typeof planningRow>;

export function PlanSummary({
  plan,
  proposal = false,
}: {
  plan: Entity;
  proposal?: boolean;
}) {
  return (
    <dl className="plan-summary">
      <dt>Method and level</dt>
      <dd>
        {plan.data.method} · {plan.data.level}
      </dd>
      {keys
        .filter((key) => !proposal || key !== "rationale")
        .map((key) => (
          <div key={key}>
            <dt>{fields[key]}</dt>
            <dd>{plan.data[key]}</dd>
          </div>
        ))}
    </dl>
  );
}

function PlanEditor({
  row,
  model,
  busy,
  act,
  onInspect,
  onReview,
  editor,
}: Props & { row: Row; editor: React.Ref<HTMLElement> }) {
  const { req, plan, status, checks } = row;
  const [editing, setEditing] = useState(!plan);
  const [draft, setDraft] = useState(() => ({
    method:
      plan?.data.method ??
      (methods.includes(req.data.verification_method)
        ? req.data.verification_method
        : "review"),
    level:
      plan?.data.level ??
      (levels.includes(req.data.level) ? req.data.level : "mission"),
    success_criterion: plan?.data.success_criterion ?? "",
    required_evidence: plan?.data.required_evidence ?? "",
    responsible: plan?.data.responsible ?? "",
    review_point: plan?.data.review_point ?? "",
    rationale: plan?.data.rationale ?? "",
  }));
  const valid = keys.every(
    (key) =>
      draft[key].trim().length >=
      (key === "responsible" || key === "review_point" ? 2 : 3),
  );
  const unchanged =
    status === "Planned" &&
    Object.entries(draft).every(
      ([key, value]) => value.trim() === plan?.data[key],
    );
  const locked = model.baseline || model.archived;
  return (
    <article
      ref={editor}
      tabIndex={-1}
      className="plan-editor"
      aria-label="Verification plan details"
    >
      <div className="row">
        <span className="eyebrow">
          {req.id} · r{req.revision} · {req.data.priority}
        </span>
        <button className="text-button" onClick={() => onInspect(req.id)}>
          Inspect requirement
        </button>
      </div>
      <h3>{req.title}</h3>
      <div className="plan-checks">
        <b>Calculated checks</b>
        {checks.map(({ candidate, result }) => (
          <span key={candidate}>
            {candidate}
            {model.selected === candidate ? " (selected)" : ""} · {result}
          </span>
        ))}
      </div>
      {req.data.formalization?.open_questions?.length > 0 && (
        <details>
          <summary>Open verification questions</summary>
          <ul>
            {req.data.formalization.open_questions.map((question: string) => (
              <li key={question}>{question}</li>
            ))}
          </ul>
        </details>
      )}
      {plan && (
        <p>
          <strong>
            {status === "Planned" ? "Approved plan" : "Previous plan"}
          </strong>{" "}
          · requirement r{plan.data.requirement_revision} · plan r
          {plan.revision}
        </p>
      )}
      {status === "Needs review" && (
        <p className="plan-warning">
          The requirement changed. Review the earlier plan and submit it again
          for approval.
        </p>
      )}
      {plan && !editing && <PlanSummary plan={plan} />}
      {locked ? (
        <p>
          This snapshot is read-only. Reopen the baseline or restore the mission
          to change a plan.
        </p>
      ) : req.state === "stale" ? (
        <p>
          Complete the impact review before planning verification for this
          requirement.
        </p>
      ) : !editing ? (
        <button
          className="secondary"
          disabled={busy}
          onClick={() => setEditing(true)}
        >
          {status === "Planned" ? "Revise plan" : "Review previous plan"}
        </button>
      ) : (
        <form
          onSubmit={(event) => {
            event.preventDefault();
            if (busy || !valid || unchanged) return;
            void act(
              `/requirements/${encodeURIComponent(req.id)}/verification-plan`,
              draft,
            );
          }}
        >
          <div className="plan-pair">
            <label>
              Verification method
              <select
                disabled={busy}
                value={draft.method}
                onChange={(event) =>
                  setDraft({ ...draft, method: event.target.value })
                }
              >
                {methods.map((method) => (
                  <option key={method}>{method}</option>
                ))}
              </select>
            </label>
            <label>
              Verification level
              <select
                disabled={busy}
                value={draft.level}
                onChange={(event) =>
                  setDraft({ ...draft, level: event.target.value })
                }
              >
                {levels.map((level) => (
                  <option key={level}>{level}</option>
                ))}
              </select>
            </label>
          </div>
          {draft.method !== req.data.verification_method && (
            <small>
              The requirement still declares {req.data.verification_method}.
              Explain the different method in your rationale.
            </small>
          )}
          {keys.map((key) => {
            const props = {
              required: true,
              disabled: busy,
              value: draft[key],
              onChange: (
                event: React.ChangeEvent<
                  HTMLInputElement | HTMLTextAreaElement
                >,
              ) => setDraft({ ...draft, [key]: event.target.value }),
            };
            return (
              <label key={key}>
                {fields[key]}
                {key === "responsible" || key === "review_point" ? (
                  <input {...props} maxLength={160} minLength={2} />
                ) : (
                  <textarea
                    {...props}
                    maxLength={2000}
                    minLength={3}
                    rows={2}
                  />
                )}
              </label>
            );
          })}
          <div className="actions">
            <button disabled={busy || !valid || unchanged}>
              Propose verification plan
            </button>
            {plan && (
              <button
                type="button"
                className="secondary"
                onClick={() => setEditing(false)}
              >
                Back to saved plan
              </button>
            )}
          </div>
        </form>
      )}
      {row.evidence && !editing && (
        <VerificationEvidence
          requirementId={req.id}
          evidence={row.evidence}
          editable={!locked && status === "Planned"}
          busy={busy}
          act={act}
        />
      )}
      {row.assessment && row.evidence && !editing && (
        <VerificationAssessment
          key={`${row.assessment.claim?.revision}:${row.evidence.current.map((source) => source.id + "@" + source.revision).join(",")}`}
          assessment={row.assessment}
          model={model}
          sources={row.evidence.current}
          requirementId={req.id}
          busy={busy}
          act={act}
          onInspect={onInspect}
        />
      )}
      {row.assessment?.current && row.assessment.claim && !editing && (
        <RaiseAssessmentFinding
          key={`${row.assessment.claim.revision}:${Object.values(model.entities).filter(isAssessmentFinding).length}`}
          model={model}
          claim={row.assessment.claim}
          busy={busy}
          act={act}
          onReview={onReview}
        />
      )}
    </article>
  );
}

export default function VerificationPlanning(
  props: Props & { initialRequirement?: string },
) {
  const { model } = props;
  const [query, setQuery] = useState("");
  const [filter, setFilter] = useState("All requirements");
  const [selected, setSelected] = useState(props.initialRequirement ?? "");
  const editor = useRef<HTMLElement>(null);
  useEffect(() => {
    if (props.initialRequirement) editor.current?.focus();
  }, [props.initialRequirement]);
  const sources = evidenceByPlan(model);
  const rows = Object.values(model.entities)
    .filter(
      (e) =>
        e.kind === "Requirement" && ["accepted", "stale"].includes(e.state),
    )
    .map((req) => planningRow(model, req, sources));
  const visible = rows.filter(
    ({ req, plan, status, unresolved, evidence, assessment }) =>
      (filter === "All requirements" ||
        filter === status ||
        (filter === "Missing evidence" &&
          status === "Planned" &&
          !evidence?.current.length) ||
        (filter === "Conflicting evidence" && evidence?.conflict) ||
        (filter === "Awaiting assessment" && assessment?.awaiting) ||
        (filter === "Disputed assessments" &&
          assessment?.current &&
          assessment.claim?.data.conclusion === "disputed") ||
        (filter === "Unresolved checks" && unresolved)) &&
      [
        req.id,
        req.title,
        plan?.data.responsible,
        plan?.data.method,
        ...(evidence?.current.map((e) => e.data.source) ?? []),
      ]
        .join(" ")
        .toLowerCase()
        .includes(query.trim().toLowerCase()),
  );
  const active = visible.find((row) => row.req.id === selected) ?? visible[0];
  const states = ["Unplanned", "Needs review", "Planned"];
  return (
    <section className="panel planning" aria-label="Verification planning">
      <h2>Verification planning</h2>
      <p>
        Plan the work and evidence each requirement needs. Approving a plan
        leaves calculated checks and outstanding obligations unchanged.
      </p>
      {!rows.length ? (
        <p>Approve the initial requirements to start planning.</p>
      ) : (
        <>
          <div className="plan-counts">
            {states.map((state) => (
              <span key={state}>
                <strong>
                  {rows.filter((row) => row.status === state).length}
                </strong>
                {state}
              </span>
            ))}
          </div>
          <div className="plan-pair">
            <label>
              Search plans
              <input
                type="search"
                value={query}
                placeholder="Requirement, person, role, method or source"
                onChange={(event) => setQuery(event.target.value)}
              />
            </label>
            <label>
              Show requirements
              <select
                value={filter}
                onChange={(event) => setFilter(event.target.value)}
              >
                {[
                  "All requirements",
                  ...states,
                  "Unresolved checks",
                  "Missing evidence",
                  "Conflicting evidence",
                  "Awaiting assessment",
                  "Disputed assessments",
                ].map((option) => (
                  <option key={option}>{option}</option>
                ))}
              </select>
            </label>
          </div>
          {filter === "Missing evidence" && (
            <p>
              Only current approved plans without an approved source are shown.
            </p>
          )}
          {filter === "Unresolved checks" && (
            <p>
              Includes missing, stale, failed and unverified checks for{" "}
              {model.selected
                ? `the selected ${model.selected} concept`
                : "either concept"}
              .
            </p>
          )}
          {active ? (
            <div className="plan-layout">
              <div className="plan-list">
                {visible.map(({ req, plan, status, evidence, assessment }) => (
                  <button
                    key={req.id}
                    aria-pressed={active.req.id === req.id}
                    onClick={() => setSelected(req.id)}
                  >
                    <span className="row">
                      <small>{req.id}</small>
                      <span
                        className={
                          "badge " +
                          (status === "Planned"
                            ? "calc"
                            : status === "Needs review"
                              ? "stale"
                              : "unknown")
                        }
                      >
                        {status}
                      </span>
                    </span>
                    {req.title}
                    {plan && (
                      <small>
                        {plan.data.method} · {plan.data.responsible}
                        {status === "Planned" && evidence && (
                          <>
                            {" "}
                            · {evidence.current.length}{" "}
                            {evidence.current.length === 1
                              ? "source"
                              : "sources"}
                          </>
                        )}
                      </small>
                    )}
                    {evidence?.conflict && (
                      <span className="badge stale">Conflicting evidence</span>
                    )}
                    {assessment?.awaiting && <small>Awaiting assessment</small>}
                    {assessment?.current && (
                      <small>
                        Assessment · {assessment.claim?.data.conclusion}
                      </small>
                    )}
                  </button>
                ))}
              </div>
              <PlanEditor
                editor={editor}
                key={`${active.req.id}:${active.req.revision}:${active.plan?.revision}`}
                row={active}
                {...props}
              />
            </div>
          ) : (
            <p>No requirements match these filters.</p>
          )}
        </>
      )}
    </section>
  );
}
