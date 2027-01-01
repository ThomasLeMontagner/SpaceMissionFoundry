# Mission Foundry

> **Disclaimer**
>
> _This application is developed primarily using AI-generated code, with human direction and review. Its purpose is to assess the capabilities and limitations of AI agents in collaborative space-mission design._
>
> _The software and its outputs are experimental. Automated tests and internal checks do not establish engineering validity or mission readiness. Any design, calculation, or recommendation requires independent validation by qualified engineers before operational use._

A local, model-centered conceptual mission engineering workbench. Six versioned discipline roles propose a wildfire-monitoring CubeSat concept, deterministic tools analyze approved inputs, and a human approves an immutable concept baseline.

The reference workflow supports resource budgets, preliminary coverage and ground access, conditional data delivery, quantitative requirement checks, verification planning and evidence review, declared data-interface checks, saved sensitivity studies, baseline comparison and reversible mission archiving. See [setup](#run-without-docker), the [workflow walkthrough](#demonstrate-the-vertical-workflow), and [scope and limitations](#scope-and-limitations).

## Agent collaboration

After reaching **Trade study**, open **Agent collaboration**, select a candidate and goal, and click **Start collaboration**. The default **Simulation** mode needs no API key. Click **Run until review** to execute the remaining tasks on the server, or **Run next task** for manual progression through Payload proposal, data/link calculations, Bus & Ground response, fresh calculations and independent Systems review before submission. The timeline records exchanges, evidence and task progress. The **Agent interaction graph** shows recorded connections and event counts: select a role or a numbered connection to filter its timeline evidence, then inspect the affected input or calculation. **Clear graph selection** restores the full timeline; other filters help inspect tasks or event types. Refreshing preserves recorded activity.

Choose **Observation duty only** for the original negotiation, or **Data-system alternatives** to compare two or three configurations per discipline. The latter exposes minimum/maximum duty fraction, compression ratio and storage capacity (decimal Gbit). These bounds remain fixed for the run. The comparison shows proposed inputs, daily data, storage margin, downlink capacity and check eligibility; Systems recommends one passing Bus option or requests revision. Compression image quality and storage mass, power, cost and qualification remain unverified. Simulation uses scripted proposals and real deterministic tools. Explicitly selecting **Live provider** lets the configured model generate the two discipline proposals and a separate Systems assessment. Deterministic gates still control whether submission is allowed. Review the proposed change and science trade-off through the usual approval controls. Accepted inputs remain unchanged until approval, which invalidates dependent results and requires recalculation. Automatic progression stops for approval, blockers, failures or competing proposals. Pause stops future tasks even if you quickly resume; an in-flight call may finish. Resume does not restart the runner: click **Run until review** again. Cancel discards an in-flight response.

For **Cross-discipline alternatives**, also enter storage mass (kg/Gbit), storage power (W/Gbit), additional observation active power (W), processing active power per compression-ratio increment (W), and an assumption basis. No coefficients are supplied by default; zero is an explicit no-increment assumption. These estimates add costs relative to accepted data/mass/power inputs, with no savings credit for reductions. Processing workload scales with duty × (compression − 1); additional active loads are assumed to coincide with the full eclipse. The comparison adds mass, orbital energy and battery margins plus blockers. All required budgets must pass before Systems may recommend an option. Approval applies the evaluated data, mass and power changes together. The coefficients remain fixed through revisions and recovery; start a new study to change them. Results are preliminary estimates, not hardware qualification.

In a cross-discipline study, enable **Check mission requirements (access and delivery)** to compare every option against accepted mission criteria. The requirement details show passed, failed or unverified outcomes, threshold, actual value and source revision. Access geometry is shared where inputs are identical; delivery is simulated separately for each proposed configuration. All mandatory requirements must pass. Missing accepted access/delivery inputs, narrative requirements without supported numeric criteria, late/dropped products and unresolved deadline evidence block recommendation. The reference scenario includes narrative Must requirements, so this stricter mode will initially block; review the requirement evidence and define appropriate supported criteria through the existing Design inputs approval flow where justified. Unsupported requirements remain outstanding—do not substitute unrelated metrics merely to make them pass. Changed requirements or input assumptions require a new study. These are exploratory results; accepted verification is refreshed only by the normal approval/recalculation workflow. Studies without this option explicitly state that mission requirements were not checked.

After a server interruption, the workbench offers **Resume from checkpoint** once the two-minute execution lease expires. Completed tasks and evidence are preserved. Recovery prepares the unfinished task; choose **Run next task** or **Run until review** to execute it. Retrying a live model call with an unknown outcome requires explicit acknowledgement because it may already have incurred a charge. Changed design inputs require a new collaboration. There is no automatic restart or provider replay. This bounded background runner is not a durable job queue or general autonomous mission designer. See [collaboration architecture and limits](docs/architecture/agent-collaboration.md).

Before starting, set **Estimated cost limit (EUR)**, **Token limit**, and **Execution window (seconds, including pauses)**. Defaults are €1, 100,000 tokens and one hour. These limits cover the whole collaboration, including revision rounds, retries and checkpoint recovery. **Run budget and usage** shows totals and a breakdown by agent/task. Live calls reserve 29,120 tokens at the configured maximum token price; valid provider-reported usage replaces the reservation. Missing results keep the full reservation, and billed charges remain unknown. A task that cannot fit is blocked before execution. Results arriving after the execution window expires cannot submit design changes. In-flight requests may still finish; this is not a billing or hard termination guarantee. Cancel a budget-blocked run and explicitly start a new collaboration to choose new limits. Legacy runs without a complete usage ledger must also be cancelled and restarted before executing further tasks.

To request a revision, **Challenge** the collaboration proposal, then use **Clarify and revise** in Agent collaboration. Enter feedback and optionally a minimum observation duty fraction (`0.035` means 3.5%). Click **Request revised proposal**, then choose **Run until review** or execute the five tasks individually. A revision round never starts automatically. Blocked negotiations can also be clarified. Earlier evidence is retained and the challenged proposal is superseded. Simulation applies the numeric minimum but does not interpret free text; live mode receives both the challenge reason and clarification. A result below the minimum or outside data/link limits is blocked. Up to three revision rounds are supported; approval remains a separate human action.

The **Systems review** panel shows the recommendation, findings and their recorded evidence. A **submit** recommendation creates a proposal for your consideration; **revise** or **clarify** stops the run without submitting a change. For a blocked review, click **Use Systems feedback** in **Clarify and revise**, edit or answer the request, and start a fresh round explicitly. Both discipline agents receive the prior assessment. Simulation records a rules-based advisory review and does not interpret free text. Live review is a separate call to the configured model, not a guarantee of correctness or independence between model providers. Legacy runs keep their original history and are labeled when no assessment was recorded.

## Delivery sensitivity studies

Open **Sensitivity analysis** after calculating delivery results to compare storage, downlink rate or processing-delay choices. Choose a candidate, vary one input, enter 2–15 distinct comma-separated values with compatible units, and run the study. An optional exploratory deadline highlights missed or unresolved deliveries without changing requirements. Studies work directly on saved baselines. Enter a **Study name** and click **Save study** to retain the evidence; use **Saved studies** below to reopen or compare two saved runs, or export JSON. Saving leaves your mission and baseline unchanged. Unsaved results are discarded when leaving the view or changing settings. See [sensitivity scope and limits](docs/architecture/sensitivity-analysis.md).

To use a saved study result, open it under **Sensitivity analysis → Saved studies**, then choose **Propose trial** beside the desired value. Reopen a baseline first if necessary. Review the current/proposed quantities, enter a rationale, and submit the proposal; the normal **Approve design change** step applies it and triggers recalculation. If the source assumptions have changed, run and save a new study before proposing its result. Saved evidence and old baselines remain unchanged.

## Data interface checks

Open **Interfaces** to inspect declared sender/receiver compatibility. Select **Inspect or edit interface contract → Edit interface data contract**, declare each endpoint's protocol and peak-rate/capacity limits, then submit and approve the change. Recalculation runs automatically while the workflow is running; if paused, resume to refresh the checks. Blank values remain unverified. Failed or stale checks block concept selection and baseline approval; unknown checks remain outstanding in a conceptual baseline. Reopen a baseline before editing. Existing missions may initially show “Checks have not been recorded”; define and approve a contract to record checks, leaving unknown specifications blank. These checks cover declared data compatibility, not physical hardware verification; [scope and evidence](docs/architecture/interface-checks.md).

### Generate an interface control document

After approving the architecture, open **Interfaces → Preview ICD** to inspect the interface control document for the displayed revision. **Download ICD (HTML)** saves a self-contained draft. Open it in a browser to print or save as PDF. You can generate the draft before approving a baseline.

The draft lists accepted interfaces, endpoint owners and revisions, exchanged items, constraints, declared protocols and rates, and the recorded check results. **Open review items** flags missing evidence, failures and stale inputs. Pending edits stay out of the document. For an older approved design, open **Baselines & replay**, choose **Load baseline history**, then use **Download … ICD** beside the saved baseline.

## Archive and restore saved missions

Use **Archive** beside a saved mission, or **Archive mission** inside its workspace, and confirm the action. It disappears from the active list. Select **Show archived missions** and **Restore** to bring it back. Archiving keeps the mission's workflow, pending proposals, history and immutable baseline exports; it does not permanently delete any data. Archived missions cannot be edited until restored. Both actions are recorded in history.

## Preliminary coverage and ground access

Open **Coverage & access** to view a sampled ground track, target observation windows, revisit observations, and ground-station visibility. New missions propose explicit coverage assumptions with their architectures. For an older mission without coverage inputs, reopen its baseline if necessary and select **Propose coverage inputs**, review the illustrative point targets and hypothetical station, and approve the proposal. The setup button is absent when those inputs already exist. The calculation uses altitude from the accepted orbit input group.

Use **Inspect or edit coverage inputs** to change inclination, orbit/relative-epoch angles, analysis horizon, sample step, footprint diameter, station elevation mask, or add/remove named targets and stations. Latitude and longitude accept negative values and degrees/radians. Approval invalidates dependent results; stale ground tracks stay hidden until recalculation. Three finite-horizon metrics are available in quantitative requirement checks: network contact, observed target fraction, and largest target gap.

This is a bounded circular-orbit, spherical-Earth geometry model. It assesses configured points, not full regional area coverage. Sampling can miss short passes; run a finer step to assess sensitivity. Daily contact is a horizon-average; it does not replace approved link-budget contact assumptions. Geometry alone does not verify delivery latency. The [method and limitations](docs/architecture/access-analysis.md) explain the assumptions and reference equations.

## Conditional data delivery

Open **Data delivery** for each candidate's onboard queue, contact-limited transmissions, processing delays and per-product delivery outcomes. New missions include delivery inputs in their architecture proposal. Older missions without those inputs show **Propose delivery inputs** after coverage inputs exist (reopen a baseline first). The button is absent when delivery inputs are already configured. Review and approve the illustrative delays, then recalculate. **Configure latency requirement** opens the requirement: explicitly set the maximum acquisition-to-delivery metric, `<=`, and a threshold such as `30 minute` if that is the intended requirement. Review affected design content when prompted. Prose alone does not set the deadline. Dropped or overdue products fail; pending, truncated or absent observations cannot produce a full-workload pass. See the [delivery model and limits](docs/architecture/delivery-analysis.md).

## Compare saved baselines

Open **Baselines & replay → Compare saved baselines**, choose the **From** and **To** snapshots, then select **Compare baselines**. Expand a changed object to see stored field values side by side. Filter by object type or search for a requirement, input, result or decision. Added and removed objects are included; comparison direction follows your selections.

Audit timestamps and revision provenance are hidden by default and can be included with the checkbox. Values retain their recorded units: comparison reports stored differences, not recalculated margins or physical equivalence. Comparing a baseline with itself shows no differences. This view reads immutable exports and does not restore or modify the working design.

## Quantitative requirement checks

Open a requirement and choose **Edit requirement**. Under **Quantitative verification**, select a measured output, an upper/lower comparison, and a threshold with units. Update the statement and rationale to match the criterion, then propose and approve the change. Complete any requested impact review; recalculation refreshes the per-candidate pass/fail/stale/unverified results. Open a result to inspect its recorded calculation evidence.

Supported outputs cover mass, power/energy margins, daily data and downlink capacity, orbit period/eclipse duration, geometric network contact, observed target fraction, largest sampled target gap, and maximum modeled acquisition-to-delivery latency. Compatible units such as grams and kilograms are converted. Missing or failed evidence remains unverified. Failed or stale must-priority criteria block selection and baseline approval; conceptual baselines explicitly retain outstanding obligations. Criteria do not replace resource-budget checks or infer meaning from prose. Mission requirements are not automatically assigned quantitative criteria, and earlier baseline exports remain unchanged.

## Run with Docker Compose

```bash
cp .env.example .env
docker compose up --build
```

Open [the workbench](http://localhost:5173). Compose runs PostgreSQL 16, applies Alembic migrations, and starts the API and React workbench. Only the frontend port is published, bound to localhost. The default mock workflow requires no API key. The development database password in Compose is public and local-only; do not deploy this configuration publicly. Compose configuration has been validated, but the full container build/start path has not been exercised; see the [validation record](docs/validation.md).

## Run without Docker

From this directory, Python 3.12+ and Node 22+:

```bash
python3 -m venv .venv
.venv/bin/pip install -r backend/requirements.lock
.venv/bin/pip install --no-deps -e backend
npm ci --prefix frontend
cd backend
../.venv/bin/alembic upgrade head
../.venv/bin/uvicorn app.api.main:app --host 127.0.0.1 --port 8000
```

In a second terminal from the repository root:

```bash
npm run dev --prefix frontend
```

After installing dependencies, `./scripts/dev.sh` is a single-command alternative that applies migrations and starts both services. Stop any existing local servers before using it. Restart the backend after pulling backend changes; this command does not enable automatic backend reload.

Open [the local workbench](http://127.0.0.1:5173). This path uses SQLite in `backend/mission-foundry.db`; export `DATABASE_URL` before migration and startup to use PostgreSQL. [API documentation](http://127.0.0.1:8000/docs) is available on the backend. Schema creation is performed by migrations, never implicitly at production startup. Existing installations must apply `alembic upgrade head` from `backend` with the project virtual environment before starting the API; the commands above and `scripts/dev.sh` include this step. Native startup reads process environment variables, not the Compose `.env` file automatically.

Local SQLite uses WAL mode and waits up to 30 seconds for database locks. If the API reports that the database is busy, reload the mission and retry; approvals are not automatically replayed. Restart the app after updating to enable this policy. See [SQLite concurrency and backup considerations](docs/architecture/sqlite-concurrency.md).

## Demonstrate the vertical workflow

1. Create the prefilled reference mission. Review the scope and other assumptions, enter a decision rationale, and approve them.
2. Advance, inspect and approve the requirement proposal. Advance, inspect and approve the architecture proposal.
3. Advance to run orbit, mass, power/energy, data and RF/downlink tools, shared coverage/access analysis, per-candidate delivery simulation, and requirement/interface checks. Candidate A produces 43.2 Gbit/day but can downlink only 1.68 Gbit/day. Candidate B produces 8.64 Gbit/day and has 16.8 Gbit/day capacity under the reference assumptions. Undeclared numeric criteria and interface contracts remain unverified.
4. Open Trades. Inspect estimated scores and adjust weights (nonnegative, sum to one). Resolve any pending proposals before selecting candidate B. A is not selectable because it violates the downlink constraint; its dissent and failed analysis remain in the model.
5. Return to Overview. Run independent review. Propose the evidence-defect resolution, then verify it independently.
6. Open Baselines & replay. Acknowledge residual risks and explicitly approve the immutable conceptual baseline.
7. Export Markdown, JSON and CSV. Load the replay timeline, inspect an earlier snapshot, compare changed objects, or restore as a **new** revision.

Click any model object to inspect attributes, classification and both directions of traceability. Budget details link to their analysis execution, units, inputs, tool version and source revision. Proposal content has a separate pending presentation. Rejected proposals remain in history and can be regenerated by advancing. Challenges remain pending until explicitly reviewed.

## Iterate on an approved design

1. In **Baselines & replay**, choose **Reopen baseline for design changes**. This creates a new working revision; the original baseline stays immutable.
2. Open **Design inputs**, select **selective · data inputs**, and choose **Edit calculation inputs**. Change the observation duty cycle from `0.02` to `0.10`, provide a rationale, and propose the change.
3. Inspect the before/after comparison and approve **design change**. The workbench automatically recalculates accepted inputs when running. The saved intermediate revision retains stale flags and the audit trail. While paused, results remain stale until you resume or explicitly recalculate.
4. The new 43.2 Gbit/day demand exceeds candidate B's 16.8 Gbit/day capacity. The conflict reopens and selection is blocked.
5. Propose `120 minute` daily contact in **selective · link inputs**. After approval, capacity recalculates to 50.4 Gbit/day. This is still an explicit ground-network assumption, not verified access or latency evidence.
6. Select the compliant concept again, run independent review and verification, and explicitly approve a newly named baseline. **Load baseline history** to export either baseline.

Assumptions and requirements have editors in their detail panels. Their changes can invalidate narrative design objects or other inputs. **Review affected design content** requires explicit human reaffirmation before recalculation. Editing requirement text does not silently translate it into numerical limits: review the linked input groups and propose quantity changes separately.

Editable inputs cover both candidates' mass entries/allocations, power loads/mode fractions/solar/battery assumptions, data rate/duty/compression/storage, RF/link/contact inputs, delivery delays, common orbit altitude and coverage/access settings. Interface data contracts and numeric requirement criteria use the same reviewed change process. Period, eclipse and downlink demand are derived by tools and cannot be overridden. Original compatible units (including percent) are retained. Missing or unreviewed required input groups block recalculation; failed resource-budget calculations block selection, while missing or failed verification evidence remains unverified.

For missions created before editable input groups existed, reopen the baseline and use **Initialize editable inputs**. Review and approve the proposal reconstructed from recorded analysis inputs; no historical snapshots are rewritten and missing historical inputs are never replaced with defaults.

## Validation

Strict mypy checks cover the Python application and Alembic migrations. Shared record types live in [the backend contracts module](backend/app/contracts.py). Use `Payload` for JSON objects whose fields vary by tool or entity, and define a typed record for a stable structure.

```bash
.venv/bin/ruff check backend
.venv/bin/ruff format --check backend
(cd backend && ../.venv/bin/mypy app migrations)
.venv/bin/pytest backend/tests -q
npm run build --prefix frontend
npm test --prefix frontend
npm run format:check --prefix frontend
npm run e2e --prefix frontend
```

Playwright uses `CHROME_PATH` when set, otherwise `/usr/bin/google-chrome` if present, otherwise Playwright's Chromium. If neither browser is installed, run `cd frontend && npx playwright install --with-deps chromium` before the browser suite, then return to the repository root. Its configuration starts isolated servers on ports 5174/8011 and migrates `/tmp/mission-foundry-iteration-e2e.db`, leaving the normal app on ports 5173/8000 untouched. Backend tests use isolated SQLite databases by default; browser workflows create uniquely named missions in their separate database. The suite covers the core workflow, design iteration and baseline comparison, requirement criteria, coverage/delivery, archiving, saved sensitivity studies/trial proposals, and interface checks.

Executed backend, frontend and browser checks are recorded by feature and date in [the validation record](docs/validation.md), including skipped checks and limits. These are recorded results, not a claim of a fresh run on every checkout. To exercise PostgreSQL locally, migrate a dedicated test database using `DATABASE_URL`, then set `TEST_DATABASE_URL` to the same connection URL when running pytest, as shown in [.github/workflows/ci.yml](.github/workflows/ci.yml). Tests create persistent test records and exercise database immutability protections. See [validation history and limits](docs/validation.md).

`scenarios/run_reference.py` creates a complete reproducible acceptance run and writes sample model/report artifacts to `scenarios/output/`. Its human actions are explicitly simulated test inputs, not autonomous production approvals:

```bash
.venv/bin/python scenarios/run_reference.py
```

## Security and model-provider configuration

The default is a **single-owner, public local demo**. For non-public data set `DEMO_MODE=false` and provide `MISSION_OWNER_TOKEN` through the process environment. Enter that token in the workbench access panel. It is held only in browser memory; requests use an Authorization header, including event streams and exports. This is not multi-user identity or tenant authorization.

The provider-neutral `Provider` interface has a deterministic mock and an optional OpenAI-compatible adapter. To opt in, set `LLM_PROVIDER=openai-compatible`, `LLM_BASE_URL`, `LLM_MODEL`, `LLM_API_KEY`, `LLM_MAX_PRICE_PER_MILLION`, and a positive `MAX_RUN_COST_EUR`. In the original reference workflow, the adapter refines rationale only, with a 30-second timeout and an output cap of 512 tokens (reducible with `MAX_LLM_TOKENS`, minimum 64). The new collaboration flow separately supports structured duty-cycle proposals or bounded data-system alternatives when **Live provider** is explicitly selected; it uses JSON responses, a 30-second timeout and a 1,024-token output cap. Both retain conservative per-call cost preflights using `MAX_RUN_COST_EUR`. New collaboration runs additionally enforce the owner-selected cumulative limits above. The original rationale-only workflow does not have this cumulative ledger. Aggregate provider billing remains unknown. Provider prices must be configured conservatively in EUR per million tokens. HTTP contracts are mock-tested; no paid provider validation is claimed. Other providers can be used if their endpoint supports this OpenAI-compatible contract. Compose defaults to the mock; add required variables to the backend service's environment mapping in `docker-compose.yml` to opt in. Host environment or `.env` variables are not automatically passed into containers.

No generated code is executed. Tools are an allowlisted collection of pure functions with Pint dimensional validation. Imported mission text is stored as data, never used to redefine agent instructions. Agent proposals cannot become calculated conclusions or impersonate human decisions. The API has no arbitrary SQL, shell, code execution, or evidence-fetching endpoint.

## Scope and limitations

This is a working **reference-scenario vertical MVP**, not completion of every Must in the long-term specification. See [requirement traceability](docs/requirements-traceability.md) for per-ID status and [architecture](docs/architecture/overview.md).

- Natural-language text is retained, but deterministic patterns identify reference constraints and missing information; the mock proposes a fixed reference sizing basis and explicitly requests approval of that scope. General extraction and arbitrary mission templates remain deferred; reference sizing inputs, assumptions and requirements can be revised explicitly.
- All hardware, contacts, detection performance, scores and costs are labelled assumptions/estimates. Circular-orbit eclipse is a worst-case geometric estimate, not a propagated mission-access solution.
- Daily capacity does **not** establish 30-minute delivery. Independent review retains a verification obligation for the reference claim. Conditional delivery simulation can check an explicitly configured numeric deadline for the modeled workload; it does not certify operational latency or station availability.
- Preliminary coverage and revisit results apply to configured points within a sampled finite horizon, not complete regional coverage. Declared interface protocol/rate checks do not verify electrical, timing, packet-format, power, thermal or mechanical compatibility.
- The user approves a conceptual study, not flight readiness. Operational coverage/revisit and delivery validation, lifetime, cost closure, thermal and pointing analyses remain open.
- Common entity metadata is typed and selected entity payloads require key fields. A fully discriminated schema for every engineering payload is deferred.
- No graph database, arbitrary import, branch merging, multi-user editing, supplier retrieval, high-fidelity orbit simulation or autonomous baseline approval.
- Revision snapshots prioritize auditable correctness over storage efficiency. No 10,000-object performance claim is made.
- Workflow steps are short synchronous transactions run in FastAPI's worker pool. SSE reports committed progress. Pause controls future steps, not interruption of a calculation already running. Collaboration has durable checkpoints and cumulative estimated token/cost limits with an elapsed-time window. Distributed scheduling and provider-billing reconciliation remain deferred.

[mission-foundry-requirements.md](mission-foundry-requirements.md) is the evolving requirements specification, updated as features are developed. Earlier versions remain available in Git history; [requirement traceability](docs/requirements-traceability.md) records implementation status.

See [the validation record](docs/validation.md) for executed checks and explicit limits, and [the JSON schema](docs/architecture/mission-model.schema.json) for the versioned export format.

GitHub Actions is configured to run lint and format checks, strict backend type checking, SQLite and migrated PostgreSQL regression suites, the frontend build/tests, and the full Playwright suite on pushes and pull requests. The workflow has read-only repository permissions and uses no paid model credentials. Local validation does not establish the status of a hosted Actions run.

### Requirement clarification and formalization

Open **Requirements → Requirement readiness** to record questions and answers, choose a supported metric, and propose a criterion with its basis and applicability. Explicit acquisition-to-delivery deadlines can be suggested from the statement; suggestions are optional and never change accepted requirements automatically. Review the proposal in **Conflicts & review** before approval and recalculation.

This is an owner-guided workflow with no model calls. Partial coverage remains unverified even when the numeric check passes. Full coverage requires explicit owner confirmation and no unanswered current clarification questions. Later statement or criterion edits require reassessing scope. Existing criteria without formalization metadata retain their previous checking behavior and are labeled unassessed. General AI requirement derivation and unsupported engineering obligations remain future work.

### AI-assisted requirement clarification

Open **Agent collaboration → Requirement clarification with agents** and select an accepted requirement. Start with **Simulation** to explore the workflow without model calls, or choose **Live** with the existing server-side OpenAI-compatible provider configuration. Set cost, token and elapsed-time limits before starting.

Choose **Run until owner action** to progress automatically to clarification or completed independent review. After answering questions, explicitly run again. You can also run **Mission clarification**, **Systems criterion proposal** and **Independent review** one task at a time. Agents select only a sourced criterion: an existing criterion, an explicit delivery deadline, or a structured threshold you supply with your answers. Free-text numbers are not automatically adopted. A reviewer can request further clarification; at most three answer rounds and ten task attempts are allowed. Inspect exchanges and usage in the same panel.

After a favorable review, **Submit partial criterion for human approval** creates a proposal for **Conflicts & review**. It does not change or verify the accepted requirement. Approval records partial coverage; later full-coverage assessment remains an owner responsibility. Pause stops automatic progression, and resume does not restart it. If execution is interrupted, wait for its two-minute lease and explicitly prepare recovery; completed questions and reviews are preserved. Retries of uncertain live calls require acknowledging possible previous charges; reservations remain counted. No automatic retry, arbitrary requirement derivation, independent-model guarantee or paid-provider validation is claimed.

### Decompose a requirement

In **Agent collaboration**, select **Decompose into child requirements** as the assistance type. The same Mission → Systems → independent review workflow proposes two to five children, with source quotations, optional supported criteria and unresolved obligations visible before submission. **Simulation** supports statements with an explicit acquisition-to-delivery deadline and a preceding obligation; use **Live** for other statements.

Choose **Submit child requirements for human approval**, then inspect **Approve requirement decomposition** in **Conflicts & review**. Children appear only after approval. In **Requirements**, select the parent to navigate its **Derived requirements**, or follow a child's parent link. Existing candidate checks are recalculated after approval.

The parent remains unchanged. Children inherit its priority and start with partial coverage; unsupported targets remain unverified. Child passes never automatically verify the parent. This slice extracts exact statements from the parent or owner answers and supports one approved decomposition per parent; it does not guarantee complete or non-overlapping obligations. Review and edit existing children through the normal owner workflow.

### Review requirement quality

Open **Requirements → Requirement readiness → Requirement quality and traceability**. Filter findings by type, then use **Review** or a related requirement button to inspect its criterion, scope and clarification notes. The panel refreshes at each mission revision and makes no model calls or changes to mission data.

Checks cover active accepted/stale requirements and objectives: missing/invalid parent links, circular derivations, unsupported objectives, normalized duplicate statements, selected ambiguous wording/conjunctions and unresolved calculator criteria or scope. Wording warnings require judgment; lack of calculator support does not mean a requirement cannot be verified by another method. Use the existing reviewed edit/clarification workflows for supported corrections. General relationship editing, semantic consistency and completeness assessment remain future work; a report with no findings is not certification.

### Correct requirement parent links

In **Requirements → Requirement readiness**, choose a requirement and open **Review parent links**. Select one or more originating objectives or parent requirements, compare current and proposed links, and enter a rationale. Click **Propose parent links for approval**, then inspect and decide on the design change in **Conflicts & review**. Accepted links appear in the parent/child navigation and quality report.

The server rejects invalid parents and cycles. Approval preserves the statement, criterion, other relations and original decomposition provenance, but resets criterion coverage to partial because applicability to the new parents needs reassessment. Complete any requested impact review and recalculation, then resolve the scope question through formalization. Rejection or challenge leaves the hierarchy unchanged. Approved baselines must be reopened before editing; historical revisions remain unchanged.

### Add a requirement

Open **Requirements → Add a requirement** after approving the initial objectives and requirements. Enter a statement, rationale and declared source; choose its level, priority, planned verification method and parent links. **Propose new requirement for approval** creates a pending proposal. Inspect it in **Conflicts & review** and approve, reject or challenge it separately.

Approval adds the requirement with a generated stable ID, no calculator criterion and partial verification scope. It appears in readiness, quality findings and parent/child navigation. Define any supported criterion later through the existing reviewed formalization workflow; selecting “analysis” alone does not verify anything. If analyses exist, recalculate and select the concept again. Existing baselines must be reopened before additions, and their saved exports remain unchanged. Declared sources are not independently validated, and requirement creation does not call an AI provider.

### Allocate requirement responsibility

After approving architecture functions and components, open **Requirements → Requirement readiness**, choose a requirement and expand **Allocate responsibility**. Select its responsible functions/components, review the current and proposed assignments, and provide a rationale. **Propose allocations for approval** sends the change to **Conflicts & review**. Clearing all assignments is also a reviewed change.

Use **Inspect allocation target** to see the target's state and navigate its incoming requirements. Quality findings highlight absent, invalid or stale allocations; they are advisory. Approval preserves parent links and provenance, resets criterion coverage to partial, and may require impact review and recalculation. Assess the current responsibilities and previous scope obligations before proposing full coverage again.

These links declare responsibility, not satisfaction or verification. The reference functions/components are shared across architecture candidates; no candidate-specific allocation is inferred. Function-to-component assignments can be reviewed in the Architectures workspace.

### Allocate functions to components

Open **Architectures → Functions and physical responsibility**, choose a function, select its implementing components and enter a rationale. **Use legacy declaration** copies the old suggested target into the proposal form; it does not approve it. **Propose function allocation for approval** sends the change to **Conflicts & review**. Choosing no components proposes removal of assignments and the legacy declaration.

After approval, complete any requested impact review and recalculation. Requirements affected by the changed implementation return to partial scope and need renewed assessment. Parent/dependency links, other function content, history and existing baseline exports remain intact.

The panel shows components and their assigned functions, plus advisory findings for missing, invalid or stale assignments. These structural checks do not prove that a component can implement a function. The reference architecture remains shared across candidates.

### Plan requirement verification

After approving the initial requirements, open **Verification planning** and select a requirement. Use **Unplanned** to find missing plans or **Unresolved checks** to see requirements without a passing result for the selected concept. Before concept selection, this filter includes a gap on either candidate.

Choose a method and verification level. Describe what would count as success, which evidence you need, who will provide it, when it will be reviewed and why you chose the approach. For example, a latency test could require every image to arrive within 30 minutes and use synchronized acquisition and receipt logs as evidence.

Click **Propose verification plan** and review the proposal above the workspace. Approve, reject or challenge it separately. Use **Revise plan** to change an approved plan. If the requirement changes, **Needs review** preserves the previous plan for reassessment after any impact review.

Each plan covers the mission across both concepts. Approval records intended work only. It leaves the requirement, calculated checks, concept selection and outstanding verification obligations unchanged. Historical snapshots and baseline exports retain the plans they included.

### Record evidence against a plan

In **Verification planning**, select an approved plan and click **Add evidence**. Identify the document or dataset and its version, point to the exact location, and enter an excerpt or data reference. Record the provenance, access date and limitations. Choose **Supports**, **Contradicts** or **Inconclusive** and explain how the source relates to the success criterion.

Click **Propose evidence**. Compare the source with the criterion in the review panel, then approve, reject or challenge the record. For a 30-minute deadline, a 28-minute observation might support the criterion under the tested conditions. A 35-minute observation under comparable conditions would contradict it. Keep both records so reviewers can examine the difference.

Use **Missing evidence** to find approved plans with no current sources. **Conflicting evidence** shows plans with opposing owner findings. After a plan or requirement changes, expand **Earlier evidence** to read the old records. Reassess sources against the new plan before proposing them again.

The application stores the reference and the text you enter. It does not upload files, visit links or authenticate sources. Approved records also appear in **Claims & evidence** and baseline exports. Recording evidence leaves calculated checks and outstanding obligations unchanged.

### Assess the evidence for a criterion

In **Verification planning**, choose **Awaiting assessment** to find approved plans with current evidence ready for review. Select a requirement and click **Assess evidence**. Record your reasoning, limitations and follow-up action, then click **Propose assessment**. Inspect the source links and conclusion before approving, rejecting or challenging the proposal.

The workbench includes every current approved source for that plan. It reports **disputed** when findings both support and contradict the criterion. Otherwise, any inconclusive finding yields **inconclusive**. If all findings agree, the result is **supported** or **contradicted**. For example, the 28-minute and 35-minute observations above yield a disputed assessment even if more runs meet the deadline.

Use **Disputed assessments** to revisit approved disputes. **Revise assessment** updates the review notes through a separate proposal. A new approved source or a change to the requirement or plan retires the earlier assessment. Once current evidence is available, choose **Reassess evidence**. Earlier versions remain in mission history.

Assessments appear in **Claims & evidence** and baseline exports. They summarize owner findings and never grant verification credit or override a calculated result.

### Follow up on an assessment

In **Verification planning**, select a requirement with a current approved assessment and click **Raise finding**. Describe the issue and choose a severity. The form suggests the responsible person or role and review point from the plan, plus the follow-up action from the assessment. Edit these details as needed, then click **Open finding**.

Select **Manage in Conflicts & review** or open **Conflicts & review** from the sidebar. Choose a finding and a **Review action**. Propose a resolution, then accept it or return it for revision. You can record verification and closure separately. Expand **Finding history** to see who made each decision, when and why.

An open **critical** finding blocks baseline approval, even after someone proposes a resolution or the evidence changes. Accept the resolution or select **Waive finding**, explain the residual risk and explicitly confirm the waiver. Reopening the finding restores the block. Only noncritical findings can be rejected.

The Mission Owner records these actions. Assignment identifies who should follow up and grants no account permissions. Each finding keeps the original assessment revision. Resolving a finding leaves the requirement's verification result unchanged.

### Inspect end-to-end traceability

Open **Traceability** to see each active requirement's originating objectives, assigned functions, direct components and component paths through functions. Select a requirement title to see its parents, ancestors, plan status and blocking findings below the table. Click a linked record to inspect it.

**Requirement coverage** shows how many accepted and stale requirements have a complete trace, a current plan, approved evidence or a current assessment. Select a metric to see the gaps. For example, if **Approved evidence** shows 3 / 5, selecting it lists the two requirements without current evidence. Select it again to clear the filter. Search by ID or title to narrow the results, then choose **Open verification planning** for the selected requirement.

Use **Coverage filter** to find disputed assessments, blocking findings, failed checks or stale checks. A disputed assessment counts as reviewed. Only recorded passing checks count toward the separate wide-area and event-selective pass rates. The totals always cover the entire revision.

The view follows explicit accepted/stale links. It flags cycles and missing, inactive or stale references; it does not inherit parent allocations or treat legacy function declarations as accepted links. A path without structural findings is not proof of satisfaction, verification or candidate-specific applicability.

**Export traceability JSON/CSV** downloads the complete report for the revision shown, including filtered-out rows. JSON includes coverage totals, individual results, explicit edges and exact text. CSV includes coverage fields on each requirement row and escapes formula-like cells. Exports require no baseline and make no model changes. The API supports historical reports with `GET /api/missions/{id}/traceability?revision=N` and `/traceability/export/{json|csv}?revision=N`.
