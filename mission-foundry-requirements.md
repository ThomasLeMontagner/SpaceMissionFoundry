# Mission Foundry

## System Requirements Specification

**Version:** 0.36

**Status:** Requirements revision — initial bounded agent collaboration slice

**Date:** 2027-01-01

**Working description:** A multi-agent systems-engineering environment for designing space missions.

---

## 1. Purpose

Mission Foundry is a collaborative engineering platform in which specialized LLM agents represent the stakeholders and technical disciplines involved in designing a space mission. Starting from a high-level mission brief, the agents shall negotiate objectives, derive requirements, propose alternative architectures, perform engineering analyses, identify conflicts, and converge on a reviewable mission design baseline.

The platform is not intended to replace qualified engineers or certify a flight system. Its purpose is to:

1. demonstrate disciplined, multi-agent engineering collaboration;
2. produce a coherent conceptual or preliminary mission design;
3. make assumptions, evidence, calculations, conflicts, and decisions fully traceable;
4. provide a research environment for evaluating how reliably LLM agents can perform systems-engineering work.

## 2. Product goals

| ID | Goal |
|---|---|
| G-01 | Transform an incomplete mission idea into a structured, internally consistent mission concept. |
| G-02 | Make every accepted engineering conclusion traceable to requirements, evidence, assumptions, calculations, and decisions. |
| G-03 | Combine LLM judgment with deterministic engineering tools instead of relying on LLM-generated arithmetic. |
| G-04 | Model realistic disagreement between mission stakeholders and engineering disciplines. |
| G-05 | Let a human inspect, challenge, redirect, approve, and replay the complete design process. |
| G-06 | Produce reusable engineering artifacts rather than only an agent conversation transcript. |

## 3. Scope

### 3.1 In scope

- Conceptual and early preliminary design of a space mission.
- Mission objectives, stakeholder needs, and constraints.
- Concept of operations (CONOPS).
- Mission and orbit analysis at an appropriate preliminary-design fidelity.
- Payload and spacecraft architecture.
- Ground-segment and operations concepts.
- Functional decomposition and requirement allocation.
- Mass, power, data, link, and other preliminary budgets.
- Interfaces between major system elements.
- Trade studies, assumptions, risks, and design decisions.
- Reliability, availability, maintainability, safety, and verification considerations.
- Formal reviews and human approval of a design baseline.
- Reproducible scenarios for evaluating agent performance.

### 3.2 Out of scope for the initial product

- Detailed mechanical, electrical, thermal, or flight-software design.
- Manufacturing, procurement, or actual supplier contracting.
- Flight certification or assurance of mission feasibility.
- Autonomous commanding or control of a real spacecraft.
- Replacement of human engineering authority.
- Handling classified or export-controlled information.
- High-fidelity launch, trajectory, thermal, structural, radiation, or RF simulation in the MVP.

## 4. Guiding principles

1. **Model before conversation:** the shared engineering model is the source of truth; chat is an explanation and coordination mechanism.
2. **Tools before arithmetic:** accepted quantitative results must come from deterministic, versioned calculations.
3. **Evidence before confidence:** agents must expose what is known, derived, estimated, assumed, conflicting, or unknown.
4. **Authority is explicit:** each agent may propose broadly but may approve only within its assigned authority.
5. **No silent consensus:** disagreement, dissent, and unresolved issues remain visible until explicitly resolved.
6. **Human baseline authority:** only the human mission owner may approve the final baseline in the MVP.
7. **Everything is traceable:** every model mutation and accepted decision must be attributable and replayable.

## 5. Users and agent roles

### 5.1 Human roles

| Role | Responsibilities |
|---|---|
| Mission Owner | Supplies the mission brief, constraints, priorities, and approval decisions. |
| Engineering User | Inspects and edits requirements, architectures, analyses, and decisions. |
| Evaluator | Runs controlled scenarios and compares agent performance. |
| Administrator | Configures models, tools, permissions, limits, and integrations. |

### 5.2 Initial agent team

| Agent | Primary objective | Authority | Required outputs |
|---|---|---|---|
| Mission & Science Agent | Maximize mission value within stated constraints. | Propose and prioritize stakeholder needs; cannot approve technical feasibility. | Objectives, success criteria, observation needs, mission priorities. |
| Systems Engineering Agent | Maintain an integrated and consistent mission design. | Allocate requirements, coordinate trades, propose integrated baselines; cannot self-approve a review. | System model, requirement tree, architecture, interfaces, budgets, open issues. |
| Mission Analysis Agent | Establish a feasible mission profile and operational geometry. | Approve its analysis results when produced by validated tools. | Candidate orbits, coverage, access, eclipse, lifetime, and mission-phase results. |
| Payload Agent | Define a payload concept that satisfies mission objectives. | Propose payload parameters and constraints. | Payload concept, performance estimates, resource demands, calibration and data products. |
| Spacecraft Bus Agent | Define a platform capable of supporting the payload and mission. | Propose subsystem design and resource allocations. | Power, AOCS, OBC/CDH, thermal, propulsion, structure, and accommodation concepts. |
| Ground & Operations Agent | Ensure the mission can be commanded and its data delivered. | Propose ground architecture and operational constraints. | TT&C concept, ground coverage, operations concept, data processing and staffing assumptions. |
| Independent Review Agent | Challenge feasibility, evidence, traceability, and risk. | Raise findings and block a baseline with unresolved critical findings; cannot alter the design directly. | Review findings, evidence challenges, verification gaps, risk assessment. |

For the MVP, the Mission & Science responsibilities may be combined, and subsystem specialties may be grouped under one Spacecraft Bus Agent. Later releases may split the bus into dedicated Power, Thermal, AOCS, Propulsion, Avionics, Structures, and Communications agents.

## 6. System context

Mission Foundry shall contain the following logical capabilities:

- Human workspace and dashboard.
- Agent orchestrator and workflow engine.
- Versioned shared engineering model.
- Requirement, architecture, interface, and budget services.
- Sandboxed deterministic engineering tools.
- Evidence and source repository.
- Review and approval service.
- Event log, replay, evaluation, and observability services.
- Report and data export service.

External dependencies may include LLM providers, public engineering references, orbital-data services, and validated engineering libraries. The core domain model shall not depend on one LLM provider.

## 7. Functional requirements

Priority uses **Must**, **Should**, and **Could**. “Must” requirements define the intended MVP unless explicitly marked Post-MVP.

### 7.1 Mission definition

| ID | Requirement | Priority | Verification |
|---|---|---:|---|
| MF-MIS-001 | The system shall allow a user to create a mission from a natural-language brief. | Must | Demonstration |
| MF-MIS-002 | The mission record shall include a name, mission statement, target or operating domain, objectives, stakeholders, constraints, success criteria, schedule assumptions, and cost assumptions. | Must | Inspection |
| MF-MIS-003 | The system shall distinguish mandatory constraints from preferences and optimization objectives. | Must | Test |
| MF-MIS-004 | The system shall identify missing, ambiguous, conflicting, and non-verifiable statements in the mission brief. | Must | Test |
| MF-MIS-005 | The system shall request human clarification when an ambiguity could materially change the architecture. | Must | Demonstration |
| MF-MIS-006 | The system shall allow the user to accept an explicitly labelled assumption instead of answering a clarification question. | Must | Demonstration |
| MF-MIS-007 | The system shall represent quantities using explicit units and preserve their original input values. | Must | Test |
| MF-MIS-008 | The system should support reusable mission templates, initially including an Earth-observation CubeSat mission. | Should | Demonstration |
| MF-MIS-009 | The system could support planetary, lunar, communications, navigation, science, and in-orbit demonstration mission templates. | Could | Demonstration |
| MF-MIS-010 | The user shall be able to archive a saved mission, remove it from the active list, list archived missions and restore one to the active list. Archiving shall require an explicit user action and shall preserve its model history and baseline exports without permanent deletion. | Must | Demonstration |
| MF-MIS-011 | Archive and restore actions shall be revision-checked and audited. Archived missions shall reject engineering mutations until restored, while history and approved exports remain readable. Restoration shall preserve workflow phase, pause state and pending proposal usability. | Must | Test |

### 7.2 Agent definition and orchestration

| ID | Requirement | Priority | Verification |
|---|---|---:|---|
| MF-AGT-001 | Every agent shall have a versioned definition containing its role, objective, responsibilities, authority, constraints, required inputs, required outputs, and permitted tools. | Must | Inspection |
| MF-AGT-002 | The orchestrator shall assign work according to dependencies in the engineering workflow rather than invoking every agent indiscriminately. | Must | Test |
| MF-AGT-003 | An agent shall receive the relevant current model state and referenced artifacts, not rely solely on the conversation transcript. | Must | Test |
| MF-AGT-004 | Agent outputs that modify the design shall use schema-valid structured proposals. Proposals that advance a workflow stage shall match the current phase, authorized role and permitted operation contents at submission and acceptance. | Must | Test |
| MF-AGT-005 | The system shall reject malformed or unauthorized model mutations without corrupting the current model. | Must | Test |
| MF-AGT-006 | The system shall record the originating agent, model, agent-definition version, timestamp, inputs, tool calls, and result for every agent run. | Must | Inspection |
| MF-AGT-007 | Agents shall be able to accept, challenge, counter-propose, or request clarification on another agent's proposal. | Must | Demonstration |
| MF-AGT-008 | The orchestrator shall prevent an agent from approving an artifact for which it is the sole author when independent review is required. | Must | Test |
| MF-AGT-009 | The Systems Engineering Agent shall coordinate integration conflicts but shall preserve dissenting positions in the decision record. | Must | Demonstration |
| MF-AGT-010 | The user shall be able to pause, resume, stop, or redirect an active design run. | Must | Demonstration |
| MF-AGT-011 | The user shall be able to approve, reject, edit, or request revision of an agent proposal. | Must | Demonstration |
| MF-AGT-012 | The orchestrator shall enforce configurable limits for iteration count, elapsed time, token usage, and monetary cost. | Must | Test |
| MF-AGT-013 | The system shall detect repeated proposal cycles and escalate them as an unresolved deadlock. | Should | Test |
| MF-AGT-014 | The system should support parallel agent work when tasks are independent and merge results through conflict-checked proposals. | Should | Test |
| MF-AGT-015 | The platform should support multiple LLM providers through a provider-neutral adapter. | Should | Inspection |

