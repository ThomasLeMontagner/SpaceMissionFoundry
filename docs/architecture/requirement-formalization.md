# Owner-guided requirement formalization

The Requirements readiness endpoint is read-only. It reports accepted/stale requirements, existing criteria, owner-assessed scope and recorded clarification history. A deterministic parser suggests only a literal acquisition-to-delivery deadline with its source phrase. It does not derive arbitrary requirements or call an LLM.

Clarification notes are immutable AgentRun records labeled `requirement-formalization` and `owner-guided; no model call`. Replies link to the previous note without replacing it. They bind to the complete source requirement snapshot; stale-source replies are rejected. Ten current threads are allowed per source requirement. Notes use ordinary revision-checked store transactions and baseline/archive/pending-proposal guards.

Formalization creates an ordinary human design-change proposal. Accepted requirements remain unchanged until approval. Current leaf notes are automatically linked as evidence; unanswered questions prevent full coverage. Full coverage also requires a supported criterion and explicit confirmation. Approval uses the existing invalidation and recalculation workflow.

Scope metadata captures the exact statement, criterion, coverage, basis, outstanding questions and clarification references. The shared verification evaluator preserves numerical failures but changes a numeric pass to unverified for partial or obsolete scope. Consequently strict mission-check alternatives cannot treat a partial pass as fulfillment of a mandatory requirement. Owner assessment does not establish the scientific adequacy of the criterion. Legacy criteria without metadata retain previous semantics, explicitly labeled unassessed.

No migration or provider configuration is needed. General AI requirement derivation, multiple criteria per requirement and independent semantic scope validation remain outside this slice.

## Bounded AI assistance (v0.22)

`requirement-collaboration` AgentRun records are separate from immutable owner-guided notes. The run snapshots one accepted/stale requirement and the current clarification history. Mission questions pause for owner answers; Systems selects only a catalogue key, never numerical values. The catalogue contains accepted criteria, literal deadline extraction, and optional typed owner criteria with provenance. A separate reviewer sees the proposal, source statement, catalogue and answers, then recommends submit/revise/clarify. Simulation is explicitly labeled and does not interpret free-text intent.

Tasks are manually advanced, with a persisted claim and conservative token reservation before any provider call. Completion checks the attempt identity, lease, unchanged source, mission pause/archive/baseline and pending proposals. Failed calls retain unknown usage and require explicit retry; expired working claims can be recovered after two minutes. Recovery fences late responses and preserves previous completed task results. Three answer rounds, ten attempts and whole-run token/cost/elapsed limits bound work. No durable automatic scheduler is added.

Submission rechecks the requirement and clarification history. A favorable review and a supported selection create an ordinary partial formalization proposal atomically with the run's submission marker and event; the run is linked as proposal evidence. Source clarification questions answered within the run are linked to those recorded answers. Generic approval/invalidation/recalculation is unchanged. Independent review means a separate call and role contract; it may use the same configured model. Context and provider responses are bounded and validated; oversized contexts fail safely. General autonomous derivation and semantic completeness validation remain unsupported.

## Explicit automatic progression (v0.23)

The run endpoint persists an exclusive execution ID and two-minute lease before scheduling a background worker. A worker processes at most three remaining role tasks and never crosses an owner clarification boundary, submits a proposal or approves one. Every task retains the existing provider, source, budget, attempt and task-lease checks. Starting a task renews the execution lease. Manual tasks, answers and submission reject active automatic ownership; revision-checked saves prevent duplicate claims.

Pause and cancellation stop the execution claim. Completion checks both task and execution identities, status and leases, fencing late responses even after rapid pause/resume. Unknown usage reservations remain accounted. Exceptions stop the worker without retries. Bookkeeping writes preserve unrelated pending proposal target revisions; competing writes are never overwritten.

Explicit recovery can clear an expired idle claim while preserving ready, awaiting-answers or review-ready state. No call acknowledgement is needed for an idle checkpoint. Failed or interrupted live tasks still require acknowledgement of uncertain charges. Recovery never starts work itself. Historical manual runs with no execution metadata remain supported. A server restart does not reschedule workers; this is bounded background progression rather than a general durable job scheduler.

## Source-bound decomposition (v0.24)

