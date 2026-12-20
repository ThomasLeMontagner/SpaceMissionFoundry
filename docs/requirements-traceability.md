# MVP requirements traceability

Aligned with specification version 0.33. **Implemented** refers to the reference vertical slice, not universal mission support. **Partial** explicitly denotes an incomplete requirement. **Planned** identifies approved requirements prioritized for future implementation, without claiming delivery. **Deferred** is outside this delivered slice. This is not a claim that all Must requirements are met.

Agent collaboration and progress monitoring (section 7.14) now has bounded duty-cycle negotiation and data-system alternatives with optional structured live-provider proposals and an explicitly labeled simulation. The original reference workflow remains scripted with optional rationale refinement. No paid-provider validation or general autonomous mission design is claimed. See `architecture/agent-collaboration.md`, `backend/tests/test_collaboration.py` and `frontend/tests/collaboration.spec.ts`.

Requirement assistance (MF-REQ-018–019) now adds a separate single-requirement workflow with Mission clarification, Systems criterion selection and independent review. It supports simulated or structured live-provider calls, explicit owner answers, usage limits and partial-coverage proposals. Arbitrary requirement derivation and semantic completeness remain outside the delivered scope.

Evidence: `backend/tests/test_workflow.py`, `backend/tests/test_tools.py`, `frontend/src/App.test.tsx`, `frontend/tests/workflow.spec.ts`, versioned scenario exports, source inspection. Execution results are recorded separately in `docs/validation.md`.