### 7.3 Shared engineering model

| ID | Requirement | Priority | Verification |
|---|---|---:|---|
| MF-MDL-001 | The system shall maintain one authoritative, versioned engineering model for each mission. | Must | Inspection |
| MF-MDL-002 | The model shall support objectives, requirements, functions, logical elements, physical components, interfaces, parameters, budgets, claims, evidence, assumptions, analyses, alternatives, decisions, issues, risks, verification items, agents, and baselines. | Must | Test |
| MF-MDL-003 | Every model object shall have a stable identifier, type, lifecycle state, owner, creation time, modification time, and revision. | Must | Test |
| MF-MDL-004 | Relationships between model objects shall be typed and bidirectionally navigable. | Must | Test |
| MF-MDL-005 | Model changes shall be performed as atomic transactions. | Must | Test |
| MF-MDL-006 | The system shall retain the complete before-and-after history of every accepted model mutation. | Must | Test |
| MF-MDL-007 | The system shall prevent deletion from silently removing traceability links or historical evidence. | Must | Test |
| MF-MDL-008 | All user-interface views and generated reports shall derive from the same authoritative model revision. | Must | Test |
| MF-MDL-009 | The system shall identify stale downstream objects when an upstream assumption, requirement, parameter, analysis or other engineering design object changes. Approved replacements shall route affected design content through impact review and dependent calculations through recalculation, regardless of the proposal label. | Must | Test |
| MF-MDL-010 | The system should support branches for competing architecture alternatives. | Should | Demonstration |
| MF-MDL-011 | The system should allow comparison and controlled merging of model branches. | Should | Demonstration |

### 7.4 Requirements engineering

| ID | Requirement | Priority | Verification |
|---|---|---:|---|
| MF-REQ-001 | Each requirement shall include a stable ID, statement, rationale, source, level, owner, priority, status, verification method, and parent or originating need. | Must | Test |
| MF-REQ-002 | The system shall support derivation, decomposition, allocation, satisfaction, and verification relationships. | Must | Test |
| MF-REQ-003 | The system shall maintain bidirectional traceability from mission objectives to system and subsystem requirements. | Must | Test |
| MF-REQ-004 | The system shall detect orphan requirements and objectives without supporting requirements. | Must | Test |
| MF-REQ-005 | The system shall flag requirements that are ambiguous, compound, solution-biased, internally conflicting, or not verifiable. | Must | Test |
| MF-REQ-006 | The system shall distinguish a requirement from a design decision, assumption, objective, and explanatory note. | Must | Test |
| MF-REQ-007 | Agents shall provide a rationale when deriving or changing a requirement. | Must | Inspection |
| MF-REQ-008 | A requirement shall not become approved solely because it was generated by an agent. | Must | Test |
| MF-REQ-009 | The user shall be able to manually create and edit requirements while preserving history. | Must | Demonstration |
| MF-REQ-010 | The system should calculate requirement coverage and traceability-completeness metrics. | Should | Test |
| MF-REQ-011 | A requirement shall optionally carry a structured quantitative criterion consisting of a supported measured output, an inclusive upper or lower comparison, and a finite nonnegative threshold with compatible units. Compatible units shall be converted explicitly; incompatible units and unsupported metrics shall be rejected. | Must | Test |
| MF-REQ-012 | The system shall evaluate each quantitative criterion separately for each architecture candidate using a recorded deterministic analysis output. Each result shall link to the requirement and available evidence and record the criterion, actual value and unit, evaluation revision, evidence revision, and analysis source revision. | Must | Test |
| MF-REQ-013 | Requirement check status shall be separate from requirement approval and shall be pass, fail, stale, or unverified. Missing, failed, or incompatible evidence shall be unverified. Changes to a requirement or its dependent calculation inputs shall invalidate existing evidence; recalculation shall refresh the check. | Must | Test |
| MF-REQ-014 | A failing or stale must-priority criterion shall block candidate selection and baseline approval. Conceptual approval may retain unverified requirements and failed lower-priority criteria only as explicitly recorded outstanding obligations, without asserting mission feasibility. | Must | Test |
| MF-REQ-015 | Users shall be able to add, revise, or remove a quantitative criterion through the reviewed requirement-edit workflow, inspect per-candidate results and evidence, and retain prior checks in immutable baseline exports. Removing a criterion shall leave the requirement unverified. | Must | Demonstration |
| MF-REQ-016 | Owners shall be able to inspect requirement readiness, record immutable clarification questions and replies, and propose supported measurable criteria with explicit scope and justification through separate human approval. Suggestions shall identify their source and shall not invent thresholds. | Must | Test |
| MF-REQ-017 | Formalized requirements shall distinguish partial from owner-assessed full criterion coverage. Unanswered current clarification questions shall prevent full coverage; partial coverage shall not verify a whole requirement merely because a numeric check passes. Statement or criterion changes shall invalidate the scope assessment. | Must | Test |
| MF-REQ-018 | Users shall be able to request bounded AI-assisted clarification of one accepted requirement: a Mission task identifies questions, a Systems task selects a source-backed criterion, and a separate reviewer recommends submission or further clarification. Unanswered questions shall pause progression; no agent shall invent quantitative targets or claim full coverage. | Must | Test |
| MF-REQ-019 | Requirement assistance shall preserve source statements, owner answers, criterion provenance, agent exchanges, checkpoints and cumulative usage reservations. Submission shall require unchanged sources and a favorable separate review, create only a partial-coverage proposal, and require separate human approval. Interrupted or failed calls shall not retry automatically. | Must | Test |
| MF-REQ-020 | Users shall be able to explicitly run remaining requirement-agent tasks until owner clarification or independent review is required. Execution shall be exclusively claimed, bounded to one task sequence, and stop on pause, cancellation, failure, changed sources or exhausted budgets. No automatic retry, submission or approval shall occur. Expired checkpoints shall support explicit recovery without repeating completed work; potential live-call charges shall require acknowledgement only when a task outcome is uncertain. | Must | Test |
| MF-REQ-021 | Owners shall be able to request a bounded decomposition of one accepted requirement into independently reviewable child requirements. Child statements shall be traceable to the parent or explicit owner answers; quantitative criteria shall use source-backed values. Missing targets, applicability and unresolved obligations shall remain explicit. | Must | Test |
| MF-REQ-022 | A decomposition shall require independent review and separate human approval before children are created. Approval shall revalidate the source parent and exact reviewed child set, preserve parent identity and content, retain parent-child links and source evidence, and recalculate existing candidate checks. Child checks shall not automatically verify or replace the parent. | Must | Test |
| MF-REQ-023 | The system shall provide revision-bound advisory requirement quality and traceability findings with affected IDs, exact wording excerpts where applicable and suggested review actions; it shall distinguish heuristic warnings from verification evidence and preserve mission state. | Must | Test |
| MF-REQ-024 | The workbench shall let owners filter quality findings and navigate affected requirements for clarification or reviewed correction; findings shall refresh with mission revisions and shall not automatically edit, approve or verify requirements. | Must | Demonstration |
| MF-REQ-025 | Owners shall be able to propose replacement parent requirement/objective links with rationale and before/after inspection through separate human approval; the system shall reject empty, duplicate, missing, inactive, wrong-kind and circular parent links at submission and acceptance, preserving other relationships and history. | Must | Test |
| MF-REQ-026 | Accepted parent-link changes shall reset criterion scope to partial, retain the criterion and original decomposition provenance, invalidate dependent evidence and use the existing impact-review/recalculation workflow without automatically verifying any parent or child. | Must | Test |
| MF-REQ-027 | Owners shall be able to propose a new requirement with a stable generated ID, statement, rationale, declared source, level, priority, planned verification method and one to twenty same-mission parent requirements/objectives. A separate human decision shall be required before the requirement enters the accepted model. | Must | Test |
| MF-REQ-028 | Manually created requirements shall start without an asserted calculator criterion and with partial, unresolved verification scope. Approval shall invalidate existing concept selection and require recalculation when analyses exist; rejection/challenge shall leave the accepted requirements unchanged and historical baseline exports shall remain immutable. | Must | Test |
| MF-REQ-029 | Owners shall be able to propose, inspect and separately approve replacement responsibility allocations from requirements to active same-mission functions/components, including removal of all allocations, while preserving parent links, other relations and provenance. Invalid, duplicate or inactive targets shall be rejected at submission and acceptance. | Must | Test |
| MF-REQ-030 | The workbench shall show current/proposed allocations, target state and incoming requirements, with advisory missing/invalid/stale allocation findings. Allocation changes shall require renewed partial criterion scope and the existing impact/recalculation process; allocation shall not imply satisfaction, verification or candidate-specific applicability. | Must | Demonstration |
| MF-REQ-031 | The system shall provide a revision-bound, read-only requirement traceability view showing direct parents, reachable originating objectives, ancestor requirements, explicit responsibility functions, direct components and component paths through functions, with cycle-safe structural findings. Parent allocations and legacy declarations shall not be inferred as explicit assignments. | Must | Test |
| MF-REQ-032 | Owners shall be able to filter traceability rows, inspect referenced records and export the complete report as JSON or CSV for the displayed revision without modifying mission or baseline state. Exported reports shall distinguish structural reachability from satisfaction/verification, and CSV cells shall be protected against formula interpretation. | Must | Test |
| MF-REQ-033 | The mission owner shall be able to propose one mission-wide verification plan per accepted requirement and revise it through separate human approval. Each plan shall identify the requirement and its revision, method, verification level, success criterion, required evidence, responsible person or role, review milestone and rationale. Rejection or challenge shall preserve the previously accepted plan. | Must | Test |
| MF-REQ-034 | The workbench shall distinguish unplanned, planned and outdated requirements, filter unresolved candidate checks, and retain prior plans for reassessment when requirements change. Plan approval shall preserve calculation results, concept selection and outstanding obligations. Historical revisions and baseline exports shall retain the recorded plan. | Must | Test |
| MF-REQ-035 | The system shall calculate revision-specific coverage across accepted and stale requirements. It shall count each requirement once per metric, distinguishing structurally complete traces, current approved plans, approved evidence, current assessments, blocking assessment findings and recorded check outcomes for each concept. Missing, stale or invalid calculation evidence shall never count as a pass. | Must | Test |
| MF-REQ-036 | Owners shall be able to filter coverage gaps, combine filters with traceability search, inspect blocking assessment findings and open verification planning for the selected requirement. Filters shall preserve the revision-wide totals and complete JSON and CSV exports. Viewing coverage shall leave mission state and verification conclusions unchanged. | Must | Demonstration |