The requirement run's optional `study` is `formalization` (legacy default) or `decomposition`. Both modes share role stages, budgets, exclusive automatic progression, task leases, clarification rounds, review and human submission gates. Decomposition returns a strict two-to-five-child contract. Each child quotes a substring of the parent title or a recorded owner answer, references an existing criterion catalogue key or null, and records rationale plus unresolved obligations. Exact-source and distinct-statement validation runs before review and again at submission. Simulation supports literal delivery-deadline separation only; live mode uses three separate bounded provider calls.

A new `requirement decomposition` proposal adds Requirements owned by Systems; it never replaces the parent. The protocol validates the unchanged parent snapshot, completed independent review, single referenced run, exact reviewed child operations and one child set per parent. Child priority is inherited, coverage is partial, and relations identify both the parent and source run. Approval revalidates the same contract, creates all children atomically and requires recalculation when analyses exist. Rejection and challenge create no entities; revision snapshots preserve history.

Existing requirement evaluation treats children independently. Missing criteria and partial coverage remain unverified, and no child-to-parent pass aggregation is introduced. Source quotation proves provenance, not semantic adequacy, independence or complete coverage; independent review and owner approval assess those limitations. Later parent edits invalidate dependent children through existing traceability. General requirement synthesis, recursive automatic decomposition and multiple competing accepted decompositions are outside this slice.

## Advisory quality checks (v0.25)

The existing read-only readiness endpoint includes a `quality` report computed from the same model snapshot. Stable finding IDs combine entity ID and check code; the report carries its source revision. The UI isolates mission/revision responses and offers type filters and navigation to affected requirements. There are no new writes, migrations or provider calls.

Active accepted/stale requirements and objectives are checked using exact derivation IDs, iterative graph reachability, whitespace/case-normalized duplicate titles, a small explicit English wording lexicon and conjunction pattern, and existing typed criterion/scope validators. Proposed/rejected records are excluded. Cycles are reported only for their members; objective support is structural reachability, not adequacy. Criterion support and owner scope are distinct from calculated pass/fail evidence. These checks do not detect all semantic contradictions, solution bias, overlaps or omissions and do not gate approvals. Parent derivations can be corrected through the reviewed editor described below. Other relationship types remain outside that editor.

## Reviewed parent links (v0.26)

`EditChanges.parent_ids` exposes a bounded replacement set, retaining non-derivation relations. The existing design-change proposal and decision workflow provides revision, pending-proposal, archive and baseline guards. `requirement_links.validate_links` validates the complete proposed graph at both submission and acceptance, including multi-operation cycles; unchanged legacy links are tolerated so unrelated repairs remain possible. Accepted/stale parents are allowed, as are active parents introduced within the same validated proposal.

Changing parent IDs produces a partial formalization bound to the unchanged/current statement and criterion, with an explicit applicability question. Protocol validation rejects attempts to bypass this reassessment. Existing invalidation and impact/recalculation behavior applies to replacement requirements. Decomposition metadata retains the original derivation source for audit, independently of current parent links. No criterion inference, semantic sufficiency or parent verification aggregation is introduced.

## Owner-authored creation (v0.27)

`POST /api/missions/{id}/requirements` accepts a strict `RequirementDraft` and source revision. The service generates a UUID-based ID and records a one-operation `manual requirement` proposal without inserting the entity into the accepted model. Current revision, pending proposal, archive and baseline guards reuse the existing owner workflow. Parent validation runs against the proposed graph both at submission and acceptance.

The protocol grants a narrow human add exception only for this proposal type. A dedicated validator reconstructs the allowed draft fields and rejects fabricated criterion/scope, extra metadata, other entity kinds or operations, and altered classification. Source text remains a declared source; classification is Explicit assumption. The new requirement has no criterion and a partial formalization with an applicability/evidence question.

Approval clears existing selection, marks its Decision stale and uses the existing recalculation gate when analyses exist. The new requirement then receives fresh per-candidate unverified checks. Rejection/challenge adds no requirement; revision and baseline snapshots retain prior contents. There is no objective creation, automatic criterion extraction, semantic completeness assessment or model call in this workflow.

## Requirement responsibility allocations (v0.28)

`EditChanges.allocation_ids` replaces only `allocated_to` relations on a Requirement; an empty list explicitly removes all assignments. The existing design-change proposal carries rationale and revision guards. Protocol validation checks changed assignments against the complete proposed graph at submission and acceptance: targets must be Function/Component records in the same mission and active (accepted/stale, or active records in the same proposal). Duplicate/dangling relations and target count are guarded. Unchanged legacy links remain available for staged correction.