| ID | Status | Scope / evidence |
|---|---|---|
| MF-MIS-001 | Implemented | Fixed reference scope confirmation; general extraction and clarification editing incomplete. |
| MF-MIS-002 | Partial | Fixed reference scope confirmation; general extraction and clarification editing incomplete. |
| MF-MIS-003 | Partial | Fixed reference scope confirmation; general extraction and clarification editing incomplete. |
| MF-MIS-004 | Partial | Fixed reference scope confirmation; general extraction and clarification editing incomplete. |
| MF-MIS-005 | Partial | Fixed reference scope confirmation; general extraction and clarification editing incomplete. |
| MF-MIS-006 | Implemented | Fixed reference scope confirmation; general extraction and clarification editing incomplete. |
| MF-MIS-007 | Implemented | Unit-bearing editable calculator inputs preserve original values and compatible units; test_iteration.py tests percent and seconds. |
| MF-MIS-008 | Partial | Fixed reference scope confirmation; general extraction and clarification editing incomplete. |
| MF-MIS-009 | Deferred | Fixed reference scope confirmation; general extraction and clarification editing incomplete. |
| MF-MIS-010 | Implemented | Archive actions in saved-mission list and workspace, archived list and restore action; browser regression. Permanent deletion is not provided. |
| MF-MIS-011 | Implemented | Revision-checked audit events, archived edit guards, preserved baseline/revision exports and resumable pending approvals; test_archive.py. |
| MF-AGT-001 | Implemented | Reference workflow uses scripted roles and optional rationale refinement; separate durable collaboration supports structured duty or data-system alternatives. A bounded background runner executes an explicitly requested round; no general agent negotiation or durable job scheduler. |
| MF-AGT-002 | Implemented | Reference workflow uses scripted roles and optional rationale refinement; separate durable collaboration supports structured duty or data-system alternatives. A bounded background runner executes an explicitly requested round; no general agent negotiation or durable job scheduler. |
| MF-AGT-003 | Partial | Reference workflow uses scripted roles and optional rationale refinement; separate durable collaboration supports structured duty or data-system alternatives. A bounded background runner executes an explicitly requested round; no general agent negotiation or durable job scheduler. |
| MF-AGT-004 | Implemented | Structured proposal validation, stage phase/role/content guards at submission and acceptance, and interface endpoint shape validation; test_workflow_sanity.py. Fully discriminated payload schemas remain deferred. |
| MF-AGT-005 | Implemented | Reference workflow uses scripted roles and optional rationale refinement; separate durable collaboration supports structured duty or data-system alternatives. A bounded background runner executes an explicitly requested round; no general agent negotiation or durable job scheduler. |
| MF-AGT-006 | Partial | Reference workflow uses scripted roles and optional rationale refinement; separate durable collaboration supports structured duty or data-system alternatives. A bounded background runner executes an explicitly requested round; no general agent negotiation or durable job scheduler. |
| MF-AGT-007 | Partial | Reference workflow uses scripted roles and optional rationale refinement; separate durable collaboration supports structured duty or data-system alternatives. A bounded background runner executes an explicitly requested round; no general agent negotiation or durable job scheduler. |
| MF-AGT-008 | Implemented | Reference workflow uses scripted roles and optional rationale refinement; separate durable collaboration supports structured duty or data-system alternatives. A bounded background runner executes an explicitly requested round; no general agent negotiation or durable job scheduler. |
| MF-AGT-009 | Implemented | Reference workflow uses scripted roles and optional rationale refinement; separate durable collaboration supports structured duty or data-system alternatives. A bounded background runner executes an explicitly requested round; no general agent negotiation or durable job scheduler. |
| MF-AGT-010 | Partial | Reference workflow uses scripted roles and optional rationale refinement; separate durable collaboration supports structured duty or data-system alternatives. A bounded background runner executes an explicitly requested round; no general agent negotiation or durable job scheduler. |
| MF-AGT-011 | Partial | Human edit proposals, before/after inspection, acceptance/rejection/challenge; general agent counter-proposals deferred. |
| MF-AGT-012 | Partial | Duty collaboration enforces cumulative estimated cost/token limits, an elapsed-time window and bounded attempts/rounds. Persisted reservations survive retries/recovery/revisions; unknown outcomes remain accounted. Original rationale-only workflow lacks cumulative accounting. |
| MF-AGT-013 | Deferred | Reference workflow uses scripted roles and optional rationale refinement; separate durable collaboration supports structured duty or data-system alternatives. A bounded background runner executes an explicitly requested round; no general agent negotiation or durable job scheduler. |
| MF-AGT-014 | Deferred | Reference workflow uses scripted roles and optional rationale refinement; separate durable collaboration supports structured duty or data-system alternatives. A bounded background runner executes an explicitly requested round; no general agent negotiation or durable job scheduler. |
| MF-AGT-015 | Partial | Reference workflow uses scripted roles and optional rationale refinement; separate durable collaboration supports structured duty or data-system alternatives. A bounded background runner executes an explicitly requested round; no general agent negotiation or durable job scheduler. |
| MF-MDL-001 | Implemented | Common typed entity metadata and selected required payload fields; generic engineering dictionaries remain. |
| MF-MDL-002 | Partial | Common typed entity metadata and selected required payload fields; generic engineering dictionaries remain. |
| MF-MDL-003 | Partial | Common typed entity metadata and selected required payload fields; generic engineering dictionaries remain. |
| MF-MDL-004 | Implemented | Common typed entity metadata and selected required payload fields; generic engineering dictionaries remain. |
| MF-MDL-005 | Implemented | Common typed entity metadata and selected required payload fields; generic engineering dictionaries remain. |
| MF-MDL-006 | Implemented | Common typed entity metadata and selected required payload fields; generic engineering dictionaries remain. |
| MF-MDL-007 | Implemented | Common typed entity metadata and selected required payload fields; generic engineering dictionaries remain. |
| MF-MDL-008 | Implemented | Common typed entity metadata and selected required payload fields; generic engineering dictionaries remain. |
| MF-MDL-009 | Implemented | Transitive invalidation, human impact review and recalculation for engineering replacements including custom component proposals; test_iteration.py and test_workflow_sanity.py. |
| MF-MDL-010 | Deferred | Common typed entity metadata and selected required payload fields; generic engineering dictionaries remain. |
| MF-MDL-011 | Deferred | Common typed entity metadata and selected required payload fields; generic engineering dictionaries remain. |
| MF-REQ-001 | Implemented | Reference requirement hierarchy and approval gates; general linting and coverage evaluator deferred. |
| MF-REQ-002 | Partial | Reviewed parent links, decomposition and explicit requirement-to-function/component allocation, plus criterion-linked verification. Reviewed function-to-component allocation is now included; general satisfaction evidence remains incomplete. |
| MF-REQ-003 | Implemented | Reference requirement hierarchy and approval gates; general linting and coverage evaluator deferred. |
| MF-REQ-004 | Partial | Advisory missing/invalid parent, circular derivation and unsupported objective checks over active accepted/stale records; general objective adequacy and semantic coverage remain incomplete. |
| MF-REQ-005 | Partial | Deterministic selected-word/conjunction warnings, normalized duplicate statements and supported-criterion/scope checks. General ambiguity, solution bias, semantic conflicts and verifiability remain incomplete. |
| MF-REQ-006 | Implemented | Reference requirement hierarchy and approval gates; general linting and coverage evaluator deferred. |
| MF-REQ-007 | Implemented | Reference requirement hierarchy and approval gates; general linting and coverage evaluator deferred. |
| MF-REQ-008 | Implemented | Reference requirement hierarchy and approval gates; general linting and coverage evaluator deferred. |
| MF-REQ-009 | Implemented | Owner-authored creation and reviewed replacement proposals preserve IDs, revision history and baselines. Creation requires parent links and separate approval; criterion assessment remains a separate step. |
| MF-REQ-010 | Partial | Reference requirement hierarchy and approval gates; general linting and coverage evaluator deferred. |
| MF-REQ-011 | Implemented | Typed criterion, closed metric registry, unit conversion and invalid-input tests. |
| MF-REQ-012 | Implemented | Per-candidate VerificationItems link requirements and AnalysisRuns with criterion, actual value and revision provenance. |
| MF-REQ-013 | Implemented | Pass/fail/stale/unverified checks; transitive invalidation and recalculation regression tests. |
| MF-REQ-014 | Implemented | Must-priority failures/stale checks block selection and baseline; outstanding obligations recorded in approval. |
| MF-REQ-015 | Implemented | Reviewed criterion editor, per-candidate evidence navigation, immutable export and criterion-removal tests. |
| MF-REQ-016 | Implemented | Bounded owner-guided readiness, immutable clarification replies, literal deadline suggestions and separately approved criterion proposals; backend/tests/test_formalization.py, frontend/src/RequirementFormalization.test.tsx. General AI derivation remains deferred; bounded AI assistance is tracked separately by MF-REQ-018–019. |
| MF-REQ-017 | Implemented | Exact statement/criterion scope binding, explicit full-coverage confirmation, automatic linking of unanswered current notes, partial numeric passes remain unverified; same evaluator applies to mission alternatives. Legacy unassessed criteria retain prior semantics. |
| MF-REQ-018 | Implemented | Bounded single-requirement Mission questions, Systems sourced-criterion selection and separate reviewer, live or explicitly simulated; backend/tests/test_requirement_collaboration.py and frontend/tests/requirement-agents.spec.ts. General derivation remains incomplete. |
| MF-REQ-019 | Implemented | Persisted exchanges, source snapshot, owner answers, call reservations, leases and explicit retry; reviewer/source gates and atomic partial proposal submission through human approval. Concurrent edits/pause/cancel, unknown outcomes and explicit owner thresholds covered by regression tests. |
| MF-REQ-020 | Implemented | Explicit bounded background progression, exclusive persisted ownership, manual-step exclusion, questions/review stops, pause/cancel fencing, idle/working checkpoint recovery and preserved approval revision. backend/tests/test_requirement_progression.py; frontend unit and browser tests cover manual and automatic controls. No automatic submission, approval, retries or restart scheduler. |
| MF-REQ-021 | Implemented | Bounded 2–5 extractive child statements with exact parent/owner-answer provenance, catalogue-only criteria and explicit unresolved obligations. Live mocked three-role exchange and deterministic delivery-only simulation covered by backend/tests/test_decomposition.py. General synthesis remains incomplete. |
| MF-REQ-022 | Implemented | Exact reviewed child-set validation at submission and approval, inherited priority, derives_from/evidenced_by links, unchanged parent, no child creation on rejection/challenge, candidate recalculation and revision history. Requirements navigation and browser approval flow in frontend/tests/decomposition.spec.ts. No parent verification roll-up. |
| MF-REQ-023 | Implemented | Read-only revision-bound report in domain/requirement_quality.py; graph, wording, duplicate and criterion/scope tests in test_requirement_quality.py. Findings are advisory and do not change verification. |
| MF-REQ-024 | Implemented | RequirementQuality filters findings and navigates requirement readiness; mission/revision isolation, UI filtering and browser navigation tests. No automatic corrections or approvals. |
| MF-REQ-025 | Implemented | RequirementLinks editor submits parent_ids through reviewed design changes; whole-proposal graph validation at submission/acceptance checks types, state and cycles. Backend and browser tests cover unchanged preapproval links, rejection/challenge and accepted hierarchy. |
| MF-REQ-026 | Implemented | Changed links preserve other relations and decomposition provenance, force partial scope and existing dependency invalidation/recalculation; immutable historical revision and scope-bypass tests in test_requirement_links.py. |
| MF-REQ-027 | Implemented | Strict RequirementDraft, UUID IDs, source/rationale/priority/method fields, parent validation and separate manual requirement proposal; backend/tests/test_requirement_creation.py and frontend/tests/requirement-creation.spec.ts. |
| MF-REQ-028 | Implemented | Protocol validation preserves the exact unverified draft shape; approval clears selection and requests recalculation. Tests cover rejection/challenge, parent revalidation, stale/pending/archive/baseline guards, fresh unverified checks and immutable baseline exports. |
| MF-REQ-029 | Implemented | EditChanges.allocation_ids uses reviewed design-change proposals and acceptance-time kind/state validation. test_requirement_allocation.py covers add/remove, rejection/challenge, invalid targets, preserved parents/provenance and immutable baselines. |
| MF-REQ-030 | Implemented | RequirementAllocation shows assignment comparison and target-to-requirement navigation; quality report flags absent/invalid/stale links. Scope reset and transitive invalidation/recalculation retain unverified status; UI/unit/browser coverage. Shared records do not imply candidate-specific allocation. |
| MF-REQ-031 | Implemented | domain/traceability.py uses iterative cycle-safe traversal and explicit active edges. Tests cover shared ancestors, long chains, invalid/inactive/stale records, legacy declarations and no inherited allocations. |
| MF-REQ-032 | Implemented | Traceability tab filters/searches, navigates object inspection and pins JSON/CSV downloads to the displayed revision. Tests cover mission-response isolation, exact export provenance, CSV quoting/formula escaping and unchanged current/historical/baseline snapshots. |
| MF-REQ-033 | Implemented | `verification_planning.py` validates one owner proposal against the accepted requirement revision at submission and approval. `test_verification_planning.py` covers creation, replacement, rejection, challenge, invalid fields, stale revisions and immutable history. |
| MF-REQ-034 | Implemented | `VerificationPlanning.tsx` separates planning status from recorded candidate checks. Unit and browser tests cover filters, proposal review and reload. Backend tests cover invalidation, recalculation, restoration, unchanged selection and check results, outstanding obligations and baseline exports. |