Requirement coverage (v0.35) uses all active requirements as the denominator, including those awaiting review. When there are none, the workbench explains how to start and omits percentages. A complete trace connects a requirement to an originating objective and an explicitly assigned component directly or through a function, with no structural warnings. A current assessment covers the exact approved source revisions, even when disputed. An open critical assessment finding or one awaiting resolution acceptance counts against its requirement even after the underlying assessment changes. These measures describe separate aspects of the design and confer no approval or verification credit.

Verification planning scope (v0.31) covers intended work across the reference concepts. The owner may choose analysis, test, inspection, demonstration or review at mission, system, subsystem or component level. The responsible party and milestone are descriptive. A plan neither runs a test nor supplies evidence. Missing or outdated plans are advisory. Existing approval gates still apply, including resolution of pending proposals before baselining.

Traceability explorer scope (v0.30): active accepted/stale requirements are shown with transitive parent/objective reachability and explicit requirement-to-function/component plus function-to-component links. Direct assignments and two-hop component paths remain distinct. The view is mission-level and does not infer candidate scope, inherited allocations, satisfaction, verification, semantic completeness or physical adequacy. It reports cycles and invalid/stale references without mutating the graph. JSON includes explicit edges and record labels/states; CSV is a requirement-row summary. Exports contain all rows in the displayed revision, regardless of UI filters; historical snapshots are available through the revision query parameter.

Requirement responsibility allocation (v0.28) supports zero to twenty explicit `allocated_to` links from an existing requirement to accepted/stale Function or Component records. Shared reference architecture records imply mission-level responsibility only; per-candidate allocations and function-to-component allocation editing remain outside this slice. Declaring an assignment is not evidence that the target can satisfy the requirement. Removing an assignment remains a separately reviewed change. Reassessment references current parent/target context and previously unresolved obligations; previous formalization and provenance remain in revision history.

Manual requirement creation (v0.27) is an owner-authored addition to an existing mission with accepted/stale parent requirements or objectives. Source text is a declaration, not independently validated evidence. Each proposal adds one new requirement and is gated by current revision, pending proposals, archive and baseline state. Criterion definition and full-scope assessment use the existing separate formalization workflow after creation; no numeric target is inferred. General mission/objective creation and semantic sufficiency checking are not included.

Reviewed parent editing (v0.26) supports one to twenty same-mission parent IDs per requirement, through the existing design-change workflow. Only accepted/stale requirements and objectives can be selected; a proposal's complete resulting graph is validated again on acceptance. New or changed links may not introduce or depend on a cycle. Legacy unchanged links do not block unrelated edits. Original decomposition metadata remains historical provenance, while current `derives_from` links define the edited hierarchy. No allocation, satisfaction or general relationship editor is included.

Requirement quality checks (v0.25) are deterministic and advisory. They inspect active accepted/stale requirements and objectives for missing or invalid derivation links, circular requirement derivations, unsupported objectives, normalized duplicate statements, selected ambiguous terms/conjunctions, unsupported calculator criteria and partial/outdated/unassessed criterion scope. Wording findings are heuristics with possible false positives. General semantic conflicts, solution bias and completeness are not established. Reports do not modify approval, verification or baseline evidence.

Owner-guided formalization scope (v0.21): owner-guided clarification and existing metric registry only; no model calls or general requirement derivation. Literal acquisition-to-delivery deadlines can be suggested with their source phrase. Up to ten clarification threads per requirement revision are retained as immutable notes and replies. Full coverage is an explicit owner assessment of the complete statement, not independent semantic verification or certification. Existing criteria without scope metadata retain legacy checking behavior and are labeled unassessed. Unsupported obligations remain unresolved.

AI-assisted scope (v0.22): a separate manually advanced workflow supports one requirement per run, using simulation or three separate OpenAI-compatible provider calls (Mission, Systems and independent reviewer). Criteria are selected from an existing accepted criterion, a literal delivery deadline or an explicit structured owner input. Free-text answers are context, never automatically converted into targets. Owner answers and reviewer findings are retained in the run. Up to three answer/revision rounds and ten task attempts share explicit cost/token/time limits. Two-minute task leases fence late responses and permit explicit recovery; unknown live-call outcomes retain reservations and require acknowledgement before retry. Submission always proposes partial coverage. Semantic adequacy, full requirement derivation and automatic multi-requirement orchestration remain outside this slice.

Progression scope (v0.23): “Run until owner action” executes at most three remaining role tasks in one explicitly requested background sequence. It stops before collecting answers or submitting a proposal. Manual task execution remains available when no automatic claim exists. Pause and cancellation stop scheduling and fence automatic in-flight responses, including a rapid pause/resume; resume and owner answers never restart progression. A two-minute execution lease is renewed when each task starts. Explicit recovery preserves a completed question/review checkpoint and does not require a charge acknowledgement if no call was in flight. Server restarts do not automatically restart work; general job scheduling remains deferred.

Decomposition scope (v0.24): the existing requirement-agent workflow can propose two to five children of one accepted/stale parent. Statements are exact quotations from the parent or recorded owner answers, rather than unconstrained generated text. Criteria can only reference the existing source-backed catalogue. Each child inherits parent priority, has partial coverage and explicit unresolved obligations, and links to its parent and run evidence. One approved child set per parent is supported; editing existing children uses the normal owner workflow. Simulation separates a literal acquisition-to-delivery deadline from the preceding obligation; other statements require live mode. Independent review assesses omissions and applicability, but completeness is not guaranteed. No aggregation of child passes, automatic parent verification, replacement of the parent or general hierarchical requirement synthesis is claimed.





Quantitative verification scope for version 0.2: the initial metric registry covers allocated mass, average power load, orbit energy margin, eclipse battery margin, daily data generation, daily downlink capacity, orbital period, and eclipse duration. A criterion applies to both reference candidates. The owner must ensure that the chosen metric actually verifies the requirement statement; requirement prose is not automatically interpreted or rewritten. Daily capacity does not verify acquisition-to-user latency, mass does not verify a deployer envelope, and preliminary calculations do not establish flight qualification. Existing requirements receive no inferred numerical criteria. Signed calculated margins are permitted; the supported requirement thresholds are nonnegative. The registry can grow as validated calculators become available.

### 7.5 Architecture and interfaces

| ID | Requirement | Priority | Verification |
|---|---|---:|---|
| MF-ARC-001 | The system shall represent mission, system, segment, spacecraft, subsystem, and component decomposition. | Must | Test |
| MF-ARC-002 | The system shall represent functional and physical architectures separately and link allocated functions to physical elements. | Must | Test |
| MF-ARC-003 | The system shall represent interfaces with endpoints, exchanged items, direction, protocol or medium, constraints, and ownership. | Must | Test |
| MF-ARC-004 | The system shall detect unallocated required functions and components with no justified function. | Must | Test |
| MF-ARC-005 | The system shall detect incomplete, incompatible, or contradictory interface definitions. | Must | Test |
| MF-ARC-006 | The agents shall generate at least two materially different architecture candidates before concept selection, unless the user explicitly waives alternatives. | Must | Demonstration |
| MF-ARC-007 | Every architecture candidate shall identify its driving assumptions, expected benefits, disadvantages, major risks, and resource estimates. | Must | Inspection |
| MF-ARC-008 | The system shall generate synchronized functional, physical, and interface views from the model. | Must | Demonstration |
| MF-ARC-009 | The system should generate an initial interface-control document from accepted model data. | Should | Demonstration |
| MF-ARC-010 | Point-to-point data interfaces shall support explicitly approved sender and receiver endpoint roles, protocol names, sender peak rate and receiver capacity, with validated compatible rate units. Missing protocol/rate values shall be representable without substituting assumed performance. | Must | Test |
| MF-ARC-011 | The system shall record deterministic checks for distinct resolvable component endpoints, consistent sender/receiver roles, matching declared protocol names, and sender peak rate not exceeding receiver capacity. Evidence shall include source revisions, declared inputs, endpoint states, check reasons, and pass/fail/unverified/stale status. Missing or invalid evidence shall not produce a pass. | Must | Test |
| MF-ARC-012 | Interface-contract edits shall use the reviewed design-change workflow and invalidate dependent checks and decisions. Recalculation shall refresh evidence. Known failed or stale interface checks shall block concept selection and baseline approval; unverified interfaces shall be identified as outstanding in a conceptual baseline. Historical baselines shall remain immutable. | Must | Test |
| MF-ARC-013 | The workbench shall show interface checks, evidence and editable data contracts, hiding stale conclusions. It shall distinguish declared protocol/rate compatibility from electrical, timing, packet-format, power, mechanical and thermal verification, and shall not infer numeric limits or protocol compatibility from narrative text or unrelated budgets. | Must | Demonstration |
| MF-ARC-014 | Owners shall be able to propose explicit function-to-component allocation links with rationale through separate approval, including removal and reviewed adoption of legacy declarations. The system shall restrict this owner edit to allocation fields, preserve other function content and validate target kind/state at submission and acceptance. | Must | Test |
| MF-ARC-015 | The workbench shall show functions and assigned components, incoming function links and advisory unallocated/invalid/stale findings. Approved function allocation changes shall invalidate dependent content and reset affected requirement scope to partial before impact review and recalculation; no performance or satisfaction claim shall be inferred from assignment alone. | Must | Test |

