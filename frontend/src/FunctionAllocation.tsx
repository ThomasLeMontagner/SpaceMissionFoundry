import { useEffect, useState } from "react";
import { request } from "./api";
import type { Model } from "./types";

type Props = {
  model: Model;
  busy: boolean;
  act: (path: string, body?: any) => Promise<void>;
  onInspect: (id: string) => void;
};
export default function FunctionAllocation(props: Props) {
  const { model } = props;
  const [data, setData] = useState<any>(null),
    [error, setError] = useState("");
  const [selected, setSelected] = useState("");
  useEffect(() => {
    let active = true;
    setError("");
    setData(null);
    request(`/missions/${model.id}/function-allocations`)
      .then((value) => {
        if (active) setData({ ...value, missionId: model.id });
      })
      .catch((e) => {
        if (active) setError(String(e));
      });
    return () => {
      active = false;
    };
  }, [model.id, model.revision]);
  if (error) return <p role="alert">{error}</p>;
  if (!data || data.missionId !== model.id || data.revision !== model.revision)
    return <p>Loading functional allocations…</p>;
  const row =
    data.functions.find((f: any) => f.id === selected) || data.functions[0];
  return (
    <section className="panel" aria-label="Functional allocation">
      <h2>Functions and physical responsibility</h2>
      <p>
        Explicit links connect functions to components. These shared concept
        records have no candidate-specific allocation, and assignments do not
        demonstrate performance or verification.
      </p>
      <details>
        <summary>Allocation findings ({data.findings.length})</summary>
        <p>
          Structural checks are advisory. Missing links do not prove a component
          is unnecessary or a function impossible.
        </p>
        {data.findings.map((f: any) => (
          <p key={f.id}>
            <strong>
              {model.entities[f.object_id]?.title || f.object_id}:
            </strong>{" "}
            {f.message}{" "}
            <button
              onClick={() => {
                if (data.functions.some((r: any) => r.id === f.object_id))
                  setSelected(f.object_id);
                else props.onInspect(f.object_id);
              }}
            >
              Inspect {f.object_id}
            </button>
          </p>
        ))}
        {data.findings.length === 0 && (
          <p>
            No structural findings. Completeness and adequacy still need
            engineering review.
          </p>
        )}
      </details>
      {row ? (
        <>
          <label>
            Function to allocate
            <select
              value={row.id}
              onChange={(e) => setSelected(e.target.value)}
            >
              {data.functions.map((f: any) => (
                <option key={f.id} value={f.id}>
                  {f.title} — {f.state}
                </option>
              ))}
            </select>
          </label>
          <Editor
            key={`${model.id}:${model.revision}:${row.id}`}
            {...props}
            row={row}
            components={data.components}
          />
        </>
      ) : (
        <p>Approve architecture functions and components to begin.</p>
      )}
      <h3>Components and assigned functions</h3>
      {data.components.map((c: any) => (
        <article key={c.id}>
          <h4>
            <button onClick={() => props.onInspect(c.id)}>{c.title}</button> ·{" "}
            {c.state}
          </h4>
          {c.functions.length ? (
            <ul>
              {c.functions.map((id: string) => (
                <li key={id}>
                  <button onClick={() => setSelected(id)}>
                    {model.entities[id].title}
                  </button>
                </li>
              ))}
            </ul>
          ) : (
            <p>No explicit function allocation.</p>
          )}
        </article>
      ))}
    </section>
  );
}
function Editor({
  model,
  busy,
  act,
  onInspect,
  row,
  components,
}: Props & { row: any; components: any[] }) {
  const [targets, setTargets] = useState<string[]>(row.targets),
    [reason, setReason] = useState("");
  const ids = [
    ...new Set<string>([...row.targets, ...components.map((c) => c.id)]),
  ];
  const label = (id: string) =>
    `${id} — ${model.entities[id]?.title || "Missing component"}`;
  const changed =
    !!row.legacy_target ||
    [...targets].sort().join("\n") !== [...row.targets].sort().join("\n");
  return (
    <form
      onSubmit={(e) => {
        e.preventDefault();
        void act(`/objects/${row.id}/edit`, {
          changes: { allocation_ids: targets },
          reason,
        });
      }}
    >
      <fieldset disabled={busy || !!model.baseline || !!model.archived}>
        <legend>Review component assignments</legend>
        <p>
          Current explicit assignments:{" "}
          {row.targets.map(label).join("; ") || "None"}
        </p>
        {row.legacy_target && (
          <div className="notice">
            <p>
              Legacy declaration: {label(row.legacy_target)}. Review it before
              adopting; approval replaces this field with explicit links.
            </p>
            <button
              type="button"
              disabled={!components.some((c) => c.id === row.legacy_target)}
              onClick={() =>
                setTargets([...new Set([...targets, row.legacy_target])])
              }
            >
              Use legacy declaration
            </button>
          </div>
        )}
        {ids.map((id) => (
          <label className="check" key={id}>
            <input
              type="checkbox"
              checked={targets.includes(id)}
              onChange={(e) =>
                setTargets(
                  e.target.checked
                    ? [...targets, id]
                    : targets.filter((key) => key !== id),
                )
              }
            />
            {label(id)}
            {!components.some((c) => c.id === id) &&
              " (invalid; remove to repair)"}
          </label>
        ))}
        <p>
          Proposed assignments:{" "}
          {targets.map(label).join("; ") ||
            "None — removes assignments and legacy declaration"}
        </p>
        <label>
          Function allocation rationale
          <textarea
            required
            minLength={3}
            maxLength={2000}
            value={reason}
            onChange={(e) => setReason(e.target.value)}
          />
        </label>
        <p>
          Separate approval may require impact review and recalculation.
          Affected requirements return to partial scope; their old criteria do
          not automatically prove the revised implementation.
        </p>
        <button
          disabled={!changed || targets.length > 20 || reason.trim().length < 3}
        >
          Propose function allocation for approval
        </button>
        <button type="button" onClick={() => onInspect(row.id)}>
          Inspect function details
        </button>
      </fieldset>
    </form>
  );
}