Changing allocations binds a new partial formalization to the current statement/criterion with a question about responsibility, current parents and previously unresolved obligations. Parent and other links plus decomposition metadata remain intact; former scope details remain in history. Generic dependency invalidation traverses allocation links in reverse, so changing a target stales its allocated requirements. The visited-set guard handles reference architecture cycles between requirement responsibility and functional dependency. Requirement replacement also triggers downstream impact review and recalculation, without implying verification.

The UI compares assignments and shows incoming active requirements for a selected target. Read-only quality checks flag absent links when active architecture targets exist, invalid/inactive targets and stale targets. These are advisory structural checks, not semantic sufficiency or compliance assessments. Shared reference targets have no candidate scope; function-to-component editing is described below; general allocation completeness remains future work.

## Functional-to-physical allocation (v0.29)

The existing owner edit endpoint accepts `allocation_ids` on an active Function. `validate_functions` restricts human Function replacements to the allocation relation set and removal of `data.allocated_element`; title, classification and other data/relations remain unchanged. Component targets are validated against the complete proposed graph at submission and acceptance, with existing revision/pending/archive/baseline guards. Empty assignments are allowed as an explicit reviewed removal.

Legacy declarations are displayed as hints but do not satisfy structural checks. Adoption creates explicit `allocated_to` links only after approval and removes the ambiguous legacy field, avoiding two sources of truth. No migration changes historical snapshots. The read-only function-allocations endpoint returns a revision-bound report with missing/invalid/stale targets and components lacking incoming function assignments. Its UI discards outdated mission/revision responses.

Replacement functions reuse transitive invalidation (including cyclic reference dependencies). The affected requirements receive a fresh partial scope assessment, preserving their statements/criteria and referencing prior unresolved obligations; previous scope remains in history. Impact review and recalculation do not imply implementation sufficiency. Shared reference functions/components have no per-candidate scope. No model calls, function synthesis, physical feasibility solver or broad function editor is included.

## Read-only traceability explorer (v0.30)

`domain/traceability.py` projects a single Model snapshot into requirement rows, record labels/states and explicit edges. Iterative DFS follows only valid active Requirement → Requirement/Objective derivation edges, distinguishes shared ancestors from cycles and collects reachable objectives. Responsibility columns separately record direct Requirement → Component assignments and Requirement → Function → Component pairs. Parent allocations and `allocated_element` legacy fields never create inferred edges. Stale records remain visible with advisory warnings; invalid edges are retained with `valid=false` for audit but excluded from valid paths.

The read-only endpoints accept an optional nonnegative revision. The UI always requests its current displayed model revision and rejects responses from another mission/revision. Exports use that same revision and include all rows irrespective of filters. CSV uses standard quoting and prefixes potentially executable formula cells; JSON preserves exact strings. No graph mutation, provider call, baseline creation or verification-state update occurs. Reachability is structural and mission-level; it does not prove completeness, satisfaction, feasibility or applicability to a candidate.

## Verification planning (v0.31)

`POST /api/missions/{id}/requirements/{requirement_id}/verification-plan` accepts a model revision and a strict owner draft. The server derives the stable plan ID, source requirement revision and `depends_on` link. The proposal protocol reconstructs the operation at submission and acceptance, rejecting changes to the source, classification, target or allowed fields. Pending decisions, immutable baselines, archives and stale mission revisions use the existing workflow guards.

Each requirement has at most one current `VerificationPlan`. Replacing a requirement or invalidating it through a dependency supersedes the plan. Restoring a different requirement snapshot also supersedes any plan or pending plan proposal bound to its old revision. The workspace keeps the previous plan visible and checks the revision again before labeling it current. Reapproval can reuse its fields once the requirement is accepted again.

The workspace reads candidate results from the existing deterministic `VerificationItem` records. Plan descriptions never become calculator input, measured evidence, a pass or a new baseline gate. Review decisions are audited separately. JSON snapshots, CSV and Markdown exports preserve plans alongside calculated results. No additional storage table, migration, provider call or external assignment service is needed.

## Verification evidence (v0.32)