Interface control document scope (v0.36, MF-ARC-009). The owner can preview and download a printable draft for the displayed revision and download a draft for a saved baseline. The document identifies the source mission, revision and baseline where applicable. It lists accepted interfaces, owners, endpoint identities and revisions, exchanged items, direction, medium, constraints and approved contract fields with their original units. Missing declarations remain explicit. Stale interfaces are flagged separately. The document shows recorded checks and open review items, withholds superseded results, and grants no verification credit. Generating it leaves mission history unchanged.

Functional allocation scope (v0.29): zero to twenty explicit component targets per existing function. Existing `allocated_element` values remain visible as legacy declarations until reviewed; they do not count as explicit links and are removed when the owner approves an allocation edit. Records remain shared across candidates. Read-only diagnostics inspect structural links, not functional adequacy, physical feasibility, complete justification or candidate-specific applicability. Human function edits are limited to these allocations.

### 7.6 Engineering analyses and budgets

| ID | Requirement | Priority | Verification |
|---|---|---:|---|
| MF-ANL-001 | Accepted quantitative results shall be produced or checked by a deterministic engineering tool, not accepted solely from free-form LLM output. | Must | Test |
| MF-ANL-002 | Each analysis run shall record tool name and version, input parameters and units, assumptions, execution time, output values and units, warnings, errors, and originating model revision. | Must | Test |
| MF-ANL-003 | Re-executing an unchanged deterministic analysis with the same tool version and inputs shall produce the same result. | Must | Test |
| MF-ANL-004 | The system shall validate dimensional compatibility and explicitly convert compatible units. | Must | Test |
| MF-ANL-005 | The system shall support preliminary mass, power, energy, data-volume, and communications-link budgets. | Must | Demonstration |
| MF-ANL-006 | Each budget shall show allocations, estimates, margins, totals, limits, and compliance status. | Must | Test |
| MF-ANL-007 | The system shall identify exceeded limits and negative margins as engineering conflicts. | Must | Test |
| MF-ANL-008 | Analysis failures or missing inputs shall produce an explicit unknown or invalid result rather than a fabricated estimate. | Must | Test |
| MF-ANL-009 | The system shall preserve uncertainty ranges or confidence intervals where the source data supports them. | Must | Test |
| MF-ANL-010 | The system should perform sensitivity analysis for user-selected design parameters. | Should | Demonstration |
| MF-ANL-011 | The system should support preliminary orbit, coverage, access-window, eclipse, and mission-lifetime calculations. | Should | Demonstration |
| MF-ANL-012 | The system could later integrate high-fidelity domain tools without changing the core model schema. | Could | Inspection |
| MF-ANL-013 | The system shall support preliminary circular-orbit propagation over a rotating spherical Earth using accepted altitude, inclination, ascending node, orbital phase, relative-epoch Earth angle, bounded horizon and sampling resolution. Target point coordinates, ground-station coordinates, ground-footprint diameter and station elevation mask shall be explicitly editable and validated. | Must | Test |
| MF-ANL-014 | The analysis shall record sampled target observation windows, observed target fraction, within-horizon gaps, observed start-to-start revisits, station visibility windows and network contact duration without double-counting simultaneous station visibility. Missing repeated observations shall leave revisit unknown. | Must | Test |
| MF-ANL-015 | Coverage and access results shall disclose finite-horizon censoring, sampling uncertainty, missed-short-pass risk and model assumptions. Geometric contact opportunities shall not verify end-to-end delivery latency, regional coverage or usable communications capacity. Link-budget contact assumptions shall remain separately approved. | Must | Inspection |
| MF-ANL-016 | The workbench shall display a sampled ground track and per-site windows with calculation evidence. Approved geometry/input changes shall stale dependent access results, checks and decisions; recalculation shall refresh them. Historical baselines shall remain immutable, and legacy missions shall explicitly approve any newly introduced coverage inputs. | Must | Demonstration |
| MF-ANL-017 | The system shall simulate a declared target-window product workload through bounded onboard storage, FIFO transmission over unioned station windows, and explicitly approved onboard, ground-processing and dissemination delays. Product size shall use the approved payload rate, duty fraction and compression. Transmission shall use link rate times efficiency only with nonnegative recorded RF margin. Overflow shall explicitly record dropped products. | Must | Test |
| MF-ANL-018 | Delivery evidence shall record per-product acquisition, completed downlink and delivery times, latency, pending/dropped state, queue history and data conservation totals. It shall disclose finite-horizon censoring, access sampling, assumed station availability, fixed-delay parallel ground processing and the distinction from continuous daily data budgets. | Must | Test |
| MF-ANL-019 | Explicitly approved maximum-delivery-latency criteria shall evaluate every modeled product: dropped, late or overdue pending products fail; absent, truncated or otherwise incomplete evidence cannot pass. Results shall remain conditional on recorded workload assumptions and shall not certify operational performance. Failed required criteria shall block selection and baseline approval. | Must | Test |
| MF-ANL-020 | The workbench shall display delivery outcomes and evidence for each candidate. Relevant edits shall stale delivery evidence and dependent checks/decisions. Legacy missions shall explicitly approve new delivery assumptions; historical baselines shall remain immutable. | Must | Demonstration |
| MF-ANL-021 | The system shall support bounded, one-parameter delivery sensitivity studies for onboard storage, downlink rate, onboard delay, ground-processing delay and dissemination delay. Each study shall compare 2–15 distinct unit-bearing trial values with a reference calculation anchored to current valid delivery evidence and a specified mission revision. | Must | Test |
| MF-ANL-022 | Each trial shall recalculate affected data and RF evidence before delivery simulation. Downlink-rate changes shall affect RF margin as well as transmission rate. Trials shall preserve finite-horizon unknowns, drops and overdue products in deadline conclusions; invalid trials shall not be presented as successes. | Must | Test |
| MF-ANL-023 | Sensitivity studies shall be read-only, including when run on a saved baseline. Optional exploratory deadlines and comparisons with accepted delivery criteria shall not alter approved inputs, verification conclusions, mission revisions or baseline contents. Applying a trial value shall use the normal design-edit review workflow. | Must | Test |
| MF-ANL-024 | The workbench shall show reference/trial outcomes, source revision and limitations and allow JSON export containing trial inputs and calculation evidence. Unsaved results shall clear on changed settings, mission or revision; stale responses shall not appear as current studies. The UI shall disclose that unsaved studies are temporary until saved or exported. | Must | Demonstration |
| MF-ANL-025 | The system shall allow named sensitivity studies to be saved as immutable, mission-scoped records containing calculation evidence, request settings, creation time, source revision and baseline identity. Saving shall recompute evidence from the specified current source rather than trust client-supplied results, and shall reject stale revisions and archived missions. | Must | Test |
| MF-ANL-026 | Saved studies shall survive application reloads and remain available after source-design changes or mission archiving. Saving shall not change mission revisions, approved inputs, verification conclusions or baseline contents. A versioned database migration shall preserve existing mission data and enforce append-only study storage. | Must | Test |
| MF-ANL-027 | The workbench shall retrieve and compare saved studies, label historical source revisions, expose source settings and unknown/invalid outcomes, warn when source designs or study settings differ, and export saved evidence as JSON. Delayed responses shall not populate another mission's view. | Must | Demonstration |
| MF-ANL-028 | The system shall allow a valid saved sensitivity trial to create a design-change proposal for its single varied input. The trial quantity and parameter shall be resolved from mission-scoped stored evidence, not supplied by the caller. Equivalent unchanged values, invalid trials, stale revisions, pending proposals, archived missions and immutable baselines shall be rejected. | Must | Test |
| MF-ANL-029 | Trial proposals shall require current valid delivery evidence and unchanged recorded calculation inputs relative to the study reference. Baseline reopening alone may preserve eligibility. Changed assumptions shall require a new study. Proposals shall record source-study identity, original source revision, trial index, candidate, parameter and before/after values. | Must | Test |
| MF-ANL-030 | The workbench shall preview the current and proposed input, collect a rationale and submit the change through existing review controls. Accepted inputs shall remain unchanged until approval. Approval shall invalidate dependent evidence and require recalculation; rejection shall preserve the design. Saved study evidence and historical baselines shall remain immutable, and trial deadline outcomes shall not be copied as approved verification results. | Must | Demonstration |

Preliminary access scope for version 0.4: one shared circular orbit and nadir-centred circular surface footprint for the two reference candidates; up to 12 target points and 8 hypothetical sea-level stations. Latitude/longitude use signed angles. Supported altitude is 100–2000 km; duration is 1 minute–7 days, step 1–60 seconds, and runs are capped at 100,000 midpoint samples. The relative epoch is set by an explicit initial Earth rotation angle and is not a calendar-date ephemeris. Network daily contact is a horizon-normalized average, not a guaranteed daily minimum. A target with no sampled windows has a gap equal to the horizon; this is a censored observation, not an infinite revisit or proof of permanent inaccessibility. The optimistic wait from observed-window starts to later network visibility remains unknown if any such observation has no following contact in the horizon. It omits transmission duration, contention, queues, processing and delivery. Perturbations, eccentricity, terrain, weather, illumination, pointing/scheduling, RF acquisition and booked station availability remain outside this preliminary model. Full regional coverage, mission lifetime and operational delivery-latency verification remain deferred.

### 7.7 Evidence, assumptions, and claims

