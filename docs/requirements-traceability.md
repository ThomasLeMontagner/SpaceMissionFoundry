# Requirements traceability

This matrix covers all 240 requirements in [Mission Foundry v0.36](../mission-foundry-requirements.md). It describes the local wildfire CubeSat workflow, including revision-specific requirement coverage and draft interface control documents. See the [validation record](validation.md) for executed tests and their limits.

- **Implemented** means the reference workflow supports the stated behavior.
- **Partial** means part of the requirement is available. The row identifies the remaining gap.
- **Deferred** means the requested capability is outside the current implementation.

Each requirement counts once, regardless of priority or effort. Evidence links point to implementation, tests or documented scope. Tests of live-provider adapters use mocked responses.

## Coverage by section

| Specification section | Implemented | Partial | Deferred | Total |
| --- | ---: | ---: | ---: | ---: |
| [7.1 Mission definition](#71-mission-definition) | 6 | 4 | 1 | 11 |
| [7.2 Agent definition and orchestration](#72-agent-definition-and-orchestration) | 6 | 7 | 2 | 15 |
| [7.3 Shared engineering model](#73-shared-engineering-model) | 7 | 2 | 2 | 11 |
| [7.4 Requirements engineering](#74-requirements-engineering) | 34 | 2 | 0 | 36 |
| [7.5 Architecture and interfaces](#75-architecture-and-interfaces) | 10 | 5 | 0 | 15 |
| [7.6 Engineering analyses and budgets](#76-engineering-analyses-and-budgets) | 25 | 4 | 1 | 30 |
| [7.7 Evidence, assumptions, and claims](#77-evidence-assumptions-and-claims) | 6 | 6 | 0 | 12 |
| [7.8 Trade studies and decisions](#78-trade-studies-and-decisions) | 3 | 4 | 1 | 8 |
| [7.9 Conflict management and design reviews](#79-conflict-management-and-design-reviews) | 5 | 5 | 0 | 10 |
| [7.10 Baselines and configuration management](#710-baselines-and-configuration-management) | 6 | 2 | 0 | 8 |
| [7.11 User interface](#711-user-interface) | 6 | 7 | 1 | 14 |
| [7.12 Reports, import, and export](#712-reports-import-and-export) | 5 | 0 | 2 | 7 |
| [7.13 Replay and evaluation](#713-replay-and-evaluation) | 4 | 2 | 1 | 7 |
| [7.14 Agent collaboration and progress monitoring](#714-agent-collaboration-and-progress-monitoring) | 12 | 13 | 0 | 25 |
| [8.1 Reliability and data integrity](#81-reliability-and-data-integrity) | 3 | 2 | 0 | 5 |
| [8.2 Auditability and reproducibility](#82-auditability-and-reproducibility) | 2 | 2 | 0 | 4 |
| [8.3 Performance and scalability](#83-performance-and-scalability) | 1 | 2 | 1 | 4 |
| [8.4 Security and permissions](#84-security-and-permissions) | 1 | 5 | 0 | 6 |
| [8.5 Explainability and usability](#85-explainability-and-usability) | 3 | 1 | 0 | 4 |
| [8.6 Maintainability and extensibility](#86-maintainability-and-extensibility) | 1 | 3 | 0 | 4 |
| [8.7 Observability and cost control](#87-observability-and-cost-control) | 0 | 4 | 0 | 4 |
| **Total** | **146** | **82** | **12** | **240** |

## 7.1 Mission definition

| ID | Status | Scope and limitations | Evidence |
| --- | --- | --- | --- |
| MF-MIS-001 | Implemented | The owner creates a named mission from free text. The original brief is retained. | [Service](../backend/app/services/brief.py) · [Browser](../frontend/tests/workflow.spec.ts) |
| MF-MIS-002 | Implemented | The mission and brief records include all requested fields. The wildfire extractor supplies defaults and explicitly marks unknowns. | [Brief](../backend/app/services/brief.py) · [Workflow](../backend/app/services/workflow.py) |
| MF-MIS-003 | Partial | Reference constraints are extracted. Preferences remain a placeholder and optimization goals are not parsed. | [Service](../backend/app/services/brief.py) |
| MF-MIS-004 | Partial | Patterns flag missing reference inputs. There is no general check for ambiguity, conflicts or verifiability in arbitrary briefs. | [Service](../backend/app/services/brief.py) · [Tests](../backend/tests/test_tools.py) |
| MF-MIS-005 | Partial | The brief offers fixed questions. Interactive clarification starts from an accepted requirement. | [Service](../backend/app/services/brief.py) · [Tests](../backend/tests/test_requirement_collaboration.py) |
| MF-MIS-006 | Implemented | The owner can approve explicit sizing assumptions with a rationale, impact, confidence and validation plan. | [Scenario](../backend/app/orchestration/scenario.py) · [Browser](../frontend/tests/workflow.spec.ts) |
| MF-MIS-007 | Implemented | The extractor retains matched text. Editable quantities retain the supplied value and unit through conversion. | [Calculators tests](../backend/tests/test_tools.py) · [Iteration tests](../backend/tests/test_iteration.py) |
| MF-MIS-008 | Partial | The prefilled wildfire CubeSat is reusable. There is no template library or template editor. | [Scenario](../backend/app/orchestration/scenario.py) |
| MF-MIS-009 | Deferred | Additional lunar, planetary, communications and other mission templates are outside the current scenario. | [Scope](../README.md) |
| MF-MIS-010 | Implemented | Owners can archive, list and restore missions without deleting their history. | [Browser](../frontend/tests/archive.spec.ts) |
| MF-MIS-011 | Implemented | Revision checks and audit events protect archive changes. Archived missions retain readable exports and block design edits. | [Tests](../backend/tests/test_archive.py) |

## 7.2 Agent definition and orchestration

| ID | Status | Scope and limitations | Evidence |
| --- | --- | --- | --- |
| MF-AGT-001 | Implemented | Six role definitions record objectives, authority, restrictions, inputs, output schema, tools and prompt version. | [Roles](../backend/app/agents/definitions.py) |
| MF-AGT-002 | Implemented | Phase gates and ordered task dependencies determine which role runs next. | [Service](../backend/app/services/workflow.py) · [Tests](../backend/tests/test_collaboration_execution.py) |
| MF-AGT-003 | Partial | Collaboration uses selected source inputs and evidence. The reference rationale adapter receives a summary and object IDs. | [Service](../backend/app/services/workflow.py) · [Tests](../backend/tests/test_systems_review.py) |
| MF-AGT-004 | Implemented | Typed proposals are checked for stage, role and operation contents at submission and acceptance. Some entity payloads remain generic. | [Model](../backend/app/domain/protocol.py) · [Tests](../backend/tests/test_workflow_sanity.py) |
| MF-AGT-005 | Implemented | Invalid references, unauthorized changes and malformed stage proposals are rejected before acceptance. | [Workflow tests](../backend/tests/test_workflow.py) · [Validation tests](../backend/tests/test_workflow_sanity.py) |
| MF-AGT-006 | Partial | Runs record revision, references and results. The reference workflow records a provider name and lacks complete per-call metadata. | [Workflow](../backend/app/services/workflow.py) · [Run limits](../backend/app/services/run_budget.py) |
| MF-AGT-007 | Partial | Bounded tasks support revisions, review recommendations and clarification. There is no general peer proposal protocol. | [Collaboration tests](../backend/tests/test_collaboration.py) · [Clarification tests](../backend/tests/test_requirement_collaboration.py) |
| MF-AGT-008 | Implemented | Review cannot submit design edits. Separate review and owner decisions gate the supported workflows. | [Model](../backend/app/domain/protocol.py) · [Tests](../backend/tests/test_systems_review.py) |
| MF-AGT-009 | Implemented | Systems reviews eligible configurations. The reference trade retains Payload dissent alongside the owner decision. | [Service](../backend/app/services/workflow.py) · [Tests](../backend/tests/test_data_alternatives.py) |
| MF-AGT-010 | Partial | Owners can pause, resume or cancel future work. They cannot freely redirect an executing task. | [Execution tests](../backend/tests/test_collaboration_execution.py) · [Progression tests](../backend/tests/test_requirement_progression.py) |
| MF-AGT-011 | Partial | Owners can accept, reject, challenge and request bounded revisions. Editing an accepted object creates another proposal. | [Browser](../frontend/tests/collaboration.spec.ts) · [Tests](../backend/tests/test_iteration.py) |
| MF-AGT-012 | Partial | Bounded runs enforce allowances and attempt limits. The reference rationale workflow lacks cumulative cost and token accounting. | [Run limits tests](../backend/tests/test_run_budget.py) · [Progression tests](../backend/tests/test_requirement_progression.py) |
| MF-AGT-013 | Deferred | Attempt limits stop work. The runner lacks cycle detection and deadlock escalation. | [Scope](../README.md) |
| MF-AGT-014 | Deferred | Collaboration runs ordered tasks. There is no parallel design branch merge. | [Design](architecture/agent-collaboration.md) |
| MF-AGT-015 | Partial | A mock and one OpenAI-compatible adapter are available. Other provider protocols have no dedicated adapter. | [Adapter](../backend/app/agents/providers.py) · [Tests](../backend/tests/test_provider.py) |

## 7.3 Shared engineering model

| ID | Status | Scope and limitations | Evidence |
| --- | --- | --- | --- |
| MF-MDL-001 | Implemented | Each mission has one authoritative current snapshot and an ordered revision history. | [Storage](../backend/app/persistence/store.py) |
| MF-MDL-002 | Partial | The model covers the reference objects, including verification plans and findings. It lacks a separate logical element type. | [Model](../backend/app/domain/models.py) |
| MF-MDL-003 | Partial | Entities have common metadata. Embedded records such as relationships lack independent identity and lifecycle metadata. | [Model](../backend/app/domain/models.py) |
| MF-MDL-004 | Implemented | The relations endpoint and object inspector expose typed incoming and outgoing links. | [API](../backend/app/api/main.py) · [UI](../frontend/src/App.tsx) |
| MF-MDL-005 | Implemented | The current snapshot, revision and audit event commit atomically with a revision check. | [Storage](../backend/app/persistence/store.py) · [Tests](../backend/tests/test_sqlite_concurrency.py) |
| MF-MDL-006 | Implemented | Events preserve both previous and resulting snapshots for accepted mutations. | [Storage](../backend/app/persistence/store.py) · [Tests](../backend/tests/test_workflow.py) |
| MF-MDL-007 | Implemented | Model operations add or replace objects. Archiving preserves links, history and baseline exports. | [Model](../backend/app/domain/models.py) · [Tests](../backend/tests/test_archive.py) |
| MF-MDL-008 | Implemented | Workspace views use the active revision. Approved reports use the requested immutable snapshot. | [Exporter](../backend/app/reports/export.py) · [Tests](../backend/tests/test_iteration.py) |
| MF-MDL-009 | Implemented | Engineering replacements invalidate downstream content and trigger impact review or recalculation even for custom proposals. | [Iteration tests](../backend/tests/test_iteration.py) · [Validation tests](../backend/tests/test_workflow_sanity.py) |
| MF-MDL-010 | Deferred | Candidate concepts share one mission history. Independent model branches are unavailable. | [Model](../backend/app/domain/models.py) |
| MF-MDL-011 | Deferred | Snapshot comparison is read-only. Competing branches cannot be merged. | [UI](../frontend/src/BaselineComparison.tsx) |

## 7.4 Requirements engineering

| ID | Status | Scope and limitations | Evidence |
| --- | --- | --- | --- |
| MF-REQ-001 | Implemented | Reference and owner-created requirements carry stable IDs, wording, origin, parent links, rationale, level, priority, owner, state and verification method. | [Scenario](../backend/app/orchestration/scenario.py) · [Tests](../backend/tests/test_requirement_creation.py) |
| MF-REQ-002 | Partial | Derivation, allocation and verification links are supported. A satisfaction relation exists without a general satisfaction assessment. | [Model](../backend/app/domain/models.py) · [Tests](../backend/tests/test_traceability.py) |
| MF-REQ-003 | Implemented | Parent links and reverse navigation connect requirements to originating objectives through multiple levels. | [Tests](../backend/tests/test_requirement_links.py) · [Browser](../frontend/tests/traceability.spec.ts) |
| MF-REQ-004 | Implemented | The quality report flags orphan requirements and objectives without active supporting requirements. These are structural checks. | [Tests](../backend/tests/test_requirement_quality.py) |
| MF-REQ-005 | Partial | Selected words, conjunctions, duplicate statements and unsupported verification trigger warnings. Solution bias and semantic conflicts remain open. | [Model](../backend/app/domain/requirement_quality.py) |
| MF-REQ-006 | Implemented | Requirements have a distinct kind. Decisions, assumptions and objectives use separate records, and notes remain descriptive fields. | [Model](../backend/app/domain/models.py) |
| MF-REQ-007 | Implemented | Requirements and proposals require rationale. Decomposed children also retain their source. | [Model](../backend/app/domain/models.py) · [Tests](../backend/tests/test_decomposition.py) |
| MF-REQ-008 | Implemented | Agent-generated requirements remain proposals until human approval. | [Model](../backend/app/domain/protocol.py) · [Browser](../frontend/tests/workflow.spec.ts) |
| MF-REQ-009 | Implemented | Creation and reviewed replacements preserve revision history and prior baselines. | [Tests](../backend/tests/test_requirement_creation.py) · [Browser](../frontend/tests/iteration.spec.ts) |
| MF-REQ-010 | Implemented | Traceability shows separate counts and percentages for complete traces, plans, evidence, assessments and recorded passes for each concept. | [Model](../backend/app/domain/requirement_coverage.py) · [UI](../frontend/src/RequirementCoverage.tsx) |
| MF-REQ-011 | Implemented | The metric registry checks inclusive comparisons, finite nonnegative thresholds and compatible units. | [Tests](../backend/tests/test_requirement_checks.py) |
| MF-REQ-012 | Implemented | Candidate checks link requirements to analysis evidence with actual values, units and revision provenance. | [Service](../backend/app/services/requirement_checks.py) · [Tests](../backend/tests/test_requirement_checks.py) |
| MF-REQ-013 | Implemented | Pass, fail, stale and unverified are distinct from approval. Changed inputs invalidate checks until recalculation. | [Tests](../backend/tests/test_requirement_checks.py) |
| MF-REQ-014 | Implemented | Failing or stale mandatory checks block selection and approval. The baseline records remaining obligations. | [Tests](../backend/tests/test_requirement_checks.py) · [Service](../backend/app/services/workflow.py) |
| MF-REQ-015 | Implemented | Reviewed edits can add, revise or remove a criterion. Removal leaves the requirement unverified and preserves older exports. | [Browser](../frontend/tests/requirements.spec.ts) · [Tests](../backend/tests/test_requirement_checks.py) |
| MF-REQ-016 | Implemented | Readiness, clarification replies and source-backed suggestions lead to a separate owner decision. | [Tests](../backend/tests/test_formalization.py) · [Browser](../frontend/tests/formalization.spec.ts) |
| MF-REQ-017 | Implemented | Scope is bound to the exact statement and criterion. Open questions prevent full coverage and partial passes cannot verify the whole requirement. | [Tests](../backend/tests/test_formalization.py) |
| MF-REQ-018 | Implemented | Mission asks questions, Systems selects a sourced criterion and a separate reviewer recommends submission or clarification. | [Tests](../backend/tests/test_requirement_collaboration.py) · [Browser](../frontend/tests/requirement-agents.spec.ts) |
| MF-REQ-019 | Implemented | Answers, source revisions, checkpoints and usage reservations persist. Submission requires favorable review and proposes partial coverage only. | [Tests](../backend/tests/test_requirement_collaboration.py) |
| MF-REQ-020 | Implemented | Exclusive progression stops at questions, review or interruption. Explicit recovery preserves completed work and flags uncertain charges. | [Tests](../backend/tests/test_requirement_progression.py) · [Browser](../frontend/tests/requirement-agents.spec.ts) |
| MF-REQ-021 | Implemented | Bounded decomposition proposes two to five child statements from the parent or owner answers. Unresolved obligations remain explicit. | [Tests](../backend/tests/test_decomposition.py) |
| MF-REQ-022 | Implemented | Approval rechecks the parent and reviewed child set. Children link to the unchanged parent and cannot verify it automatically. | [Tests](../backend/tests/test_decomposition.py) · [Browser](../frontend/tests/decomposition.spec.ts) |
| MF-REQ-023 | Implemented | Revision-specific advisory findings include affected IDs, excerpts where applicable and suggested actions without writing the model. | [Model](../backend/app/domain/requirement_quality.py) · [Tests](../backend/tests/test_requirement_quality.py) |
| MF-REQ-024 | Implemented | Owners can filter findings and open the affected requirements. New revisions refresh the report without automatic edits. | [UI tests](../frontend/src/RequirementQuality.test.tsx) · [Browser](../frontend/tests/requirement-quality.spec.ts) |
| MF-REQ-025 | Implemented | Replacement parent links require review. Validation rejects empty, duplicate, inactive, wrong-kind, missing or circular targets. | [Tests](../backend/tests/test_requirement_links.py) · [Browser](../frontend/tests/requirement-links.spec.ts) |
| MF-REQ-026 | Implemented | Parent edits preserve provenance, reset criterion scope to partial and invalidate dependent evidence for review. | [Tests](../backend/tests/test_requirement_links.py) |
| MF-REQ-027 | Implemented | Owners propose a requirement with one to twenty same-mission parents. A separate decision admits it to the model. | [Tests](../backend/tests/test_requirement_creation.py) · [Browser](../frontend/tests/requirement-creation.spec.ts) |
| MF-REQ-028 | Implemented | New requirements start unverified. Approval invalidates selection and requires recalculation when analyses exist. | [Tests](../backend/tests/test_requirement_creation.py) |
| MF-REQ-029 | Implemented | Reviewed assignment and removal validate active functions and components while preserving other links. | [Tests](../backend/tests/test_requirement_allocation.py) · [Browser](../frontend/tests/requirement-allocation.spec.ts) |
| MF-REQ-030 | Implemented | Incoming links, change previews and allocation warnings support review. Changes reset scope without implying satisfaction. | [UI tests](../frontend/src/RequirementAllocation.test.tsx) · [Tests](../backend/tests/test_requirement_allocation.py) |
| MF-REQ-031 | Implemented | Cycle-safe traversal follows explicit parent and allocation paths. Legacy declarations and inherited responsibilities are excluded. | [Model](../backend/app/domain/traceability.py) · [Tests](../backend/tests/test_traceability.py) |
| MF-REQ-032 | Implemented | Filters and inspection use the displayed revision. JSON and formula-protected CSV export the full read-only report. | [Tests](../backend/tests/test_traceability.py) · [Browser](../frontend/tests/traceability.spec.ts) |
| MF-REQ-033 | Implemented | Owners propose or revise a plan tied to one requirement revision. Rejection or challenge preserves the accepted plan. | [Tests](../backend/tests/test_verification_planning.py) |
| MF-REQ-034 | Implemented | Planning filters distinguish missing and outdated plans from candidate checks. Earlier plans remain available for reassessment. | [UI tests](../frontend/src/VerificationPlanning.test.tsx) · [Browser](../frontend/tests/verification-planning.spec.ts) |
| MF-REQ-035 | Implemented | Counts use unique active requirements at one revision. Tests cover stale sources, disputed assessments, multiple critical findings and both candidates. | [Tests](../backend/tests/test_requirement_coverage.py) · [Model](../backend/app/domain/requirement_coverage.py) |
| MF-REQ-036 | Implemented | Gap filters combine with search. Owners can inspect critical findings and open the selected plan. Exports keep all requirements. | [UI tests](../frontend/src/TraceabilityView.test.tsx) · [Traceability flow](../frontend/tests/traceability.spec.ts) · [Findings flow](../frontend/tests/verification-evidence.spec.ts) |

## 7.5 Architecture and interfaces

| ID | Status | Scope and limitations | Evidence |
| --- | --- | --- | --- |
| MF-ARC-001 | Partial | The example models a spacecraft, payload, bus and ground service without a full mission-to-component hierarchy. | [Scenario](../backend/app/orchestration/scenario.py) |
| MF-ARC-002 | Partial | Functions and components have distinct records and reviewed links. Assignments are shared across candidates. | [Tests](../backend/tests/test_function_allocation.py) |
| MF-ARC-003 | Implemented | Interface records include owner, endpoints, exchanges, direction, medium and constraints. A data contract can add protocol and rate declarations. | [Scenario](../backend/app/orchestration/scenario.py) · [Model](../backend/app/domain/interfaces.py) |
| MF-ARC-004 | Partial | Advisory checks find missing and stale allocations. They cannot establish whether a function justifies a component. | [Tests](../backend/tests/test_function_allocation.py) |
| MF-ARC-005 | Partial | Data contracts check roles, protocols and capacity. Mechanical, thermal, electrical and timing compatibility remain outside scope. | [Tests](../backend/tests/test_interface_checks.py) |
| MF-ARC-006 | Implemented | The scripted Systems proposal offers wide-area S-band and event-selective X-band concepts before selection. | [Scenario](../backend/app/orchestration/scenario.py) · [Browser](../frontend/tests/workflow.spec.ts) |
| MF-ARC-007 | Implemented | Both candidates record assumption links, benefits, disadvantages, risks and cost estimates with candidate-specific budgets. | [Scenario](../backend/app/orchestration/scenario.py) · [Service](../backend/app/services/workflow.py) |
| MF-ARC-008 | Partial | Linked object views use the same revision. Complete functional, physical and interface diagrams are unavailable. | [Allocations UI](../frontend/src/FunctionAllocation.tsx) · [Interfaces UI](../frontend/src/InterfaceChecks.tsx) |
| MF-ARC-009 | Implemented | Printable HTML drafts show accepted declarations, endpoint revisions, recorded checks and review items. Owners can preview the displayed revision and download it or a saved baseline. | [Exporter](../backend/app/reports/interface_control.py) · [Tests](../backend/tests/test_interface_control.py) · [Preview](../frontend/tests/interfaces.spec.ts) · [Baseline history](../frontend/tests/iteration.spec.ts) |
| MF-ARC-010 | Implemented | Reviewed data contracts validate sender and receiver roles, optional protocols and rates with compatible units. | [Model](../backend/app/domain/interfaces.py) · [Tests](../backend/tests/test_interface_checks.py) |
| MF-ARC-011 | Implemented | Recorded checks include endpoint validity, declared inputs, revision evidence and reasons for pass, fail, stale or unverified results. | [Service](../backend/app/services/interface_checks.py) · [Tests](../backend/tests/test_interface_checks.py) |
| MF-ARC-012 | Implemented | Contract changes invalidate results. Failed or stale checks block selection and approval. Outstanding interfaces are recorded at approval. | [Tests](../backend/tests/test_interface_checks.py) |
| MF-ARC-013 | Implemented | The contract editor and evidence view hide stale conclusions and identify the limits of protocol and rate checks. | [UI tests](../frontend/src/InterfaceChecks.test.tsx) · [Browser](../frontend/tests/interfaces.spec.ts) |
| MF-ARC-014 | Implemented | Reviewed function edits support assigning, clearing and adopting legacy targets with kind and state checks. | [Tests](../backend/tests/test_function_allocation.py) |
| MF-ARC-015 | Implemented | The panel shows incoming links and allocation gaps. Approved edits reset affected scope and trigger dependency review. | [Browser](../frontend/tests/function-allocation.spec.ts) · [Tests](../backend/tests/test_function_allocation.py) |

## 7.6 Engineering analyses and budgets

| ID | Status | Scope and limitations | Evidence |
| --- | --- | --- | --- |
| MF-ANL-001 | Implemented | The service produces calculated results. Proposal validation rejects attempts to label agent output as a deterministic calculation. | [Model](../backend/app/domain/protocol.py) · [Tool](../backend/app/engineering_tools/calculations.py) |
| MF-ANL-002 | Implemented | Runs record tool version, inputs, assumptions, source revision, timing, outputs, warnings and errors. | [Tool](../backend/app/engineering_tools/calculations.py) · [Tests](../backend/tests/test_iteration.py) |
| MF-ANL-003 | Implemented | Fixed inputs and calculator versions produce repeatable engineering results. Timing metadata varies. | [Tool](../backend/app/engineering_tools/calculations.py) · [Tests](../backend/tests/test_tools.py) |
| MF-ANL-004 | Implemented | Compatible quantities convert explicitly. Incompatible dimensions fail validation. | [Calculators tests](../backend/tests/test_tools.py) · [Iteration tests](../backend/tests/test_iteration.py) |
| MF-ANL-005 | Implemented | Mass, power, orbital energy, battery, daily data and RF link calculators cover preliminary budgets. | [Tests](../backend/tests/test_tools.py) |
| MF-ANL-006 | Partial | Mass has itemized allocations. Budget detail and margin fields vary across the other tools. | [Tool](../backend/app/engineering_tools/calculations.py) · [Service](../backend/app/services/workflow.py) |
| MF-ANL-007 | Implemented | Failed resource checks create critical conflicts. Recalculation updates them after correction. | [Tests](../backend/tests/test_iteration.py) · [Service](../backend/app/services/workflow.py) |
| MF-ANL-008 | Implemented | Invalid inputs yield validation errors or invalid runs. Missing evidence cannot produce a passing check. | [Calculators tests](../backend/tests/test_tools.py) · [Checks tests](../backend/tests/test_requirement_checks.py) |
| MF-ANL-009 | Deferred | The current input model has no general representation of uncertainty ranges or confidence intervals. | [Model](../backend/app/domain/engineering_inputs.py) |
| MF-ANL-010 | Partial | Delivery studies vary one of five inputs. Coupled sweeps and general parameter selection are unavailable. | [Tests](../backend/tests/test_sensitivity.py) |
| MF-ANL-011 | Partial | Circular-orbit, eclipse, point coverage and access estimates are available. Mission lifetime remains unmodeled. | [Tests](../backend/tests/test_access.py) · [Tool](../backend/app/engineering_tools/calculations.py) |
| MF-ANL-012 | Partial | A shared execution record supports adding calculators. Integration with a high-fidelity tool has not been demonstrated. | [Tool](../backend/app/engineering_tools/calculations.py) |
| MF-ANL-013 | Implemented | The circular model validates orbital geometry, sampling, target and station inputs on a rotating spherical Earth. | [Tests](../backend/tests/test_access.py) · [Design](architecture/access-analysis.md) |
| MF-ANL-014 | Implemented | Sampling produces observation and visibility windows, gaps, observed revisits and unioned network contact time. | [Tests](../backend/tests/test_access.py) |
| MF-ANL-015 | Implemented | The analysis discloses finite sampling and censoring. Geometric access neither proves delivery nor changes approved link assumptions. | [Design](architecture/access-analysis.md) · [Tests](../backend/tests/test_access.py) |
| MF-ANL-016 | Implemented | Ground tracks, windows and evidence follow approved inputs. Outdated results are hidden and legacy inputs require approval. | [UI tests](../frontend/src/CoverageView.test.tsx) · [Browser](../frontend/tests/coverage.spec.ts) |
| MF-ANL-017 | Implemented | The simulation models product size, FIFO storage, overflow, RF-constrained downlink and approved processing delays. | [Tool](../backend/app/engineering_tools/delivery.py) · [Tests](../backend/tests/test_delivery.py) |
| MF-ANL-018 | Implemented | Product events, queue history and conservation totals distinguish dropped, pending and delivered products within the sampled horizon. | [Tests](../backend/tests/test_delivery.py) · [Design](architecture/delivery-analysis.md) |
| MF-ANL-019 | Implemented | Deadline checks fail late, dropped or overdue products. Incomplete evidence cannot pass. Mandatory failures block selection and approval. | [Delivery tests](../backend/tests/test_delivery.py) · [Checks tests](../backend/tests/test_requirement_checks.py) |
| MF-ANL-020 | Implemented | Candidate views show outcomes and evidence. Relevant changes invalidate results, and legacy missions require approved delay inputs. | [UI tests](../frontend/src/DeliveryView.test.tsx) · [Browser](../frontend/tests/coverage.spec.ts) · [Tests](../backend/tests/test_delivery.py) |
| MF-ANL-021 | Implemented | A revision-bound study compares two to fifteen distinct values for one storage, downlink rate or delay input. | [Service](../backend/app/services/sensitivity.py) · [Tests](../backend/tests/test_sensitivity.py) |
| MF-ANL-022 | Implemented | Each trial recomputes data, RF and delivery. A higher rate can lower RF margin. Invalid or incomplete trials cannot establish success. | [Tests](../backend/tests/test_sensitivity.py) |
| MF-ANL-023 | Implemented | Running a study leaves mission checks, revisions and baseline snapshots unchanged. Applying an input requires a separate proposal. | [Tests](../backend/tests/test_sensitivity.py) |
| MF-ANL-024 | Implemented | The comparison shows the source revision, trial evidence and limitations. Unsaved results clear on changes and can be exported as JSON. | [Browser](../frontend/tests/sensitivity.spec.ts) · [UI](../frontend/src/SensitivityView.tsx) |
| MF-ANL-025 | Implemented | Saved studies are mission-scoped. The server recomputes the named result and rejects stale, archived or client-supplied results. | [Tests](../backend/tests/test_saved_studies.py) |
| MF-ANL-026 | Implemented | Migration 0002 adds append-only study storage. Studies survive reload, design changes and archiving without changing the source snapshot. | [Migration](../backend/migrations/versions/0002_saved_studies.py) · [Tests](../backend/tests/test_saved_studies.py) |
| MF-ANL-027 | Implemented | Owners can compare historical settings, see source differences and unknowns, and export JSON. Late responses are isolated by mission. | [UI tests](../frontend/src/SavedStudies.test.tsx) · [Browser](../frontend/tests/sensitivity.spec.ts) |
| MF-ANL-028 | Implemented | The server resolves a single trial value from the saved study and rejects invalid, unchanged or ineligible requests. | [Tests](../backend/tests/test_trial_proposals.py) |
| MF-ANL-029 | Implemented | A reopened baseline is eligible only with matching calculation inputs and valid delivery evidence. Proposals retain the source study and trial. | [Tests](../backend/tests/test_trial_proposals.py) |
| MF-ANL-030 | Implemented | The owner previews the change and gives a reason. Approval invalidates evidence and requires recalculation. Trial outcomes stay exploratory. | [Browser](../frontend/tests/sensitivity.spec.ts) · [Tests](../backend/tests/test_trial_proposals.py) |

## 7.7 Evidence, assumptions, and claims

| ID | Status | Scope and limitations | Evidence |
| --- | --- | --- | --- |
| MF-EVD-001 | Partial | The classification field distinguishes calculated results, facts, estimates, analogies, assumptions and unknowns. Narrative claims lack complete coverage. | [Model](../backend/app/domain/models.py) |
| MF-EVD-002 | Partial | Plan assessments link to exact source revisions and locators. Arbitrary claims lack equivalent source authoring. | [Sources tests](../backend/tests/test_verification_evidence.py) · [Assessments tests](../backend/tests/test_verification_assessment.py) |
| MF-EVD-003 | Implemented | Calculated claims and budgets link to the corresponding analysis run. | [Service](../backend/app/services/workflow.py) · [Tests](../backend/tests/test_workflow.py) |
| MF-EVD-004 | Implemented | Assumptions carry an owner, rationale, impact, confidence and validation plan. | [Model](../backend/app/domain/models.py) · [Scenario](../backend/app/orchestration/scenario.py) |
| MF-EVD-005 | Partial | Opposing source findings yield a disputed assessment. General semantic contradiction detection is unavailable. | [Tests](../backend/tests/test_verification_assessment.py) |
| MF-EVD-006 | Partial | The reference review identifies missing evidence and the protocol checks fact links. Free-text agent responses lack general citation verification. | [Model](../backend/app/domain/protocol.py) · [Service](../backend/app/services/workflow.py) |
| MF-EVD-007 | Partial | New approved evidence supersedes the prior assessment. General evidence revision and decision reassessment remain incomplete. | [Model](../backend/app/domain/protocol.py) · [Tests](../backend/tests/test_verification_assessment.py) |
| MF-EVD-008 | Partial | Recorded source text is inert and provider instructions treat context as untrusted. General document ingestion is outside scope. | [Adapter](../backend/app/agents/providers.py) · [Tests](../backend/tests/test_verification_evidence.py) |
| MF-EVD-009 | Implemented | The owner proposes a source with version, locator, excerpt, provenance, date, trust and rationale. Approval rechecks both plan and requirement revisions. | [Tests](../backend/tests/test_verification_evidence.py) |
| MF-EVD-010 | Implemented | The panel distinguishes missing, conflicting and earlier evidence. Source approval preserves calculation results and outstanding obligations. | [UI tests](../frontend/src/VerificationPlanning.test.tsx) · [Browser](../frontend/tests/verification-evidence.spec.ts) |
| MF-EVD-011 | Implemented | The service derives the conclusion from all current approved sources and rechecks the full revision set at approval. | [Tests](../backend/tests/test_verification_assessment.py) |
| MF-EVD-012 | Implemented | Outstanding and disputed assessments link to reviewed sources. History and baseline exports retain earlier conclusions without granting verification credit. | [Tests](../backend/tests/test_verification_assessment.py) · [Browser](../frontend/tests/verification-evidence.spec.ts) |

## 7.8 Trade studies and decisions

| ID | Status | Scope and limitations | Evidence |
| --- | --- | --- | --- |
| MF-TRD-001 | Partial | The trade records alternatives, scores, weights, dissent, evidence and a recommendation. Sensitivity notes describe score assumptions. The trade does not compute sensitivity to weights. | [Service](../backend/app/services/workflow.py) |
| MF-TRD-002 | Partial | Owners can edit the weights before selection. The criteria and score definitions are fixed. | [UI](../frontend/src/App.tsx) · [Tool](../backend/app/engineering_tools/calculations.py) |
| MF-TRD-003 | Partial | Systems can request clarification or revision of bounded alternatives. Agents cannot challenge arbitrary trade criteria or weights. | [Tests](../backend/tests/test_data_alternatives.py) |
| MF-TRD-004 | Implemented | The calculated recommendation and the human selection with rationale are separate records. | [Service](../backend/app/services/workflow.py) · [Browser](../frontend/tests/workflow.spec.ts) |
| MF-TRD-005 | Partial | Decisions record rationale, alternatives and consequences. Explicit context and supporting evidence vary by decision type. | [Model](../backend/app/domain/models.py) · [Service](../backend/app/services/workflow.py) |
| MF-TRD-006 | Implemented | The trade retains both concepts and Payload dissent after the owner selects one. | [Service](../backend/app/services/workflow.py) |
| MF-TRD-007 | Implemented | Changed premises trigger review and recalculation. Pending proposals prevent selection. | [Validation tests](../backend/tests/test_workflow_sanity.py) · [Iteration tests](../backend/tests/test_iteration.py) |
| MF-TRD-008 | Deferred | The trade view offers weighted scoring without a Pareto frontier. | [UI](../frontend/src/App.tsx) |

## 7.9 Conflict management and design reviews

| ID | Status | Scope and limitations | Evidence |
| --- | --- | --- | --- |
| MF-REV-001 | Partial | Owner findings include assignment, review point and proposed resolution. Calculated conflicts lack a uniform review point and proposal. | [Service](../backend/app/services/workflow.py) · [Model](../backend/app/domain/assessment_findings.py) |
| MF-REV-002 | Partial | Owners, independent review and resource checks can raise issues. General agent and user conflict creation remains limited. | [Service](../backend/app/services/workflow.py) · [Tests](../backend/tests/test_assessment_findings.py) |
| MF-REV-003 | Implemented | Open and proposed critical issues block approval. A critical assessment finding requires an accepted resolution or an explicit owner waiver. | [Workflow tests](../backend/tests/test_workflow.py) · [Findings tests](../backend/tests/test_assessment_findings.py) |
| MF-REV-004 | Implemented | Independent review receives model references and reports findings. The proposal protocol rejects design edits from the review role. | [Model](../backend/app/domain/protocol.py) · [Service](../backend/app/services/workflow.py) |
| MF-REV-005 | Partial | The reference concept review records entry criteria, checks and an exit condition. Other review workflows lack a common gate definition. | [Service](../backend/app/services/workflow.py) |
| MF-REV-006 | Partial | The reference concept review is available. A separate preliminary design review gate remains outstanding. | [Tests](../backend/tests/test_workflow.py) |
| MF-REV-007 | Partial | Owner assessment findings support resolution, rejection of noncritical issues, waiver, verification, closure and reopening. Calculated and independent findings have separate workflows. | [Tests](../backend/tests/test_assessment_findings.py) |
| MF-REV-008 | Implemented | Owners can inspect competing discipline proposals, their rationale and unresolved blockers before deciding. | [UI](../frontend/src/CollaborationView.tsx) · [Browser](../frontend/tests/alternatives.spec.ts) |
| MF-REV-009 | Implemented | Owners open an assigned issue against a current approved assessment. The issue retains the criterion, conclusion and assessment revision. | [Tests](../backend/tests/test_assessment_findings.py) · [UI tests](../frontend/src/VerificationPlanning.test.tsx) |
| MF-REV-010 | Implemented | Evidence changes preserve the issue and its history. Reopening restores critical blocks. Baseline decisions retain IDs, severities and states. | [Tests](../backend/tests/test_assessment_findings.py) · [Browser](../frontend/tests/verification-evidence.spec.ts) |

## 7.10 Baselines and configuration management

| ID | Status | Scope and limitations | Evidence |
| --- | --- | --- | --- |
| MF-CFG-001 | Implemented | The owner names and freezes the current eligible revision. Older states can first be restored as a new revision. | [Workflow tests](../backend/tests/test_workflow.py) · [Iteration tests](../backend/tests/test_iteration.py) |
| MF-CFG-002 | Partial | Baselines store the full model snapshot including findings. Reports are generated on demand and saved studies live separately. | [Storage](../backend/app/persistence/store.py) · [Exporter](../backend/app/reports/export.py) |
| MF-CFG-003 | Implemented | The API requires explicit confirmation after review. Pending work and blocking findings prevent approval. | [Tests](../backend/tests/test_workflow.py) |
| MF-CFG-004 | Implemented | Replay compares a historical revision to the current one. Two saved baselines support directional field differences. | [UI](../frontend/src/App.tsx) · [UI tests](../frontend/src/BaselineComparison.test.tsx) |
| MF-CFG-005 | Implemented | Restore creates a new revision and retains the original history and immutable baseline. | [Tests](../backend/tests/test_workflow.py) |
| MF-CFG-006 | Partial | Markdown identifies the baseline and generation time. JSON preserves the original snapshot and CSV lacks a generation timestamp. | [Exporter](../backend/app/reports/export.py) · [API](../backend/app/api/main.py) |
| MF-CFG-007 | Implemented | Owners choose two same-mission baselines and filter additions, removals and changed fields by type or text. | [Browser](../frontend/tests/iteration.spec.ts) · [UI tests](../frontend/src/BaselineComparison.test.tsx) |
| MF-CFG-008 | Implemented | Comparison preserves stored units and values, distinguishes missing and null, optionally includes audit fields and discards late results. | [Diff tests](../frontend/src/baselineDiff.test.ts) · [UI tests](../frontend/src/BaselineComparison.test.tsx) |

## 7.11 User interface

| ID | Status | Scope and limitations | Evidence |
| --- | --- | --- | --- |
| MF-UI-001 | Partial | The overview shows workflow stage, budgets, pending decisions and open findings. Agent activity and risk details require other views. | [UI](../frontend/src/App.tsx) |
| MF-UI-002 | Partial | Tabs cover the main engineering records. Risks share the review view and general analysis records share the budgets view. | [UI](../frontend/src/App.tsx) |
| MF-UI-003 | Implemented | The object inspector follows upstream targets and reverse references for requirements, claims, parameters and decisions. | [UI](../frontend/src/App.tsx) · [API](../backend/app/api/main.py) |
| MF-UI-004 | Implemented | Pending proposals appear in a separate review area. The accepted model changes only after approval. | [Workflow test](../frontend/tests/workflow.spec.ts) · [Evidence test](../frontend/tests/verification-evidence.spec.ts) |
| MF-UI-005 | Implemented | Classification labels distinguish calculations, facts, estimates, assumptions and unknowns in record details. | [UI](../frontend/src/App.tsx) · [Model](../backend/app/domain/models.py) |
| MF-UI-006 | Partial | Rationale and review state are visible. Supporting evidence, tool output and objections are not available uniformly for every decision. | [Workbench UI](../frontend/src/App.tsx) · [Collaboration UI](../frontend/src/CollaborationView.tsx) |
| MF-UI-007 | Partial | Object search matches serialized fields in each tab. Independent filters for every requested field are unavailable. | [UI](../frontend/src/App.tsx) |
| MF-UI-008 | Implemented | The workbench subscribes to committed revision updates and refreshes the mission without a manual page reload. | [UI](../frontend/src/App.tsx) · [Client](../frontend/src/api.ts) |
| MF-UI-009 | Partial | Baselines have paired before-and-after values. Concept comparison is limited to the reference summaries and trade data. | [UI tests](../frontend/src/BaselineComparison.test.tsx) · [UI](../frontend/src/App.tsx) |
| MF-UI-010 | Implemented | Ground tracks and traceability tables use mission revision data. The traceability view discards outdated responses. | [Coverage UI](../frontend/src/CoverageView.tsx) · [Traceability UI](../frontend/src/TraceabilityView.tsx) |
| MF-UI-011 | Implemented | Explicit confirmation is required for baseline approval and owner waivers. A waiver also requires a reason. | [Browser](../frontend/tests/verification-evidence.spec.ts) · [Tests](../backend/tests/test_workflow.py) |
| MF-UI-012 | Partial | The workbench uses labeled controls and feedback states. Full keyboard, focus and contrast coverage has not been established. | [UI](../frontend/src/App.tsx) |
| MF-UI-013 | Partial | Responsive layouts cover selected panels. Tablet usability across the full workflow remains unverified. | [Styles](../frontend/src/style.css) |
| MF-UI-014 | Deferred | A sampled ground track is available. There is no interactive spacecraft visualization linked to model elements. | [UI](../frontend/src/CoverageView.tsx) |

## 7.12 Reports, import, and export

| ID | Status | Scope and limitations | Evidence |
| --- | --- | --- | --- |
| MF-IO-001 | Implemented | The JSON export returns the full approved model snapshot including IDs, relations, proposals and revision metadata. | [API](../backend/app/api/main.py) · [Schema](architecture/mission-model.schema.json) |
| MF-IO-002 | Implemented | Markdown and CSV include requirements, budgets, interfaces, assumptions, risks, findings and decisions. | [Exporter](../backend/app/reports/export.py) · [Tests](../backend/tests/test_workflow.py) |
| MF-IO-003 | Implemented | The report generator reads an approved baseline selected by mission and optional baseline ID. | [API](../backend/app/api/main.py) · [Exporter](../backend/app/reports/export.py) |
| MF-IO-004 | Implemented | The report groups engineering objects, includes operations concepts in architecture records and summarizes typed relationships. | [Exporter](../backend/app/reports/export.py) · [Scenario](../backend/app/orchestration/scenario.py) |
| MF-IO-005 | Deferred | The API has no round-trip import of an exported mission. | [API](../backend/app/api/main.py) |
| MF-IO-006 | Implemented | FastAPI exposes an OpenAPI description for mission queries, proposals, workflow actions and exports. | [API](../backend/app/api/main.py) |
| MF-IO-007 | Deferred | Exports cover JSON, Markdown and CSV. No SysML v2 or equivalent exchange adapter is available. | [Exporter](../backend/app/reports/export.py) |

## 7.13 Replay and evaluation

| ID | Status | Scope and limitations | Evidence |
| --- | --- | --- | --- |
| MF-EVL-001 | Implemented | Ordered revision events capture the actor, reason, changed records and snapshots including proposals, tool runs and decisions. | [Storage](../backend/app/persistence/store.py) · [Tests](../backend/tests/test_workflow.py) |
| MF-EVL-002 | Implemented | Replay retrieves individual revisions and exposes their complete stored model and changes relative to the current state. | [UI](../frontend/src/App.tsx) · [Tests](../backend/tests/test_workflow.py) |
| MF-EVL-003 | Implemented | The versioned wildfire fixture defines constraints, injected conflicts, expected checks and tool version. The runner uses a fixed brief and simulated owner actions. | [Scenario](../scenarios/wildfire-v1.json) · [Runner](../scenarios/run_reference.py) |
| MF-EVL-004 | Partial | The runner exports the model, report and events. Usage and checks exist separately without a consolidated evaluation scorecard. | [Runner](../scenarios/run_reference.py) · [UI](../frontend/src/RunBudget.tsx) |
| MF-EVL-005 | Implemented | Calculations record tool versions and inputs. Model-generated rationale is separate from deterministic outputs. Replay uses stored results. | [Tool](../backend/app/engineering_tools/calculations.py) · [Tests](../backend/tests/test_provider.py) |
| MF-EVL-006 | Deferred | The reference runner executes one configuration. There is no paired comparison of agent or model versions. | [Runner](../scenarios/run_reference.py) |
| MF-EVL-007 | Partial | Authority checks reject missing references and agent-authored calculation labels. Arbitrary numerical statements in prose are not validated. | [Model](../backend/app/domain/protocol.py) · [Tests](../backend/tests/test_workflow.py) |

## 7.14 Agent collaboration and progress monitoring

| ID | Status | Scope and limitations | Evidence |
| --- | --- | --- | --- |
| MF-COL-001 | Partial | Task cards and requirement exchanges show roles, progress and source revisions. Status coverage varies by workflow. | [Collaboration UI](../frontend/src/CollaborationView.tsx) · [Clarification UI](../frontend/src/RequirementCollaboration.tsx) |
| MF-COL-002 | Partial | Correlated events cover bounded tasks, tools, reviews and decisions. There is no common event contract for every workflow and objection. | [Service](../backend/app/services/collaboration.py) · [Tests](../backend/tests/test_collaboration_execution.py) |
| MF-COL-003 | Partial | Events identify participants, purpose, affected objects and preceding exchanges. General reply threads remain incomplete. | [Service](../backend/app/services/collaboration.py) · [UI](../frontend/src/CollaborationGraph.tsx) |
| MF-COL-004 | Partial | The live timeline filters by participant, task and type and searches object IDs. Requirement assistance uses a separate history. | [UI](../frontend/src/CollaborationView.tsx) · [Browser](../frontend/tests/collaboration.spec.ts) |
| MF-COL-005 | Partial | Summaries expand to show proposed values and tool evidence. Navigation to every source and assumption remains incomplete. | [UI](../frontend/src/CollaborationView.tsx) |
| MF-COL-006 | Partial | The workbench labels simulation, live calls and pending proposals. The original scripted workflow lacks equivalent event-level distinctions. | [UI](../frontend/src/CollaborationView.tsx) · [Tests](../backend/tests/test_provider.py) |
| MF-COL-007 | Partial | Failed checks, competing proposals and clarification requests affect eligibility. General disagreement tracking remains incomplete. | [UI](../frontend/src/DataAlternatives.tsx) · [Browser](../frontend/tests/alternatives.spec.ts) |
| MF-COL-008 | Partial | Recovery blockers and task dependencies explain next actions. Some blocked states lack a named responsible role. | [Recovery UI](../frontend/src/RecoveryControls.tsx) · [Collaboration UI](../frontend/src/CollaborationView.tsx) |
| MF-COL-009 | Partial | Owners can pause future work, challenge, clarify, request bounded revisions and decide on proposals. Controls differ across workflows. | [Tests](../backend/tests/test_collaboration_execution.py) · [Browser](../frontend/tests/collaboration.spec.ts) |
| MF-COL-010 | Partial | Revision snapshots preserve events across refreshes. Historical models are readable, but a dedicated historical timeline is unavailable. | [Tests](../backend/tests/test_collaboration.py) · [Browser](../frontend/tests/collaboration.spec.ts) |
| MF-COL-011 | Partial | Revision and source checks discard outdated results in bounded runs. The workbench lacks a unified stale-work view. | [Collaboration tests](../backend/tests/test_collaboration.py) · [Progression tests](../backend/tests/test_requirement_progression.py) |
| MF-COL-012 | Partial | Bounded runs show durations, reported tokens, estimated cost and unknown outcomes. Earlier reference runs lack comparable accounting. | [Tests](../backend/tests/test_run_budget.py) · [UI tests](../frontend/src/RunBudget.test.tsx) |
| MF-COL-013 | Partial | The exchange graph filters recorded events by role or connection. It does not model every active dependency or unresolved disagreement. | [UI tests](../frontend/src/CollaborationGraph.test.tsx) · [Browser](../frontend/tests/collaboration.spec.ts) |
| MF-COL-014 | Implemented | A separate Systems review uses goals, owner feedback, discipline proposals and calculations to recommend submission, revision or clarification. | [Agent](../backend/app/agents/systems_review.py) · [Tests](../backend/tests/test_systems_review.py) |
| MF-COL-015 | Implemented | Failed checks and malformed or blocking reviews prevent submission. Later rounds receive prior findings and owner approval remains mandatory. | [Tests](../backend/tests/test_systems_review.py) · [Browser](../frontend/tests/collaboration.spec.ts) |
| MF-COL-016 | Implemented | The runner saves a checkpoint before each task. Lease and source checks prevent late workers from replacing completed evidence. | [Tests](../backend/tests/test_execution_recovery.py) · [Browser](../frontend/tests/recovery.spec.ts) |
| MF-COL-017 | Implemented | Recovery shows blockers and requires acknowledgement of possible duplicate charges for unknown live outcomes. It never initiates a retry. | [UI tests](../frontend/src/RecoveryControls.test.tsx) · [Tests](../backend/tests/test_execution_recovery.py) |
| MF-COL-018 | Implemented | Task admission reserves usage against cost, token and elapsed-time limits. Reservations survive recovery and late results cannot change the design. | [Service](../backend/app/services/run_budget.py) · [Tests](../backend/tests/test_run_budget.py) |
| MF-COL-019 | Implemented | Task and run totals distinguish reported usage, estimates and unknowns. Low allowance warnings and immutable run limits remain visible. | [UI tests](../frontend/src/RunBudget.test.tsx) · [Browser](../frontend/tests/budget.spec.ts) |
| MF-COL-020 | Implemented | Payload and Bus each propose two or three distinct configurations within owner bounds. Per-option calculations remain separate from accepted inputs. | [Tests](../backend/tests/test_data_alternatives.py) · [Browser](../frontend/tests/alternatives.spec.ts) |
| MF-COL-021 | Implemented | Systems can select only an eligible Bus option or request more work. Human approval and recalculation remain required. Hardware and image quality remain unverified. | [Tests](../backend/tests/test_data_alternatives.py) · [Agent](../backend/app/agents/systems_review.py) |
| MF-COL-022 | Implemented | Owner coefficients and applicability assumptions drive mass, energy and battery checks alongside data and RF. Missing or failed required checks prevent eligibility. | [Service](../backend/app/services/impact_checks.py) · [Tests](../backend/tests/test_impact_checks.py) |
| MF-COL-023 | Implemented | The workbench displays assumptions, margins and blockers. One reviewed proposal carries the coupled changes for subsequent recalculation. | [Tests](../backend/tests/test_impact_checks.py) · [Browser](../frontend/tests/impacts.spec.ts) |
| MF-COL-024 | Implemented | Optional mission checks use captured criteria, shared access geometry and fresh per-option delivery evidence without changing accepted verification records. | [Service](../backend/app/services/alternative_requirements.py) · [Tests](../backend/tests/test_alternative_requirements.py) |
| MF-COL-025 | Implemented | Strict mode blocks submission unless every mandatory requirement passes. Missing criteria, observations or required evidence remain visible as blockers. | [Tests](../backend/tests/test_alternative_requirements.py) · [Browser](../frontend/tests/alternative-requirements.spec.ts) |

## 8.1 Reliability and data integrity

| ID | Status | Scope and limitations | Evidence |
| --- | --- | --- | --- |
| MF-NFR-REL-001 | Implemented | Failed calls preserve accepted design data. Invalid tool runs record errors and prior revisions remain accessible. | [Collaboration tests](../backend/tests/test_collaboration.py) · [Calculators tests](../backend/tests/test_tools.py) |
| MF-NFR-REL-002 | Implemented | Revision checks, proposal state and task leases prevent duplicate acceptance on retry. | [Workflow tests](../backend/tests/test_workflow.py) · [Recovery tests](../backend/tests/test_execution_recovery.py) |
| MF-NFR-REL-003 | Partial | Typed models carry a schema version. Generic payloads and historical snapshots lack comprehensive version-specific validation. | [Model](../backend/app/domain/models.py) · [Storage](../backend/app/persistence/store.py) |
| MF-NFR-REL-004 | Partial | Collaboration and requirement tasks have recoverable checkpoints. General analysis jobs lack equivalent recovery. | [Recovery tests](../backend/tests/test_execution_recovery.py) · [Progression tests](../backend/tests/test_requirement_progression.py) |
| MF-NFR-REL-005 | Implemented | File-backed SQLite uses WAL, bounded waits, retryable lock errors and transactional revision and archive checks. | [Tests](../backend/tests/test_sqlite_concurrency.py) · [Design](architecture/sqlite-concurrency.md) |

## 8.2 Auditability and reproducibility

| ID | Status | Scope and limitations | Evidence |
| --- | --- | --- | --- |
| MF-NFR-AUD-001 | Partial | Revision events retain actor, time, reason, affected IDs and snapshots. No uniform request and outcome record covers every action. | [Storage](../backend/app/persistence/store.py) · [Tests](../backend/tests/test_iteration.py) |
| MF-NFR-AUD-002 | Implemented | Immutable revision and baseline records are protected against normal updates and deletion. | [Storage](../backend/app/persistence/store.py) · [Tests](../backend/tests/test_workflow.py) |
| MF-NFR-AUD-003 | Implemented | Replay reads stored snapshots including the recorded agent definitions without rerunning current agent code. | [Storage](../backend/app/persistence/store.py) · [UI](../frontend/src/App.tsx) |
| MF-NFR-AUD-004 | Partial | Definitions and calculators have versions. Complete prompt text, model identifiers and configuration are not captured consistently across runs. | [Roles](../backend/app/agents/definitions.py) · [Tool](../backend/app/engineering_tools/calculations.py) |

## 8.3 Performance and scalability

| ID | Status | Scope and limitations | Evidence |
| --- | --- | --- | --- |
| MF-NFR-PER-001 | Deferred | No benchmark establishes the two-second browsing target for 10,000 objects. | [Scope](../README.md) |
| MF-NFR-PER-002 | Partial | Six roles are defined. The reference scenario scripts several roles and does not demonstrate six active agents in one workflow. | [Roles](../backend/app/agents/definitions.py) · [Service](../backend/app/services/workflow.py) |
| MF-NFR-PER-003 | Partial | Bounded tasks support background progression and cancellation. Synchronous calculations cannot be interrupted mid-step. | [Execution tests](../backend/tests/test_collaboration_execution.py) · [Progression tests](../backend/tests/test_requirement_progression.py) |
| MF-NFR-PER-004 | Implemented | Mission IDs scope runs, commands and recovery. Cross-mission operations are rejected. The application still assumes a single owner. | [Collaboration tests](../backend/tests/test_collaboration.py) · [Recovery tests](../backend/tests/test_execution_recovery.py) |

## 8.4 Security and permissions

| ID | Status | Scope and limitations | Evidence |
| --- | --- | --- | --- |
| MF-NFR-SEC-001 | Partial | Agent authorities constrain object changes. The single-owner application lacks fine-grained user and integration permissions. | [Model](../backend/app/domain/protocol.py) · [Roles](../backend/app/agents/definitions.py) |
| MF-NFR-SEC-002 | Partial | The service runs predefined calculators in process with validated inputs. It does not execute generated code or sandbox each calculation. | [Model](../backend/app/domain/engineering_inputs.py) · [Tool](../backend/app/engineering_tools/calculations.py) |
| MF-NFR-SEC-003 | Partial | Provider keys stay on the server and the owner token stays in memory. User-supplied text has no comprehensive secret filtering. | [Adapter](../backend/app/agents/providers.py) · [Client](../frontend/src/api.ts) |
| MF-NFR-SEC-004 | Partial | Provider instructions separate data from control text. Evidence is stored as text. External document retrieval is outside scope. | [Adapter](../backend/app/agents/providers.py) · [Tests](../backend/tests/test_verification_evidence.py) |
| MF-NFR-SEC-005 | Implemented | Private mode requires a valid owner bearer token and fails closed if the token is missing. The default local demo is public. | [API](../backend/app/api/main.py) · [Tests](../backend/tests/test_workflow.py) |
| MF-NFR-SEC-006 | Partial | Mission-scoped lookups protect against mismatched references. A shared owner token does not isolate different users or tenants. | [Storage](../backend/app/persistence/store.py) · [Tests](../backend/tests/test_saved_studies.py) |

## 8.5 Explainability and usability

| ID | Status | Scope and limitations | Evidence |
| --- | --- | --- | --- |
| MF-NFR-UX-001 | Implemented | The workbench displays recommendations, blockers, review rationale and finding history. | [Collaboration UI](../frontend/src/CollaborationView.tsx) · [Findings UI](../frontend/src/AssessmentFindings.tsx) |
| MF-NFR-UX-002 | Implemented | Users can review reasons, proposed changes and decisions without opening raw prompts. | [Workbench UI](../frontend/src/App.tsx) · [Clarification UI](../frontend/src/RequirementCollaboration.tsx) |
| MF-NFR-UX-003 | Partial | Lock errors provide retry guidance. Other failures can surface raw validation details without affected data or a recovery step. | [API](../backend/app/api/main.py) · [Client](../frontend/src/api.ts) |
| MF-NFR-UX-004 | Implemented | Unknown usage, unsupported checks and outstanding evidence are labeled separately from verified results. | [Budget UI](../frontend/src/RunBudget.tsx) · [Planning UI](../frontend/src/VerificationPlanning.tsx) |

## 8.6 Maintainability and extensibility

| ID | Status | Scope and limitations | Evidence |
| --- | --- | --- | --- |
| MF-NFR-MNT-001 | Partial | Agent definitions, tools and reporting are separate modules. Workflow and report changes can still require code changes. | [Roles](../backend/app/agents/definitions.py) · [Exporter](../backend/app/reports/export.py) |
| MF-NFR-MNT-002 | Partial | The API, model and tools declare versions. Independent interface version negotiation across layers is incomplete. | [API](../backend/app/api/main.py) · [Model](../backend/app/domain/models.py) |
| MF-NFR-MNT-003 | Implemented | Automated tests cover model validation, permissions, engineering calculations and lifecycle gates. | [Workflow tests](../backend/tests/test_workflow.py) · [Calculators tests](../backend/tests/test_tools.py) |
| MF-NFR-MNT-004 | Partial | Migration 0002 has a SQLite preservation test. PostgreSQL migration runs are recorded, but full historical upgrade coverage remains incomplete. | [Tests](../backend/tests/test_saved_studies.py) · [Record](validation.md) |

## 8.7 Observability and cost control

| ID | Status | Scope and limitations | Evidence |
| --- | --- | --- | --- |
| MF-NFR-OBS-001 | Partial | Structured revision and task events support inspection. No end-to-end operational tracing spans all workflows. | [Storage](../backend/app/persistence/store.py) · [Service](../backend/app/services/collaboration.py) |
| MF-NFR-OBS-002 | Partial | Bounded runs show task attempts, duration, reported tokens and estimated or reserved cost. The original workflow has limited usage detail. | [UI tests](../frontend/src/RunBudget.test.tsx) · [Tests](../backend/tests/test_run_budget.py) |
| MF-NFR-OBS-003 | Partial | Users receive allowance warnings and calls must fit the remaining budget. Configurable iteration warnings are missing. | [Tests](../backend/tests/test_run_budget.py) · [Browser](../frontend/tests/budget.spec.ts) |
| MF-NFR-OBS-004 | Partial | Provider failures use generic messages. There is no general redaction of personal information and secrets across telemetry. | [Adapter](../backend/app/agents/providers.py) · [Scope](../README.md) |
