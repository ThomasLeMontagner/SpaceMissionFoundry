import { useState } from "react";
import type { Entity, Model } from "./types";

export function assessmentFor(
  model: Model,
  req: Entity,
  plan: Entity,
  sources: Entity[],
) {
  const item = model.entities[`verification-assessment-${req.id}`];
  const claim =
    item?.kind === "Claim" &&
    item.data.record_type === "verification_assessment"
      ? item
      : undefined;
  const refs = claim?.data.evidence_revisions ?? {};
  const current =
    claim?.state === "accepted" &&
    claim.data.requirement === req.id &&
    claim.data.requirement_revision === req.revision &&
    claim.data.plan === plan.id &&
    claim.data.plan_revision === plan.revision &&
    sources.length > 0 &&
    sources.length === Object.keys(refs).length &&
    sources.every((source) => refs[source.id] === source.revision);
  return { claim, current, awaiting: sources.length > 0 && !current };
}

type Props = {
  assessment: ReturnType<typeof assessmentFor>;
  model: Model;
  sources: Entity[];
  requirementId: string;
  busy: boolean;
  act: (path: string, body: object) => Promise<void>;
  onInspect: (id: string) => void;
};

const fields = {
  rationale: "Assessment rationale",
  limitations: "Limitations",
  follow_up: "Follow-up action",
};
const keys = Object.keys(fields) as (keyof typeof fields)[];

export function AssessmentSummary({
  claim,
  model,
  onInspect,
}: {
  claim: Entity;
  model: Model;
  onInspect: Props["onInspect"];
}) {
  const data = claim.data;
  return (
    <div className="assessment-summary">
      <dl className="plan-summary">
        <dt>Conclusion</dt>
        <dd>
          <strong>{data.conclusion}</strong>
        </dd>
        <dt>Criterion</dt>
        <dd>{data.success_criterion}</dd>
        <dt>Applies to</dt>
        <dd>
          {data.requirement} r{data.requirement_revision} · plan r
          {data.plan_revision}
        </dd>
        {keys.map((key) => (
          <div key={key}>
            <dt>{fields[key]}</dt>
            <dd>{data[key]}</dd>
          </div>
        ))}
        <dt>Sources reviewed</dt>
        <dd>
          {Object.entries(data.evidence_revisions).map(([id, revision]) => {
            const source = model.entities[id];
            return source && source.revision === revision ? (
              <button
                type="button"
                className="text-button"
                key={id}
                onClick={() => onInspect(id)}
              >
                {source.data.source} · {source.data.locator} · r
                {source.revision} · {source.data.finding}
              </button>
            ) : (
              <div key={id}>
                {id} · r{String(revision)} (historical)
              </div>
            );
          })}
        </dd>
      </dl>
    </div>
  );
}

export default function VerificationAssessment({
  assessment,
  model,
  sources,
  requirementId,
  busy,
  act,
  onInspect,
}: Props) {
  const { claim, current } = assessment;
  const [editing, setEditing] = useState(false);
  const [draft, setDraft] = useState({
    rationale: current ? String(claim?.data.rationale) : "",
    limitations: current ? String(claim?.data.limitations) : "",
    follow_up: current ? String(claim?.data.follow_up) : "",
  });
  const valid =
    keys.every((key) => draft[key].trim().length >= 3) &&
    (!current || keys.some((key) => draft[key].trim() !== claim?.data[key]));
  if (!claim && !sources.length) return null;
  return (
    <section
      className="verification-assessment"
      aria-label="Evidence assessment"
    >
      <h3>Evidence assessment</h3>
      {claim &&
        (current ? (
          <>
            <p className="eyebrow">Approved assessment · r{claim.revision}</p>
            <AssessmentSummary
              claim={claim}
              model={model}
              onInspect={onInspect}
            />
          </>
        ) : (
          <>
            <p className="plan-warning">
              The evidence or its scope changed. The previous assessment no
              longer applies.
            </p>
            <details>
              <summary>Previous assessment</summary>
              <AssessmentSummary
                claim={claim}
                model={model}
                onInspect={onInspect}
              />
            </details>
          </>
        ))}
      {!current && sources.length > 0 && (
        <p>
          Review all {sources.length} current{" "}
          {sources.length === 1 ? "source" : "sources"} against the criterion.
          This review leaves calculated results unchanged.
        </p>
      )}
      {!model.baseline &&
        !model.archived &&
        sources.length > 0 &&
        (editing ? (
          <form
            aria-label="Assessment draft"
            onSubmit={(event) => {
              event.preventDefault();
              if (valid && !busy)
                void act(
                  `/requirements/${encodeURIComponent(requirementId)}/verification-assessment`,
                  draft,
                );
            }}
          >
            <p>
              Opposing findings make the assessment disputed. Otherwise, any
              inconclusive source makes the assessment inconclusive. Unanimous
              findings determine support or contradiction.
            </p>
            {keys.map((key) => (
              <label key={key}>
                {fields[key]}
                <textarea
                  rows={2}
                  minLength={3}
                  maxLength={2000}
                  required
                  disabled={busy}
                  value={draft[key]}
                  onChange={(event) =>
                    setDraft({ ...draft, [key]: event.target.value })
                  }
                />
              </label>
            ))}
            <div className="actions">
              <button disabled={busy || !valid}>Propose assessment</button>
              <button
                type="button"
                className="secondary"
                disabled={busy}
                onClick={() => setEditing(false)}
              >
                Cancel assessment
              </button>
            </div>
          </form>
        ) : (
          <button disabled={busy} onClick={() => setEditing(true)}>
            {current
              ? "Revise assessment"
              : claim
                ? "Reassess evidence"
                : "Assess evidence"}
          </button>
        ))}
    </section>
  );
}