| ID | Requirement | Priority | Verification |
|---|---|---:|---|
| MF-EVD-001 | Every substantive engineering claim shall be classified as verified fact, calculated result, engineering estimate, analogy, assumption, proposal, or unknown. | Must | Test |
| MF-EVD-002 | A claim based on a source shall link to the exact source and, where possible, the relevant page, section, table, or data item. | Must | Inspection |
| MF-EVD-003 | A calculated claim shall link to the corresponding analysis run. | Must | Test |
| MF-EVD-004 | An assumed value shall include an owner, rationale, impact, confidence, and validation plan. | Must | Test |
| MF-EVD-005 | The system shall preserve contradictory sources and flag the associated claim as disputed. | Must | Test |
| MF-EVD-006 | An agent shall explicitly report missing evidence instead of inventing a citation or source. | Must | Test |
| MF-EVD-007 | Changing or invalidating evidence shall mark dependent claims and decisions as potentially stale. | Must | Test |
| MF-EVD-008 | Imported text shall be treated as untrusted content and shall not be allowed to redefine agent instructions or permissions. | Must | Security test |
| MF-EVD-009 | The owner shall be able to propose a source record for a current approved verification plan. Each record shall contain the source and version, location, excerpt or data reference, provenance, access date, trust assessment, finding against the success criterion and rationale. Approval shall be separate from submission and bound to the exact requirement and plan revisions. | Must | Test |
| MF-EVD-010 | The workbench shall identify approved plans with missing or conflicting evidence, retain all reviewed sources, and distinguish earlier revisions from current evidence. Recording evidence shall preserve calculated checks, concept selection and outstanding obligations. Baseline exports shall retain the recorded sources and their revision links. | Must | Test |
| MF-EVD-011 | Owners shall be able to propose and separately approve a criterion assessment with rationale, limitations and a follow-up action. The service shall bind the claim to the exact requirement, plan and complete set of current approved evidence revisions, derive its conclusion from their findings and revalidate the proposal at approval. | Must | Test |
| MF-EVD-012 | The workbench shall identify outstanding and disputed assessments, show the sources reviewed and preserve earlier assessments when evidence or scope changes. Approval shall leave calculated checks, outstanding obligations and concept selection unchanged. Revision history and baseline exports shall retain the recorded assessment. | Must | Test |

Verification assessments (v0.33) summarize owner findings for one mission-wide plan criterion. At least one current source is required. Opposing findings yield a disputed conclusion even if other findings are inconclusive. Otherwise any inconclusive finding makes the assessment inconclusive. Unanimous support or contradiction yields supported or contradicted respectively. These labels describe the recorded findings only. They confer no independent fact status or verification credit.


Verification evidence scope (v0.32) covers owner-entered references for mission-wide plans. Owners classify each source as supporting, contradicting or inconclusive. A conflict requires at least one supporting and one contradicting record for the same current plan revision. The application preserves both accounts. It does not retrieve documents, assess source authenticity, infer semantic contradictions, or close verification obligations.


### 7.8 Trade studies and decisions

| ID | Requirement | Priority | Verification |
|---|---|---:|---|
| MF-TRD-001 | The system shall represent a trade study with alternatives, evaluation criteria, criterion weights, assumptions, analysis references, scores, sensitivities, and recommendation. | Must | Test |
| MF-TRD-002 | Trade criteria and weights shall be visible and editable by the user before final selection. | Must | Demonstration |
| MF-TRD-003 | Agents shall be able to challenge an alternative, criterion, weight, assumption, or result. | Must | Demonstration |
| MF-TRD-004 | The system shall distinguish the agent recommendation from the human decision. | Must | Test |
| MF-TRD-005 | Every accepted design decision shall include context, considered alternatives, rationale, approving authority, consequences, and linked evidence. | Must | Test |
| MF-TRD-006 | Rejected alternatives and dissenting agent opinions shall remain available in the historical record. | Must | Inspection |
| MF-TRD-007 | A change that invalidates a decision premise shall reopen or flag the decision for review. Concept selection shall be blocked while proposals are pending, preserving their reviewed target revision. | Must | Test |
| MF-TRD-008 | The system should support Pareto views for multi-objective trades. | Should | Demonstration |

### 7.9 Conflict management and design reviews

| ID | Requirement | Priority | Verification |
|---|---|---:|---|
| MF-REV-001 | The system shall represent conflicts and review findings as first-class objects with severity, owner, status, affected items, proposed resolution, and due or review point. | Must | Test |
| MF-REV-002 | Conflicts shall be creatable by agents, users, rules, and failed engineering constraints. | Must | Test |
| MF-REV-003 | Critical findings shall block baseline approval until resolved, downgraded with rationale, or explicitly waived by the human Mission Owner. | Must | Test |
| MF-REV-004 | The Independent Review Agent shall have read access to the complete proposed baseline and shall not modify it directly. | Must | Security test |
| MF-REV-005 | A review shall use explicit entry criteria, checks, findings, actions, and exit criteria. | Must | Test |
| MF-REV-006 | The MVP shall support a Mission Concept Review and a Preliminary Design Review–style gate. | Must | Demonstration |
| MF-REV-007 | The user shall be able to resolve, reject, waive, reopen, and close a finding while preserving its history. | Must | Demonstration |
| MF-REV-008 | The system shall present unresolved disagreements and the arguments of each relevant discipline to the human decision-maker. | Must | Demonstration |
| MF-REV-009 | The Mission Owner shall be able to raise a finding against a current approved verification assessment, recording the issue, severity, responsible person or role, review point and proposed resolution. The system shall retain the original criterion, conclusion and assessment revision. | Must | Test |
| MF-REV-010 | The system shall preserve each assessment finding and its action history across evidence and assessment changes. A critical finding shall block approval while open or awaiting resolution acceptance, including after reopening. Only an accepted resolution or explicit, justified owner waiver shall clear this block. Baseline decisions shall record each finding's ID, severity and state. | Must | Test |

### 7.10 Baselines and configuration management

| ID | Requirement | Priority | Verification |
|---|---|---:|---|
| MF-CFG-001 | The user shall be able to create an immutable named baseline from a selected model revision. | Must | Test |
| MF-CFG-002 | A baseline shall contain its model revision, requirements, architectures, analyses, assumptions, decisions, risks, findings, and generated artifacts. | Must | Test |
| MF-CFG-003 | Baseline approval shall require an explicit human action. | Must | Test |
| MF-CFG-004 | The system shall display the differences between two model revisions or baselines. | Must | Demonstration |
| MF-CFG-005 | The system shall allow a user to return to an earlier revision by creating a new revision based on it; immutable history shall remain intact. | Must | Test |
| MF-CFG-006 | Generated artifacts shall identify the source baseline and generation time. | Must | Inspection |
| MF-CFG-007 | The user shall be able to choose two saved baselines from the same mission, inspect directional added/removed/changed objects and field-level before/after values, and filter by object type or text. Requirements, inputs, calculation results, decisions, proposals and mission summary changes shall be included. | Must | Demonstration |
| MF-CFG-008 | Baseline comparison shall preserve stored values and units without recalculation or mutation. It shall offer an explicit option to include audit timestamps and revision provenance, distinguish missing fields from null values, and display a no-differences state. Results from an earlier selection or another mission shall not be displayed as the current comparison. | Must | Test |

Baseline comparison scope for version 0.3: comparisons use immutable, mission-scoped snapshot exports. The default view omits entity/model revision and creation/modification timestamps, plus calculation timestamps, elapsed time and recorded source/evaluation revision fields. All other stored content remains eligible for display, including additions and removals. Typed relationship sets ignore ordering; other arrays retain their recorded order. A change of numerical representation or unit is displayed as stored, even if physically equivalent. Revision replay continues to compare a historical revision with the current working model; the detailed field comparison added here is for two saved baselines.

### 7.11 User interface

| ID | Requirement | Priority | Verification |
|---|---|---:|---|
| MF-UI-001 | The primary dashboard shall summarize mission objectives, design maturity, budget margins, active agents, open conflicts, critical risks, and current review status. | Must | Demonstration |
| MF-UI-002 | The application shall provide dedicated views for mission definition, requirements, architecture, interfaces, budgets, analyses, evidence, decisions, risks, reviews, and agent activity. | Must | Demonstration |
| MF-UI-003 | The user shall be able to trace any displayed requirement, claim, parameter, or decision to its upstream and downstream relationships. | Must | Demonstration |
| MF-UI-004 | The interface shall clearly distinguish accepted model data from pending agent proposals. | Must | Demonstration |
| MF-UI-005 | The interface shall clearly distinguish calculated values, sourced facts, estimates, assumptions, and unknowns. | Must | Demonstration |
| MF-UI-006 | The user shall be able to inspect the rationale, evidence, tool outputs, objections, and approval state of any proposal or decision. | Must | Demonstration |
| MF-UI-007 | The user shall be able to filter and search model objects by ID, text, type, owner, status, agent, and lifecycle state. | Must | Demonstration |
| MF-UI-008 | The interface shall provide live progress without requiring a page refresh during an active design run. | Must | Demonstration |
| MF-UI-009 | The user shall be able to compare architecture alternatives and baselines side by side. | Must | Demonstration |
| MF-UI-010 | Diagrams and summary tables shall remain synchronized with the authoritative model. | Must | Test |
| MF-UI-011 | Critical actions such as approving a baseline or waiving a critical finding shall require clear confirmation and shall not be represented by ambiguous icon-only controls. | Must | Usability test |
| MF-UI-012 | All essential workflows shall be keyboard accessible and shall provide visible focus, descriptive labels, sufficient contrast, loading states, empty states, and actionable error states. | Must | Usability test |
| MF-UI-013 | The initial interface shall be optimized for desktop engineering work and remain usable on tablet-sized displays. | Should | Usability test |
| MF-UI-014 | The system should provide an interactive mission and spacecraft visualization linked to model elements. | Should | Demonstration |

### 7.12 Reports, import, and export

| ID | Requirement | Priority | Verification |
|---|---|---:|---|
| MF-IO-001 | The system shall export the complete mission model in a documented machine-readable format. | Must | Test |
| MF-IO-002 | The system shall export requirements, budgets, interfaces, assumptions, risks, findings, and decisions to human-readable Markdown and CSV where applicable. | Must | Test |
| MF-IO-003 | The system shall generate a mission concept report from an approved baseline. | Must | Demonstration |
| MF-IO-004 | The generated report shall include scope, CONOPS, requirements, architecture, analyses, budgets, assumptions, trades, risks, findings, and traceability summary. | Must | Inspection |
| MF-IO-005 | The system shall import a previously exported mission model without losing identifiers or relationships. | Must | Round-trip test |
| MF-IO-006 | The system should provide a documented API for model queries, proposals, workflow control, and exports. | Should | Inspection |
| MF-IO-007 | The system could later support SysML v2 or another standard systems-engineering exchange format. | Could | Demonstration |