| MF-ARC-001 | Partial | Reference functional/physical records and interface drilldown; no general compatibility engine. |
| MF-ARC-002 | Partial | Separate Function/Component records with reviewed explicit allocation links and legacy adoption. General multi-level and candidate-specific architectural modeling remains incomplete. |
| MF-ARC-003 | Partial | Reference functional/physical records and interface drilldown; no general compatibility engine. |
| MF-ARC-004 | Partial | Advisory unallocated function, invalid/stale component target and component-without-function diagnostics. Structural links do not establish complete justification or semantic adequacy. |
| MF-ARC-005 | Partial | Declared point-to-point data contracts check endpoint identity/roles, protocol-name equality and peak-rate capacity. Electrical, timing, packet-format, mechanical, thermal and power checks remain deferred. |
| MF-ARC-006 | Implemented | Reference functional/physical records and interface drilldown; no general compatibility engine. |
| MF-ARC-007 | Implemented | Reference functional/physical records and interface drilldown; no general compatibility engine. |
| MF-ARC-008 | Partial | Reference functional/physical records and interface drilldown; no general compatibility engine. |
| MF-ARC-009 | Deferred | Reference functional/physical records and interface drilldown; no general compatibility engine. |
| MF-ARC-010 | Implemented | DataContract schema and reviewed Interface edits; optional protocol/rate declarations and unit validation. |
| MF-ARC-011 | Implemented | services/interface_checks.py records checks, reasons, source and endpoint evidence; test_interface_checks.py covers comparisons, unknowns, missing endpoints and stale states. |
| MF-ARC-012 | Implemented | Human edit authority, dependency invalidation, fresh selection/baseline guards, baseline outstanding_interfaces and immutable-export regression. |
| MF-ARC-013 | Implemented | InterfaceChecks view and DesignEditor contract fields; stale hiding unit test and interfaces.spec.ts review/correction browser workflow. Explicit scoped limitations remain visible. |
| MF-ARC-014 | Implemented | Function allocation domain validation, restricted owner edits and reviewed legacy conversion; test_function_allocation.py covers add/remove, authority, invalid/inactive targets, rejection/challenge and immutable history/baselines. |
| MF-ARC-015 | Implemented | FunctionAllocation panel provides findings, target inspection and incoming-function navigation. Function replacement invalidates dependent evidence and resets affected requirement scope; backend/UI/browser tests cover recalculation without implied verification. |
| MF-ANL-001 | Implemented | Tested resource budgets and circular orbit; sampled point coverage/station access added. Full regional coverage, operational latency and lifetime remain unverified. |
| MF-ANL-002 | Implemented | Versioned executions record accepted inputs/units, source revision, elapsed time, outputs and failures; test_iteration.py. |
| MF-ANL-003 | Implemented | Tested resource budgets and circular orbit; sampled point coverage/station access added. Full regional coverage, operational latency and lifetime remain unverified. |
| MF-ANL-004 | Implemented | Tested resource budgets and circular orbit; sampled point coverage/station access added. Full regional coverage, operational latency and lifetime remain unverified. |
| MF-ANL-005 | Implemented | Tested resource budgets and circular orbit; sampled point coverage/station access added. Full regional coverage, operational latency and lifetime remain unverified. |
| MF-ANL-006 | Partial | Tested resource budgets and circular orbit; sampled point coverage/station access added. Full regional coverage, operational latency and lifetime remain unverified. |
| MF-ANL-007 | Implemented | Tested resource budgets and circular orbit; sampled point coverage/station access added. Full regional coverage, operational latency and lifetime remain unverified. |
| MF-ANL-008 | Implemented | Tested resource budgets and circular orbit; sampled point coverage/station access added. Full regional coverage, operational latency and lifetime remain unverified. |
| MF-ANL-009 | Deferred | Tested resource budgets and circular orbit; sampled point coverage/station access added. Full regional coverage, operational latency and lifetime remain unverified. |
| MF-ANL-010 | Partial | One-parameter delivery sensitivity for storage, link rate and processing delays; other parameters, coupled sweeps and uncertainty analysis remain deferred. test_sensitivity.py and sensitivity.spec.ts. |
| MF-ANL-011 | Partial | Tested resource budgets and circular orbit; sampled point coverage/station access added. Full regional coverage, operational latency and lifetime remain unverified. |
| MF-ANL-012 | Partial | Tested resource budgets and circular orbit; sampled point coverage/station access added. Full regional coverage, operational latency and lifetime remain unverified. |
| MF-ANL-013 | Implemented | Validated geometry and named point/station inputs, bounded circular propagation and analytic reference tests. |
| MF-ANL-014 | Implemented | Sampled observation/visibility windows, finite-horizon gaps, repeated-window revisit and union network contact; test_access.py. |
| MF-ANL-015 | Implemented | Explicit sampling/censoring/model limits; latency remains unverified and approved link-contact assumptions remain unchanged. |
| MF-ANL-016 | Implemented | Ground-track/window view, approved legacy initialization, stale/failure hiding, evidence and immutable-baseline tests. |
| MF-ANL-017 | Implemented | engineering_tools/delivery.py; analytical fragmented-contact, FIFO, storage overflow, RF gate and delay tests in test_delivery.py. |
| MF-ANL-018 | Implemented | Recorded per-product events, pending/dropped totals, queue trace, conservation tests and explicit model limits; docs/architecture/delivery-analysis.md. |
| MF-ANL-019 | Implemented | Explicit delivery.maximum_latency criterion; per-product deadline evaluation and selection/baseline guards. Missing or censored evidence never produces a full-workload pass. Operational validation remains outstanding. |
| MF-ANL-020 | Implemented | DeliveryView.tsx, legacy initialization approval, transitive evidence invalidation and regression tests; immutable baseline storage retained. |
| MF-ANL-021 | Implemented | services/sensitivity.py validates units, distinct values and 2–15 trials; stale source/revision guards and bounded product cases. |
| MF-ANL-022 | Implemented | Each reference/trial reruns data, RF and delivery tools; tests demonstrate storage overflow, incomplete delivery and higher-rate RF failure. |
| MF-ANL-023 | Implemented | Read-only study API; baseline export and mission remain identical after studies. Approved criteria are compared without writing verification objects. |
| MF-ANL-024 | Implemented | SensitivityView comparison table and JSON export; keyed mission/revision view, setting invalidation, error handling, unit and browser regressions. |
| MF-ANL-025 | Implemented | Separate mission-scoped StudyRow, server-recomputed save endpoint, stale/archive guards and rejection of supplied result payloads; test_saved_studies.py. |
| MF-ANL-026 | Implemented | Alembic 0002, ORM update/delete guards, database triggers, source/baseline preservation and independent store reload tests. SQLite migration exercised; PostgreSQL migration requires environment validation. |
| MF-ANL-027 | Implemented | SavedStudies library, historical labels, setting/source comparison warning, recorded unknowns, JSON export, delayed-response unit tests and reload/comparison browser workflow. |
| MF-ANL-028 | Implemented | Mission-scoped saved-trial proposal endpoint, server-resolved single input and existing revision/pending/archive/baseline guards; test_trial_proposals.py. |
| MF-ANL-029 | Implemented | Current source/input equality guards, reopened-baseline eligibility, semantic quantity no-op rejection and recorded Proposal.source_study; changed-design regression. |
| MF-ANL-030 | Implemented | Trial preview and rationale, normal human proposal acceptance/rejection, dependent-result staleness and fresh calculations; browser regression plus immutable saved-study/baseline assertions. |
| MF-EVD-001 | Partial | Model classifications distinguish tool results, assumptions and unknowns. Manual source records retain Unknown classification. General claim coverage remains incomplete. |
| MF-EVD-002 | Partial | Assessment claims link to every current source, exact revision and locator. Generic claim-to-source authoring remains incomplete. |
| MF-EVD-003 | Implemented | Recorded tool results link to the corresponding analysis run through typed relations. |
| MF-EVD-004 | Implemented | Assumption records require rationale, impact, confidence and a validation plan alongside the owner. |
| MF-EVD-005 | Partial | Conflicting findings persist and mark the criterion assessment claim disputed. General claim disputes and semantic contradiction detection remain open. |
| MF-EVD-006 | Implemented | The reference workflow records missing verification evidence as outstanding. Owner-entered source records cannot satisfy a sourced-fact check. |
| MF-EVD-007 | Partial | Approved evidence additions, requirement and plan changes invalidate affected assessment claims. General source revision and downstream decision reassessment remain open. |
| MF-EVD-008 | Partial | Source text is displayed as inert text. It cannot grant fact authority or execute instructions. General document ingestion remains outside this workflow. |
| MF-EVD-009 | Implemented | `verification_evidence.py` and `test_verification_evidence.py` cover source validation, approval, rejection, challenge, revision binding, duplicate rejection and authority boundaries. |
| MF-EVD-010 | Implemented | Verification planning filters and evidence records separate current conflicts from earlier sources. Browser, unit and API tests cover persistence, restoration, unchanged results, selection, obligations and baseline exports. |
| MF-EVD-011 | Implemented | `verification_assessment.py` derives one conclusion over all current sources. `test_verification_assessment.py` checks the decision rules, source and revision binding, invalid requests, rejection, challenge, revisions and owner authority. |
| MF-EVD-012 | Implemented | `VerificationAssessment.tsx` and planning filters show outstanding, disputed and superseded assessments. Unit, browser and API tests cover source inspection, reapproval, restoration, immutable history, baseline exports and unchanged checks and selection. |
| MF-TRD-001 | Partial | Editable weights and deterministic totals over explicit estimated scores; no automatic sensitivity sweep. |
| MF-TRD-002 | Implemented | Editable weights and deterministic totals over explicit estimated scores; no automatic sensitivity sweep. |
| MF-TRD-003 | Partial | Editable weights and deterministic totals over explicit estimated scores; no automatic sensitivity sweep. |
| MF-TRD-004 | Implemented | Editable weights and deterministic totals over explicit estimated scores; no automatic sensitivity sweep. |
| MF-TRD-005 | Partial | Editable weights and deterministic totals over explicit estimated scores; no automatic sensitivity sweep. |
| MF-TRD-006 | Implemented | Editable weights and deterministic totals over explicit estimated scores; no automatic sensitivity sweep. |
| MF-TRD-007 | Implemented | Input/design changes stale dependent selection decisions and force recalculation and reselection. API and UI block selection with pending proposals; test_workflow_sanity.py and interfaces.spec.ts. |
| MF-TRD-008 | Deferred | Editable weights and deterministic totals over explicit estimated scores; no automatic sensitivity sweep. |
| MF-REV-001 | Implemented | One concept review with seeded defect and verified evidence correction; no broad finding lifecycle editor. |
| MF-REV-002 | Partial | One concept review with seeded defect and verified evidence correction; no broad finding lifecycle editor. |
| MF-REV-003 | Implemented | One concept review with seeded defect and verified evidence correction; no broad finding lifecycle editor. |
| MF-REV-004 | Implemented | One concept review with seeded defect and verified evidence correction; no broad finding lifecycle editor. |
| MF-REV-005 | Partial | One concept review with seeded defect and verified evidence correction; no broad finding lifecycle editor. |
| MF-REV-006 | Partial | One concept review with seeded defect and verified evidence correction; no broad finding lifecycle editor. |
| MF-REV-007 | Partial | One concept review with seeded defect and verified evidence correction; no broad finding lifecycle editor. |
| MF-REV-008 | Implemented | One concept review with seeded defect and verified evidence correction; no broad finding lifecycle editor. |
| MF-CFG-001 | Implemented | Immutable snapshots, new-revision restore and object comparison; no branch merging. |
| MF-CFG-002 | Implemented | Immutable snapshots, new-revision restore and object comparison; no branch merging. |
| MF-CFG-003 | Implemented | Immutable snapshots, new-revision restore and object comparison; no branch merging. |
| MF-CFG-004 | Implemented | Revision replay comparison plus dedicated comparison of two immutable baselines, including directional field changes. |
| MF-CFG-005 | Implemented | Immutable snapshots, new-revision restore and object comparison; no branch merging. |
| MF-CFG-006 | Implemented | Immutable snapshots, new-revision restore and object comparison; no branch merging. |
| MF-CFG-007 | Implemented | Baseline selectors, directional object/field comparison, type and text filters; browser and unit regressions. |
| MF-CFG-008 | Implemented | Read-only snapshot exports, explicit audit metadata toggle, missing/null and identity tests, stale-request isolation, immutable-export browser checks. |
| MF-UI-001 | Partial | Workbench and object inspector; browser-tested primary flow; no formal accessibility certification. |
| MF-UI-002 | Partial | Workbench and object inspector; browser-tested primary flow; no formal accessibility certification. |
| MF-UI-003 | Partial | Workbench and object inspector; browser-tested primary flow; no formal accessibility certification. |
| MF-UI-004 | Implemented | Workbench and object inspector; browser-tested primary flow; no formal accessibility certification. |
| MF-UI-005 | Implemented | Workbench and object inspector; browser-tested primary flow; no formal accessibility certification. |
| MF-UI-006 | Implemented | Workbench and object inspector; browser-tested primary flow; no formal accessibility certification. |
| MF-UI-007 | Implemented | Workbench and object inspector; browser-tested primary flow; no formal accessibility certification. |
| MF-UI-008 | Implemented | Workbench and object inspector; browser-tested primary flow; no formal accessibility certification. |
| MF-UI-009 | Partial | Workbench and object inspector; browser-tested primary flow; no formal accessibility certification. |
| MF-UI-010 | Implemented | Workbench and object inspector; browser-tested primary flow; no formal accessibility certification. |
| MF-UI-011 | Implemented | Workbench and object inspector; browser-tested primary flow; no formal accessibility certification. |
| MF-UI-012 | Partial | Workbench and object inspector; browser-tested primary flow; no formal accessibility certification. |
| MF-UI-013 | Partial | Workbench and object inspector; browser-tested primary flow; no formal accessibility certification. |
| MF-UI-014 | Deferred | Workbench and object inspector; browser-tested primary flow; no formal accessibility certification. |
| MF-COL-001 | Partial | Five task cards with statuses and source revision; limited to Payload/tools/Bus & Ground/Systems duty negotiation and bounded data alternatives. |
| MF-COL-002 | Partial | Durable UUID events for bounded task starts, results, failures and approval decisions; bounded background execution start/stop events; no durable scheduler or general objection lifecycle. |
| MF-COL-003 | Partial | Run-scoped tasks, sender/recipient, affected input, purpose and preceding-event links; generalized exchange threads remain future work. |
| MF-COL-004 | Partial | SSE-refreshed timeline with agent/task/type filters and object-ID text search for this slice. |
| MF-COL-005 | Partial | Concise summaries, expandable proposal/tool evidence and object inspection; broader source/assumption navigation incomplete. |
| MF-COL-006 | Partial | Explicit simulation/live labels, real deterministic calculations and human-gated design proposals; HTTP live contract mock-tested only. |
| MF-COL-007 | Partial | Recorded failing Payload budget and revised Bus proposal; failed revised checks block submission. Infeasible owner minimums block submission and can receive further clarification. Bounded duty/compression/storage alternatives now have per-option comparison and Systems selection; general architecture alternatives/objections remain future work. |
| MF-COL-008 | Partial | Ordered task dependencies and actionable failure/stale/blocker messages; no generalized dependency solver. |
| MF-COL-009 | Partial | Pause, cancel, challenge/accept/reject, bounded clarification/revision rounds and explicit Run until review. Automatic execution stops at human review or failure, never auto-approves, and cannot bypass pause through a quick resume. Feedback and prior responses reach both discipline agents; optional minimum duty is checked before submission. Old proposals are superseded, accepted inputs remain unchanged until fresh approval. Broad task replanning remains deferred. |
| MF-COL-010 | Partial | Events persist in revision snapshots and survive browser refresh without duplicates; existing replay exposes historical records, dedicated timeline playback deferred. |
| MF-COL-011 | Partial | Source fingerprint and revision guards discard outdated responses and preserve concurrent cancellation/edits; automatic replanning deferred. |
| MF-COL-012 | Partial | RunBudget shows run/agent/task accounted and reported tokens, estimated/reserved EUR, attempts and recorded durations with unknown labels. Billing reconciliation and accounting beyond bounded collaboration remain deferred. |
| MF-COL-013 | Partial | Interactive recorded-exchange graph with event counts, current attention, keyboard navigation and role/connection timeline filters. Normalizes historical tool task recipients; live updates retain the selected exchange filter. Graph and browser regressions cover evidence navigation. General dependency and unresolved-disagreement modeling remain deferred. |
| MF-COL-014 | Implemented | Separate SystemsReview contract and model call for bounded duty proposals; context and typed findings recorded in AgentRun events and displayed with evidence. Rules-based simulation explicitly labeled. Mock HTTP tests prove the third call reviews actual proposal/tool values. |
| MF-COL-015 | Implemented | Mandatory deterministic gates precede review; invalid/blocked reviews cannot submit. Tests cover submit/revise/clarify, malformed findings, stale/pause/cancel interruptions, unchanged accepted inputs and prior-review handoff. Browser/unit tests cover human approval, evidence display, feedback reuse and legacy labeling. |
| MF-COL-016 | Implemented | execution_recovery.py and test_execution_recovery.py cover reopened stores, completed-evidence preservation, expired claims, attempt fencing, immutable snapshots, source/authority/attempt guards and legacy timestamps. Playwright resumes a persisted interrupted checkpoint through review without changing accepted inputs. |
| MF-COL-017 | Implemented | RecoveryControls polls read-only status and requires explicit acknowledgement for unknown live outcomes. Strict recovery API records the choice without executing tools/providers. Backend and UI tests cover confirmation, no-call recovery, stale/blocked controls and lease expiry. |
| MF-COL-018 | Implemented | run_budget.py and test_run_budget.py cover admission, cumulative reported usage, uncertain reservations, reopened-store recovery, deadlines, overruns and unchanged design inputs. Automatic runner stops at budget_blocked; browser coverage tests deadline gating and cancellation. |
| MF-COL-019 | Implemented | RunBudget unit/browser tests cover totals, per-task rows, unknown usage, low allowance warnings and elapsed window. Ledger remains across revision rounds; legacy/configuration guards fail closed. Mock HTTP review tests verify actual reported-token accounting. |
| MF-COL-020 | Implemented | data_alternatives.py validates owner bounds, distinct strict options and per-option data/link calculations. DataAlternatives compares source inputs and both proposal sets. Backend and UI tests cover bounds, invalid options, units and unevaluated results; browser coverage follows comparison through approval. |
| MF-COL-021 | Implemented | Separate Selection review permits only passing Bus options; mocked HTTP tests cover valid and ineligible selection, revise/clarify and no-call infeasibility. Tests cover unchanged inputs before approval, three-field acceptance, revision history, recovery and pause/cancel/stale responses. Existing execution and budget guards are reused; scientific/hardware limits remain explicit. |
| MF-COL-022 | Implemented | impact_checks.py validates explicit coefficients/basis and derives incremental mass, average and eclipse power against accepted inputs. Existing calculators evaluate every option. test_impact_checks.py covers units, workload, no savings credits, missing assumptions and failed mass/power gates with no review call/reservation. Mock HTTP tests supply four-budget evidence to independent Systems review. |
| MF-COL-023 | Implemented | DataAlternatives shows assumptions, margins and blockers. Atomic proposals persist the exact evaluated data/mass/power inputs; backend tests recalculate from accepted values. Recovery, clarification and stale mass-source tests preserve guards. UI tests and impacts.spec.ts cover assumptions, missing evidence and approval of coupled inputs. Hardware validation remains outside scope. |
| MF-COL-024 | Implemented | alternative_requirements.py reuses the closed requirement evaluator on isolated fresh analysis entities. Access/orbit evidence is shared per stage; delivery uses each option's proposed inputs and fresh RF output. Tests cover preserved accepted evidence, source revisions, finite-horizon deadline outcomes and approval requiring recalculation. |
| MF-COL-025 | Implemented | Optional strict mission gate blocks missing criteria/inputs, failed mandatory criteria and unknown evidence; no eligible option reaches Systems submission. Tests cover workload bounds, changed requirements, recovery, independent mocked live context and browser blocking with visible unverified results. DataAlternatives labels unchecked historical runs and distinguishes proposed evidence. General mission feasibility remains unverified. |
| MF-IO-001 | Implemented | Baseline JSON/Markdown/CSV export; general import deferred. |
| MF-IO-002 | Implemented | Baseline JSON/Markdown/CSV export; general import deferred. |
| MF-IO-003 | Implemented | Baseline JSON/Markdown/CSV export; general import deferred. |
| MF-IO-004 | Implemented | Baseline JSON/Markdown/CSV export; general import deferred. |
| MF-IO-005 | Deferred | Baseline JSON/Markdown/CSV export; general import deferred. |
| MF-IO-006 | Implemented | Baseline JSON/Markdown/CSV export; general import deferred. |
| MF-IO-007 | Deferred | Baseline JSON/Markdown/CSV export; general import deferred. |
| MF-EVL-001 | Implemented | Versioned deterministic scenario and full replay; aggregate quality/cost metrics incomplete. |
| MF-EVL-002 | Implemented | Versioned deterministic scenario and full replay; aggregate quality/cost metrics incomplete. |
| MF-EVL-003 | Implemented | Versioned deterministic scenario and full replay; aggregate quality/cost metrics incomplete. |
| MF-EVL-004 | Partial | Versioned deterministic scenario and full replay; aggregate quality/cost metrics incomplete. |
| MF-EVL-005 | Implemented | Versioned deterministic scenario and full replay; aggregate quality/cost metrics incomplete. |
| MF-EVL-006 | Deferred | Versioned deterministic scenario and full replay; aggregate quality/cost metrics incomplete. |
| MF-EVL-007 | Partial | Versioned deterministic scenario and full replay; aggregate quality/cost metrics incomplete. |
| MF-NFR-REL-001 | Implemented | See architecture and README limitations; local single-owner reference workflow only. |
| MF-NFR-REL-002 | Implemented | See architecture and README limitations; local single-owner reference workflow only. |
| MF-NFR-REL-003 | Partial | See architecture and README limitations; local single-owner reference workflow only. |
| MF-NFR-REL-004 | Partial | Duty collaboration has persisted task/execution leases, atomic checkpoints and explicit recovery retaining completed evidence. Restarted-store, late-response, unknown-live-outcome, revision/source/authority guards and browser recovery tests cover this slice. Automatic scheduling and generalized workflow recovery remain deferred. |
| MF-NFR-REL-005 | Implemented | SQLite WAL and bounded busy timeout, atomic revision writes, BEGIN IMMEDIATE saved-study validation, and HTTP 503 contention response; test_sqlite_concurrency.py covers overlapping readers/writers, stale writes, archive/edit races, rollback and retry. |
| MF-NFR-AUD-001 | Implemented | See architecture and README limitations; local single-owner reference workflow only. |
| MF-NFR-AUD-002 | Implemented | See architecture and README limitations; local single-owner reference workflow only. |
| MF-NFR-AUD-003 | Implemented | See architecture and README limitations; local single-owner reference workflow only. |
| MF-NFR-AUD-004 | Partial | See architecture and README limitations; local single-owner reference workflow only. |
| MF-NFR-PER-001 | Deferred | See architecture and README limitations; local single-owner reference workflow only. |
| MF-NFR-PER-002 | Partial | See architecture and README limitations; local single-owner reference workflow only. |
| MF-NFR-PER-003 | Partial | See architecture and README limitations; local single-owner reference workflow only. |
| MF-NFR-PER-004 | Partial | See architecture and README limitations; local single-owner reference workflow only. |
| MF-NFR-SEC-001 | Partial | See architecture and README limitations; local single-owner reference workflow only. |
| MF-NFR-SEC-002 | Partial | See architecture and README limitations; local single-owner reference workflow only. |
| MF-NFR-SEC-003 | Partial | See architecture and README limitations; local single-owner reference workflow only. |
| MF-NFR-SEC-004 | Partial | See architecture and README limitations; local single-owner reference workflow only. |
| MF-NFR-SEC-005 | Partial | See architecture and README limitations; local single-owner reference workflow only. |
| MF-NFR-SEC-006 | Partial | See architecture and README limitations; local single-owner reference workflow only. |
| MF-NFR-UX-001 | Implemented | See architecture and README limitations; local single-owner reference workflow only. |
| MF-NFR-UX-002 | Implemented | See architecture and README limitations; local single-owner reference workflow only. |
| MF-NFR-UX-003 | Implemented | See architecture and README limitations; local single-owner reference workflow only. |
| MF-NFR-UX-004 | Implemented | See architecture and README limitations; local single-owner reference workflow only. |
| MF-NFR-MNT-001 | Partial | See architecture and README limitations; local single-owner reference workflow only. |
| MF-NFR-MNT-002 | Partial | See architecture and README limitations; local single-owner reference workflow only. |
| MF-NFR-MNT-003 | Implemented | See architecture and README limitations; local single-owner reference workflow only. |
| MF-NFR-MNT-004 | Partial | See architecture and README limitations; local single-owner reference workflow only. |
| MF-NFR-OBS-001 | Partial | See architecture and README limitations; local single-owner reference workflow only. |
| MF-NFR-OBS-002 | Partial | Duty-run ledger and usage table display attempts, known task time, reported tokens and conservative estimated/reserved cost. Unknown outcomes are retained; broader workflow observability remains incomplete. |
| MF-NFR-OBS-003 | Partial | Owner-configurable duty-run limits, 80% token/cost warning and reservation admission before each call. Fixed round/attempt limits remain; general configurable iteration warnings are deferred. |
| MF-NFR-OBS-004 | Partial | See architecture and README limitations; local single-owner reference workflow only. |