`POST /api/missions/{id}/requirements/{requirement_id}/verification-evidence` takes the current mission revision and a strict owner draft. The server requires an accepted requirement and an accepted plan for that requirement revision. It derives the record ID from the proposal ID and captures both source revisions and two `depends_on` links. Submission and acceptance reconstruct the operation, rejecting mismatched revisions, extra fields, duplicate records and replacements.

Each approval adds one `Evidence` entity marked `verification_evidence`. Its classification remains `Unknown`. The protocol excludes these owner assessments from the evidence that could authorize a sourced fact. Text is stored as data and rendered as text. No external document is fetched. The existing model snapshots and report exporters retain the records without a database migration.

Requirement and plan changes supersede dependent records. Restoring a different plan snapshot also supersedes pending source proposals and earlier records before the store assigns new revisions. Earlier sources remain readable. The planning view checks both captured revisions, counts current records and flags opposing owner findings. An inconclusive record counts as a source but cannot produce a conflict on its own. The advisory register never changes calculated outcomes, selection or verification gates.

## Criterion assessments (v0.33)

`POST /api/missions/{id}/requirements/{requirement_id}/verification-assessment` accepts the current mission revision and three bounded fields named `rationale`, `limitations` and `follow_up`. The service requires an accepted plan for the current accepted requirement. It collects all accepted evidence matching both IDs and revisions. The server alone sets the conclusion and source references. It reconstructs the operation during submission and approval, including the sorted source IDs, per-source revisions and typed links.

One stable `Claim` per requirement stores the criterion text, notes and conclusion under `record_type=verification_assessment`. Its classification remains `Unknown`. The claim depends on the plan and requirement and has one `evidenced_by` link per source. Opposing findings take precedence over inconclusive findings. Otherwise only unanimous findings yield directional conclusions. No text analysis or model call is involved.

A newly approved source explicitly supersedes the earlier assessment because its link could not exist in the old claim. Requirement and plan changes use normal downstream invalidation. When restoring history, changed dependencies receive new revisions, so existing and pending assessments tied to them are superseded. The UI also compares the exact source set and revisions before presenting an assessment as current. Reapproval uses the same claim ID, preserving prior snapshots. Existing JSON, CSV and Markdown exports include these claims without a new storage table or migration.

## Assessment findings (v0.34)

`POST /api/missions/{id}/requirements/{requirement_id}/assessment-findings` creates a human-owned `ReviewFinding` with `record_type=assessment_finding`. The service derives the approved claim from the requirement ID, links it with `depends_on` and copies its revision, criterion and conclusion. Matching issue text on the same assessment revision is rejected after trimming and case folding. A responsible person or role is a work assignment only.

`POST /api/missions/{id}/assessment-findings/{finding_id}/actions` applies a single owner decision. Both operations require the current mission revision, a writable mission and no pending proposal. Every change appends a history entry in the same snapshot as the state change. The server supplies the legal actions for display and checks transitions independently on submission. The waiver flag must be true exactly for a waiver. The command excludes calculated and independent review findings.

The trace points to the original assessment revision. Dependency invalidation leaves the finding intact when evidence or assessments change. The UI flags an earlier assessment and hides the link to any replacement. Open and proposed critical issues block approval through the existing baseline gate. Baseline decisions capture finding IDs, states and severities, with full records in the snapshot. No new table or migration is needed. Owner verification of a resolution leaves engineering checks and the original evidence unchanged.

## Requirement coverage (v0.35)

The traceability endpoint and its exports derive coverage from a single current or historical mission snapshot. The report adds a top-level `coverage` object with the active requirement count, counts for each stage, the number of requirements with blocking assessment findings and separate status counts per concept. The UI computes percentages using that common denominator and omits them for an empty report. Filters affect only the visible rows.

Each requirement row carries the structural completeness flag, current plan ID, approved source IDs, current assessment ID and conclusion, blocking finding IDs and the two recorded check states. The CSV includes these fields on each row. A complete trace has no structural warning. Plan and source matching use the same revision checks as assessment creation. The assessment must reference every current source at its exact revision. Multiple sources or unresolved critical findings on one requirement contribute only once to their respective totals.

A candidate pass requires a recorded accepted check for the same requirement, criterion and candidate with a matching valid analysis revision. No tool runs during reporting. A numeric result recorded as unverified because of partial scope remains unverified. Assessment findings stay linked to their original scope after a source changes, so a critical issue can block a requirement with no current assessment. Coverage does not change baseline gates or grant verification credit.