### 7.13 Replay and evaluation

| ID | Requirement | Priority | Verification |
|---|---|---:|---|
| MF-EVL-001 | The system shall preserve an ordered event log of user actions, agent actions, tool executions, proposals, decisions, and model changes. | Must | Test |
| MF-EVL-002 | The user shall be able to replay a completed design run and inspect the model state at each recorded step. | Must | Demonstration |
| MF-EVL-003 | The system shall support named, versioned evaluation scenarios with fixed briefs, constraints, injected conflicts, tool versions, and expected checks. | Must | Test |
| MF-EVL-004 | An evaluation run shall report requirement coverage, traceability completeness, unresolved conflicts, constraint violations, unsupported accepted claims, tool failures, elapsed time, token usage, and estimated cost. | Must | Test |
| MF-EVL-005 | The system shall distinguish deterministic calculation reproducibility from nondeterministic LLM behavior. | Must | Inspection |
| MF-EVL-006 | The system should allow two agent configurations or model versions to be compared on the same scenario. | Should | Demonstration |
| MF-EVL-007 | The system should detect when an agent cites nonexistent evidence, exceeds its authority, or accepts an unsupported numerical result. | Should | Test |

### 7.14 Agent collaboration and progress monitoring

The user shall be able to understand who is doing what, why agents are interacting, what evidence supports their proposals, and where human intervention is needed. This capability accompanies a genuine design-agent loop: agents interpret the brief, request missing information, generate structured proposals beyond the fixed reference template, invoke validated engineering tools, review one another's proposals, and revise them in response to constraints and findings. Human approval remains required for accepted design changes and baselines.

Implementation boundary (2026-10-16): the original reference workflow remains scripted, with optional LLM rationale refinement. A separate collaboration slice with manual tasks or bounded server-side automatic progression now supports Payload and Bus & Ground duty-cycle proposals or bounded data-system alternatives, deterministic data/link evaluation, separate Systems assessment, gated submission and human approval. Its live mode uses structured model-generated values; simulation is explicitly labeled and uses no model calls. Durable events, task progress, filters, a recorded-exchange interaction graph, cancellation and stale-source rejection support this bounded loop. The graph links roles and directed exchanges to timeline evidence; broader dependency and unresolved-disagreement modeling remain incomplete. Challenged proposals and blocked negotiations support up to three human-requested revision rounds with recorded feedback, optional minimum duty constraints, fresh tool evaluation and superseded prior proposals. Free-text feedback is sent to live models; simulation only applies the numeric constraint. An explicitly started background runner completes one round and stops at review, pause, cancellation or failure. Systems review now records a structured submit/revise/clarify recommendation and evidence-linked findings, with a separate model call in live mode and explicit rules-based simulation. Durable task checkpoints now support explicit recovery after lease expiry, preserving completed evidence and fencing late responses. Unknown live-call outcomes require acknowledgement before retry preparation. New runs enforce whole-run estimated cost/token limits and an elapsed-time window, with persisted reservations and per-task usage display. General mission design, automatic durable job scheduling and broader clarification/replanning remain incomplete; broader MF-COL requirements retain partial status in traceability.

| ID | Requirement | Priority | Verification |
|---|---|---:|---|
| MF-COL-001 | The system shall display each agent's role, assigned task, current status and source mission revision. Statuses shall distinguish waiting, working, running a tool, reviewing, blocked, awaiting human approval, completed and failed work. | Must | Demonstration |
| MF-COL-002 | The system shall record task starts, completions, failures, tool executions, proposals, review requests, objections and decisions as structured events with stable identifiers, timestamps and mission/task correlation. | Must | Test |
| MF-COL-003 | Each collaboration exchange shall identify its sender, recipient, affected design objects and purpose, and link replies or follow-up actions to the originating request. | Must | Test |
| MF-COL-004 | The workbench shall present a live collaboration timeline with filters by agent, task, event type and design object. | Must | Demonstration |
| MF-COL-005 | The workbench shall show concise explanations of recorded actions and decisions, with links to applicable assumptions, calculations, sources and proposed changes. | Must | Demonstration |
| MF-COL-006 | The workbench shall distinguish proposed changes from accepted design data and simulated or recorded-fixture activity from actual model and tool execution. | Must | Test |
| MF-COL-007 | The workbench shall show disagreements, competing alternatives and unresolved questions, including their effect on task progress and review readiness. | Must | Demonstration |
| MF-COL-008 | Waiting or blocked work shall identify the unmet dependency, the reason work cannot proceed and the agent or human role able to resolve it. | Must | Test |
| MF-COL-009 | The user shall be able to pause future work, challenge proposals, provide clarification, and approve or reject changes through the existing authority and approval rules. The interface shall distinguish a requested pause from any already-running work that has not stopped. | Must | Test |
| MF-COL-010 | Collaboration activity shall survive refreshes and reconnects without lost or duplicated displayed events, and support historical replay without modifying the current design. Historical activity shall be distinguishable from live activity. | Must | Test |
| MF-COL-011 | The system shall identify agent work based on outdated mission revisions and prevent stale results from being silently accepted. It shall show when review, replanning or recalculation is required. | Must | Test |
| MF-COL-012 | The system should display execution duration, token usage, and estimated or provider-reported cost when available, identifying the basis and marking unavailable values as unknown. | Should | Test |
| MF-COL-013 | The workbench should provide an agent interaction graph showing active dependencies, requests and unresolved disagreements, with navigation to their recorded events and affected design objects. | Should | Demonstration |
| MF-COL-014 | Before submitting a newly generated duty-cycle collaboration proposal, Systems shall separately assess the mission goal, owner feedback, discipline proposals and recorded calculations, returning a bounded submit/revise/clarify recommendation with evidence-linked advisory or blocking findings. Live mode shall use a separate review call; simulation shall be explicitly identified and shall not claim interpretation of free text. | Must | Test |
| MF-COL-015 | Review shall not override failed deterministic gates, the owner minimum, stale-source rejection or human approval. Blocking recommendations and malformed reviews shall prevent submission. Review evidence shall persist, and subsequent explicitly requested rounds shall receive the prior assessment. Existing historical proposals shall not be retroactively represented as independently reviewed. | Must | Test |
| MF-COL-016 | Bounded collaboration shall persist a checkpoint before each task and atomically commit its result, completed-task list and next stage. Following interruption, the owner shall be able to recover the unfinished task after lease expiry without rerunning completed tasks or altering their evidence/history. Recovery shall check revision, source validity, checkpoint consistency, workflow authority and attempt limits; expired or superseded workers shall not publish late results. | Must | Test |
| MF-COL-017 | The workbench shall expose interrupted execution and recovery blockers without starting work. Recovery of an interrupted live model call with an unknown outcome shall require recorded owner acknowledgement of possible duplicate charges. Recovery shall not itself execute a task, approve changes, reset attempt limits or automatically replay provider requests. | Must | Test |
| MF-COL-018 | New bounded collaborations shall accept finite cost, token and elapsed-time limits for the whole run. Before each task, admission shall include persisted usage and a conservative live-call reservation. Exhaustion shall stop progression without executing the blocked task or accepting a design change. Overdue results shall not publish design changes. Limits and reservations shall survive retries, revisions, recovery and process loss. | Must | Test |
| MF-COL-019 | The workbench shall display accounted and provider-reported token usage, estimated/reserved cost, attempts and recorded durations by agent/task and run, labeling missing usage and billing as unknown. Unknown outcomes shall retain conservative reservations. Legacy runs shall not be treated as having zero prior spending. The owner shall be warned as allowance is consumed; increasing a budget shall require an explicit new collaboration. | Must | Test |
| MF-COL-020 | The owner shall be able to start a bounded data-system study with immutable minimum/maximum observation duty, compression ratio and onboard storage in declared units. Payload and Bus & Ground shall each propose two or three distinct, strictly validated configurations within those bounds. Each option shall retain its rationale, source revision and deterministic data/link results, displayed separately from accepted inputs. | Must | Test |
| MF-COL-021 | Systems shall separately review the recorded alternatives and either select one passing Bus configuration, request revision or request clarification. Failed checks, an unmet owner minimum, malformed responses or selection of an ineligible option shall prevent submission. A selected configuration shall use the existing human approval and recalculation flow; review shall explicitly leave compression quality and storage hardware impacts unverified. Recovery, cancellation, stale-source checks and cumulative budgets shall apply across this study and its revision rounds. | Must | Test |
| MF-COL-022 | A cross-discipline alternatives study shall capture explicit, finite, nonnegative owner estimates for storage mass and power per capacity, active observation power and processing power per compression-ratio increment, with their source/applicability basis. It shall evaluate each configuration against data, link, mass, orbital energy and eclipse battery constraints using accepted source inputs and a declared incremental model. Missing assumptions or failed/invalid required checks shall prevent eligibility and Systems submission. | Must | Test |
| MF-COL-023 | The workbench shall display impact assumptions, mass/energy/battery margins and per-option blockers separately from accepted design data. A recommended configuration shall carry its corresponding data, mass and power changes in one human-reviewed proposal, so recalculation reproduces the evaluated budgets. Source-change rejection, recovery, revision history and cumulative budgets shall preserve this evidence. Preliminary modeled impacts shall not be presented as hardware qualification or whole-mission verification. | Must | Test |
| MF-COL-024 | Cross-discipline studies shall offer an explicit mission-requirement checking mode using captured accepted criteria and fresh option-local analysis evidence. Shared access geometry may be calculated once per stage when identical across alternatives; delivery shall be recalculated for each proposed payload configuration using its fresh RF result and accepted processing delays. Requirement results shall distinguish pass, fail and unverified, retain criterion, actual value and source revision, and never replace accepted verification records during exploration. | Must | Test |
| MF-COL-025 | With mission checks enabled, Systems shall submit only alternatives for which all mandatory requirements pass and required access/delivery inputs and calculations are available. Missing or unsupported criteria, missing evidence, unresolved finite-horizon delivery or absent observations shall not be treated as success. The workbench shall expose per-option blockers and evidence; live agents shall receive the recorded requirement comparisons. Source changes, recovery, revision history, human approval and subsequent recalculation shall preserve existing safeguards. | Must | Test |

Mission-check scope for version 0.20: the optional “Check mission requirements” mode is restricted to cross-discipline studies. It checks all accepted/stale requirements using the existing closed metric registry, including access, delivery and resource outputs. Every Must requirement must pass; unsupported narrative Must requirements therefore block this mode rather than being silently waived. At least one mandatory requirement is required. Advisory failures and unknowns remain visible without automatically blocking submission. Source orbit, target/station geometry and delivery delays remain fixed. Access is shared within a stage; each alternative gets a fresh delivery simulation. Stages are bounded to 3,000 target-window product cases across their alternatives. Finite sampled geometry, incomplete horizons and conceptual processing assumptions do not establish operational guarantees. Existing studies without this option keep their original scope, explicitly labeled in the UI.

Cross-discipline scope for version 0.19: a separate optional study extends the data-system loop with owner-supplied incremental coefficients and their basis. Accepted mass/power budgets are assumed to include the accepted data configuration. Only increases incur additional modeled costs; reductions receive no savings credit. Processing workload scales as duty × (compression − 1). Added active observation/processing loads conservatively coincide with the entire eclipse. Coefficients and source inputs are fixed for the run, and changes require a new study. Data-only and historical studies are not retroactively qualified by these checks. Compression quality, thermal behavior, hardware cost/qualification, and arbitrary architectural coupling remain outside this bounded model.

Alternatives scope for version 0.18: the existing five tasks support an optional data-system study varying duty fraction, compression ratio and storage capacity together. Each discipline supplies two or three options; tools calculate daily data, storage margin and downlink capacity. Systems can recommend only a passing Bus option. The UI compares both sets and identifies the selected configuration. Simulation uses explicit sampling and a highest-passing-duty selection rule; live mode uses three separate structured model calls. Bounds remain fixed across clarification and recovery; changing them requires a new study. These calculations do not establish image quality, science adequacy, storage mass/power/cost/qualification or whole-mission feasibility. General architecture search and automatic convergence remain deferred.

Budget scope introduced in version 0.17: bounded collaboration uses owner-configured run limits, an immutable wall-clock deadline including pauses/downtime, and a ledger reserved atomically before each task. Live calls reserve 29,120 tokens at a recorded configured maximum EUR rate; valid usage replaces the reservation and unknown outcomes retain it. Failed preflights may therefore retain an unused reservation. The UI warns at 80% of token/cost allowance; full-call admission may block earlier. Provider invoices, hard termination of in-flight requests and mission/account-wide budgets remain outside scope. Legacy runs without complete accounting require cancellation and a new run for further execution.

Recovery scope for version 0.16: the five-task duty collaboration uses persisted 120-second task/execution leases and explicit owner recovery. Completed results, review boundaries and prior rounds survive reconnection or worker loss. Historical runs without leases use recorded start timestamps; missing timestamps require cancellation. Lease expiry cannot prove that a remote call stopped, and exactly-once provider execution/billing is not promised. Worker clocks must be synchronized; tasks exceeding the lease are interrupted. Automatic restart scheduling and generalized workflow recovery remain deferred. New bounded collaborations also have cumulative estimated budgets as described below.

Progress shall be expressed through engineering milestones, task completion, evidence availability and explicit blockers. A percentage shall only be shown when its denominator and completion rules are defined; activity volume alone shall not imply design maturity or verified feasibility. For example, “three of five input groups approved; link analysis blocked by missing station assumptions” is an acceptable progress explanation.

Displayed collaboration shall come from actual recorded events, not fabricated conversations or decorative activity indicators. Explanations shall summarize actions, evidence and decisions without exposing private model chain-of-thought, API credentials or authentication tokens. Simulated acceptance fixtures shall be visibly labeled and shall not be presented as evidence of live LLM collaboration.

The implementation shall provide orchestration events and durable task/exchange identities alongside the first genuine design-agent loop. Reusing the existing Agent activity view or revision notifications alone does not satisfy these requirements. The initial implementation should deliver the agent team view, collaboration timeline and milestone/blocker summary together; the interaction graph is a subsequent Should-priority capability.

Acceptance scenario:

1. Payload proposes an observation configuration linked to the mission brief and approved assumptions.
2. A validated engineering tool identifies a downlink constraint violation and records its inputs, outputs and source revision.
3. Bus & Ground requests a revision or proposes an alternative; the timeline links this exchange to the failed constraint and Payload's proposal.
4. Systems compares the options, preserving competing arguments and uncertainty.
5. Independent Review raises a finding with linked evidence and an explicit effect on review readiness.
6. The user inspects the evidence, supplies any required clarification, and approves a revised proposal. Proposed values remain separate from accepted design data until approval.
7. Refreshing, reconnecting and replaying preserve the exchanges and their connection to the resulting design without mutating it. A concurrent source-revision change marks affected work outdated and prevents silent acceptance; tool failure and missing evidence remain visible rather than appearing as completion.

Automated orchestration and UI tests may use clearly labeled mocked or recorded model responses without paid API calls. Verification records shall distinguish these tests from any separately executed live-provider integration run.

## 8. Non-functional requirements

### 8.1 Reliability and data integrity

| ID | Requirement | Priority |
|---|---|---:|
| MF-NFR-REL-001 | A failed agent or tool execution shall not corrupt the last valid model revision. | Must |
| MF-NFR-REL-002 | Retrying an operation shall not create duplicate accepted proposals or model objects. | Must |
| MF-NFR-REL-003 | The system shall validate persisted model data against a versioned schema. | Must |
| MF-NFR-REL-004 | The system shall provide recoverable checkpoints during long-running workflows. | Must |
| MF-NFR-REL-005 | File-backed local SQLite storage shall allow committed writes while readers retain consistent snapshots, bound waits for write contention, and return an actionable retry response when lock waits expire. Competing mission updates shall retain optimistic revision checks and atomic history. Saved-study insertion shall check source revision and archive state under the same write transaction. | Must |

### 8.2 Auditability and reproducibility

| ID | Requirement | Priority |
|---|---|---:|
| MF-NFR-AUD-001 | Every state-changing action shall record actor, timestamp, reason, request, outcome, and affected object revisions. | Must |
| MF-NFR-AUD-002 | Audit records and approved baselines shall be immutable through normal application operations. | Must |
| MF-NFR-AUD-003 | Recorded runs shall remain replayable even when the current agent definitions have changed. | Must |
| MF-NFR-AUD-004 | Prompt templates, model identifiers, tool versions, and configuration used in a run shall be versioned. | Must |

### 8.3 Performance and scalability

| ID | Requirement | Priority |
|---|---|---:|
| MF-NFR-PER-001 | Normal model browsing and filtering operations should respond within two seconds for a mission containing 10,000 model objects, excluding external model calls. | Should |
| MF-NFR-PER-002 | The MVP shall support at least six active role agents within one mission workflow. | Must |
| MF-NFR-PER-003 | Long-running agent and analysis tasks shall execute asynchronously and expose progress and cancellation. | Must |
| MF-NFR-PER-004 | The system should support multiple missions without mixing their data or agent context. | Should |

### 8.4 Security and permissions

| ID | Requirement | Priority |
|---|---|---:|
| MF-NFR-SEC-001 | The system shall enforce least-privilege access for users, agents, engineering tools, and external integrations. | Must |
| MF-NFR-SEC-002 | Agent-generated code or tool input shall execute only in an isolated environment with explicit resource and network limits. | Must |
| MF-NFR-SEC-003 | Secrets shall not be stored in prompts, engineering artifacts, logs, or exported mission models. | Must |
| MF-NFR-SEC-004 | External documents and retrieved content shall be isolated from system and agent-control instructions. | Must |
| MF-NFR-SEC-005 | The system shall require authentication before access to non-public mission data. | Must |
| MF-NFR-SEC-006 | The system shall prevent one mission workspace from accessing another mission's private artifacts. | Must |

### 8.5 Explainability and usability

| ID | Requirement | Priority |
|---|---|---:|
| MF-NFR-UX-001 | The system shall expose concise human-readable explanations for recommendations, conflicts, and decisions. | Must |
| MF-NFR-UX-002 | The user shall never need to inspect raw LLM prompts to understand why a design item was accepted. | Must |
| MF-NFR-UX-003 | Errors shall state what failed, what data was affected, and what the user can do next. | Must |
| MF-NFR-UX-004 | Agent uncertainty and unresolved engineering uncertainty shall be visible and not represented as certainty. | Must |

### 8.6 Maintainability and extensibility

| ID | Requirement | Priority |
|---|---|---:|
| MF-NFR-MNT-001 | Agent definitions, domain tools, workflow definitions, and report templates shall be replaceable without modifying the core model. | Must |
| MF-NFR-MNT-002 | The system shall use versioned interfaces between orchestration, model, tool, and presentation layers. | Must |
| MF-NFR-MNT-003 | Core model validation, calculations, permissions, and lifecycle transitions shall have automated tests. | Must |
| MF-NFR-MNT-004 | Database migrations shall preserve historical model revisions and audit records. | Must |

### 8.7 Observability and cost control

| ID | Requirement | Priority |
|---|---|---:|
| MF-NFR-OBS-001 | The system shall record structured logs and traces across an end-to-end agent workflow. | Must |
| MF-NFR-OBS-002 | The user shall be able to inspect latency, failures, retry count, token use, and estimated model cost by agent and run. | Must |
| MF-NFR-OBS-003 | The system shall warn the user before a run exceeds a configurable cost or iteration threshold. | Must |
| MF-NFR-OBS-004 | Personally identifiable information and secrets shall be redacted from operational telemetry. | Must |

## 9. Core domain objects

The minimum shared model should contain the following entities:

| Entity | Essential fields |
|---|---|
| Mission | ID, name, statement, lifecycle phase, owner, current revision, current baseline. |
| Objective | Statement, stakeholder, priority, measure of success, parent objective. |
| Requirement | Statement, rationale, source, level, priority, owner, status, verification method. |
| Function | Inputs, outputs, performance, allocated element, linked requirements. |
| Component | Type, parent, functions, parameters, interfaces, maturity, supplier or analogy if applicable. |
| Interface | Endpoints, exchanges, direction, medium/protocol, constraints, owner, status. |
| Parameter | Name, value/range, unit, uncertainty, source, applicability, status. |
| Budget | Type, entries, allocation, estimate, margin policy, total, limit, compliance. |
| Claim | Statement, classification, confidence, evidence, owner, lifecycle state. |
| Evidence | Source identity, location, excerpt or data reference, provenance, access date, trust assessment. |
| Assumption | Statement, rationale, owner, impact, confidence, validation plan, status. |
| AnalysisRun | Tool/version, inputs, outputs, warnings, model revision, reproducibility information. |
| Alternative | Architecture branch, assumptions, benefits, drawbacks, risks, linked trade study. |
| Decision | Context, alternatives, rationale, authority, consequences, evidence, state. |
| Issue/Finding | Severity, owner, affected objects, proposed resolution, lifecycle state. |
| Risk | Cause, event, consequence, likelihood, severity, mitigation, residual risk. |
| VerificationPlan | Requirement ID and revision, method, level, success criterion, required evidence, responsible party, review milestone, rationale and lifecycle state. |
| VerificationItem | Recorded verification check or obligation, with applicable subject, candidate, criterion, evidence and status. |
| AgentRun | Agent/version, model, context references, tool calls, proposal, result, cost. |
| Baseline | Name, immutable model revision, approval, contents, generated artifacts. |

## 10. Lifecycle states

### 10.1 Proposal

`Drafted → Submitted → Challenged → Accepted | Rejected | Superseded`

### 10.2 Requirement

`Proposed → Reviewed → Approved → Allocated → Verified`, with `Rejected`, `Deferred`, and `Retired` side states.

### 10.3 Issue or finding

`Open → Assigned → Resolution proposed → Resolved → Verified → Closed`, with a controlled `Waived` state.

For owner-raised assessment findings (v0.34), assignment occurs at opening. The owner can return a proposed resolution for revision or accept it, then record verification and closure separately. The owner can reject a noncritical open finding or explicitly waive an open finding or proposed resolution. Resolved, verified, closed, rejected and waived findings can be reopened. Each action records the actor, time, revision, resulting state and rationale. These decisions grant no verification credit to the requirement.

### 10.4 Mission design

`Brief → Needs defined → Candidate concepts → Selected concept → Review → Baselined`

State transitions shall be explicit, authorized, and recorded. An agent shall not silently treat a proposal as accepted merely by referring to it in a later response.

## 11. MVP definition

### 11.1 Recommended reference mission

The first controlled scenario should be a **12U Earth-observation CubeSat for wildfire detection and monitoring in low Earth orbit**, with defined targets for ground sampling distance, swath, revisit time, alert latency, mission lifetime, budget, and rideshare constraints.

This scenario exercises payload sizing, orbital coverage, power generation, eclipse energy balance, pointing, onboard storage, downlink capacity, ground-station access, thermal assumptions, and competing mission priorities without requiring a high-fidelity interplanetary trajectory model.

### 11.2 MVP capabilities

The MVP shall include:

- One mission workspace and one reference mission template.
- Six active roles: Mission & Science, Systems Engineering, Mission Analysis, Payload, Spacecraft Bus, and Independent Review. Ground/Operations may be a seventh role or combined with the bus for the first iteration.
- A structured shared model stored persistently.
- Natural-language mission brief ingestion and clarification.
- Objective and requirement generation with human approval.
- At least two architecture candidates.
- Deterministic mass, power/energy, data-volume, and simple link-budget tools.
- Explicit proposals, objections, conflicts, and decisions.
- One formal concept review.
- Human-approved immutable baseline.
- Dashboard, requirements, architecture, budgets, conflicts, evidence, decisions, and agent-run views.
- Complete event log and replay.
- Markdown, CSV, and machine-readable model export.

### 11.3 Explicitly deferred from MVP

- Detailed thermal-node or structural finite-element analysis.
- High-fidelity trajectory optimization.
- Real supplier catalogues or procurement workflows.
- Full SysML import/export.
- Multi-user real-time editing.
- Automated detailed subsystem design.
- A photorealistic or engineering-grade 3D spacecraft model.
- Autonomous approval of the mission baseline.

## 12. MVP end-to-end acceptance scenario

The MVP is accepted when the following scenario can be completed:

1. A user creates the reference mission from an incomplete natural-language brief.
2. The system identifies material ambiguities and either obtains clarification or records approved assumptions.
3. Agents derive a traceable objective and requirement hierarchy.
4. Agents create at least two meaningfully different mission or spacecraft concepts.
5. Deterministic tools calculate mass, power/energy, data, and link budgets for each candidate.
6. The scenario introduces at least one genuine cross-disciplinary conflict, such as payload duty cycle causing a negative eclipse-energy margin or data production exceeding downlink capacity.
7. The responsible agents identify the conflict, propose alternatives, and create a documented trade study.
8. The Systems Engineering Agent recommends an integrated concept while preserving dissent and uncertainty.
9. The Independent Review Agent finds at least one deliberately seeded traceability, evidence, or feasibility defect.
10. The design team resolves the finding and the reviewer verifies the resolution.
11. The human Mission Owner approves the selected concept and creates an immutable baseline.
12. The system generates a mission concept report and exports the full model.
13. A user can select any accepted quantitative value and trace it to its tool execution, inputs, units, source model revision, affected requirements, and resulting decision.
14. A user can replay the run and observe how the model evolved from brief to baseline.

The acceptance run fails if an unsupported numerical claim is accepted as authoritative, a critical finding remains unresolved without an explicit human waiver, or any accepted requirement or decision lacks an attributable source and history.

## 13. Suggested delivery roadmap

### Phase 0 — Foundations

- Define domain schema and lifecycle rules.
- Define agent contracts and authority matrix.
- Implement append-only events and versioned model mutations.
- Build one deterministic budget tool and validate the proposal workflow.

### Phase 1 — Vertical MVP

- Implement the reference mission workflow end to end.
- Add the six initial agents.
- Add mass, power/energy, data, and simple link budgets.
- Add core dashboard and review workflow.
- Generate and approve a first mission baseline.

### Phase 2 — Engineering depth

- Prioritize the first genuine design-agent loop with structured proposals, validated tool use, cross-agent review and revision, and human approval. Implement its agent team view, collaboration timeline and milestone/blocker progress together (MF-COL-001–012); follow with the interaction graph (MF-COL-013).
- Add orbit/coverage/access analysis.
- Split the spacecraft-bus role into subsystem agents.
- Add interface consistency, risk, FMEA, and verification planning.
- Add architecture branching and side-by-side trades.

### Phase 3 — Research and evaluation platform

- Add controlled scenario suites and seeded defects.
- Compare agent teams, prompts, models, and governance rules.
- Add quantitative quality and hallucination metrics.
- Publish reproducible benchmark runs.

### Phase 4 — Ecosystem integration

- Add standard systems-engineering exchange formats.
- Integrate higher-fidelity engineering tools.
- Support organizational and supplier agents with contractual interfaces.
- Connect an approved design baseline to a simulator such as ADSOP while keeping the projects independently usable.

## 14. Key risks and mitigations

| Risk | Consequence | Required mitigation |
|---|---|---|
| Agents confidently invent engineering facts | Plausible but unsafe design | Claim classification, evidence requirements, deterministic checks, independent review. |
| Agents agree too easily | Superficial consensus and missed defects | Conflicting objectives, explicit challenge actions, independent reviewer, seeded faults. |
| Endless debate | High cost without convergence | Iteration budgets, deadlock detection, escalation, human decision gates. |
| Conversation becomes the real state | Inconsistent artifacts and lost context | Schema-validated shared model as the sole source of truth. |
| LLM arithmetic errors | Invalid budgets | Deterministic unit-aware engineering tools for accepted calculations. |
| Upstream changes leave stale conclusions | Hidden inconsistency | Dependency graph and automatic stale-state propagation. |
| Scope grows to full spacecraft design | Project never reaches an MVP | One reference mission, grouped roles, preliminary fidelity, explicit deferred scope. |
| Attractive UI hides weak engineering | Portfolio demo lacks substance | Traceability, evaluation scenarios, exported artifacts, and measurable acceptance criteria. |
| Retrieved documents manipulate agents | Prompt injection or authority bypass | Treat sources as untrusted data and enforce tool/permission boundaries outside prompts. |

## 15. Definition of done for the first public release

The first public release is done when:

- the reference acceptance scenario passes automatically except for intentional human approvals;
- all Must requirements assigned to the release have tests or documented demonstrations;
- engineering calculations have unit tests against known cases;
- agent authority and schema violations are rejected by automated tests;
- a complete run can be replayed after the original agent session has ended;
- the generated report and exported model are internally consistent with the approved baseline;
- limitations and non-certification status are clearly documented;
- a new user can run the reference mission locally from documented setup instructions.

---

## Appendix A — Example mission brief

> Design a 12U CubeSat mission that detects and monitors wildfires over southern Europe. The mission should provide useful imagery within 30 minutes of acquisition, operate for at least two years, use a rideshare launch, and remain within a €12 million programme budget. Determine a plausible payload, orbit, spacecraft architecture, ground segment, operational concept, and preliminary engineering budgets. Explicitly identify assumptions and unresolved feasibility questions.

## Appendix B — Initial success metrics

| Metric | Initial target |
|---|---:|
| Accepted requirements with an originating objective or parent | 100% |
| Accepted quantitative claims linked to deterministic analyses | 100% |
| Accepted sourced claims with resolvable evidence | 100% |
| Critical findings open at baseline approval | 0, unless explicitly waived by the human Mission Owner |
| Budget categories with visible assumptions and margins | 100% of implemented categories |
| Unauthorized model mutations accepted | 0 |
| Seeded critical defects detected during review | 100% in the reference scenario |
| Complete run replay available | 100% of baselined runs |
