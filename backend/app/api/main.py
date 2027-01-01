import asyncio
import hmac
import json
import os
import sqlite3
from collections.abc import AsyncIterator

from fastapi import BackgroundTasks, Depends, FastAPI, HTTPException, Query, Request
from fastapi.responses import HTMLResponse, Response, StreamingResponse
from pydantic import Field
from sqlalchemy.exc import OperationalError

from app.contracts import BaselineSummary, MissionSummary, Payload, SavedStudy, StudySummary
from app.domain.assessment_findings import FindingAction, RaiseFinding
from app.domain.function_allocation import report as function_allocation_report
from app.domain.models import Model, Proposal, Strict
from app.domain.requirement_checks import METRICS
from app.domain.requirement_creation import RequirementDraft
from app.domain.traceability import csv_report as traceability_csv
from app.domain.traceability import report as traceability_report
from app.domain.verification_assessment import AssessmentDraft, review_restored_assessments
from app.domain.verification_evidence import EvidenceDraft, review_restored_evidence
from app.domain.verification_planning import PlanDraft, review_restored_plans
from app.orchestration.scenario import BRIEF
from app.persistence.store import Store
from app.reports.export import csv_export, report
from app.reports.interface_control import document as interface_document
from app.services.collaboration import Clarification as CollaborationClarification
from app.services.collaboration import Collaboration, stop_execution
from app.services.collaboration import Recovery as CollaborationRecovery
from app.services.collaboration import Start as CollaborationStart
from app.services.design_inputs import EditChanges
from app.services.execution_recovery import RecoveryDetails
from app.services.formalization import Formalizer, Note, Submit, overview
from app.services.requirement_collaboration import Answers as RequirementAnswers
from app.services.requirement_collaboration import RequirementCollaboration
from app.services.requirement_collaboration import Retry as RequirementRetry
from app.services.requirement_collaboration import Start as RequirementStart
from app.services.sensitivity import Study, study
from app.services.workflow import Workflow


def authorize(request: Request) -> None:
    token = os.getenv("MISSION_OWNER_TOKEN")
    if token and not hmac.compare_digest(
        request.headers.get("Authorization", ""), "Bearer " + token
    ):
        raise HTTPException(401, "A valid mission owner token is required")
    if not token and os.getenv("DEMO_MODE", "true").lower() != "true":
        raise HTTPException(503, "Set MISSION_OWNER_TOKEN or explicitly enable local DEMO_MODE")


class Create(Strict):
    name: str = Field(min_length=1, max_length=120)
    brief: str = Field(min_length=20, max_length=12000)


class Command(Strict):
    revision: int = Field(ge=0)


class CreateRequirement(RequirementDraft):
    revision: int = Field(ge=0)


class ProposePlan(PlanDraft):
    revision: int = Field(ge=0)


class ProposeEvidence(EvidenceDraft):
    revision: int = Field(ge=0)


class ProposeAssessment(AssessmentDraft):
    revision: int = Field(ge=0)


class Archive(Command):
    archived: bool


class SaveStudy(Strict):
    name: str = Field(min_length=1, max_length=120)
    study: Study


class Decide(Command):
    action: str
    reason: str = Field(min_length=3, max_length=2000)


class Select(Command):
    candidate: str
    weights: dict[str, float]
    reason: str = Field(min_length=3, max_length=2000)


class Approve(Command):
    name: str = Field(min_length=1, max_length=120)
    confirm: bool


class Edit(Command):
    changes: EditChanges
    reason: str = Field(min_length=3, max_length=2000)


class Impact(Command):
    reason: str = Field(min_length=3, max_length=2000)
    confirm: bool


class Reopen(Command):
    reason: str = Field(min_length=3, max_length=2000)


class ProposeTrial(Command):
    trial_index: int = Field(ge=0, le=14)
    reason: str = Field(min_length=3, max_length=2000)


class Restore(Command):
    source_revision: int = Field(ge=0)


def create_app(store: Store | None = None) -> FastAPI:
    store = store or Store()
    service = Workflow(store)
    collaboration = Collaboration(store)
    app = FastAPI(title="Mission Foundry", version="0.1.0", dependencies=[Depends(authorize)])
    app.state.store = store

    @app.exception_handler(OperationalError)
    async def database_busy(request: Request, exc: OperationalError) -> Response:
        code = getattr(exc.orig, "sqlite_errorcode", None)
        if (
            isinstance(exc.orig, sqlite3.Error)
            and code is not None
            and (code & 0xFF)
            in (
                sqlite3.SQLITE_BUSY,
                sqlite3.SQLITE_LOCKED,
            )
        ):
            return Response(
                json.dumps(
                    {"detail": "Database is busy. Reload the mission and retry the action."}
                ),
                status_code=503,
                media_type="application/json",
                headers={"Retry-After": "1"},
            )
        raise exc

    @app.exception_handler(ValueError)
    async def invalid(request: Request, exc: ValueError) -> Response:
        return Response(
            json.dumps({"detail": str(exc)}), status_code=409, media_type="application/json"
        )

    @app.exception_handler(KeyError)
    async def missing(request: Request, exc: KeyError) -> Response:
        return Response(
            json.dumps({"detail": str(exc)}), status_code=404, media_type="application/json"
        )

    @app.get("/api/scenario")
    def scenario() -> dict[str, str]:
        return {"name": "Pyra · Southern Europe Wildfire Monitor", "brief": BRIEF, "version": "1.0"}

    @app.post("/api/missions/{id}/requirements")
    def create_requirement(id: str, body: CreateRequirement) -> Model:
        draft = RequirementDraft.model_validate(body.model_dump(exclude={"revision"}))
        return service.create_requirement(id, body.revision, draft)

    @app.post("/api/missions/{id}/requirements/{requirement_id}/verification-plan")
    def propose_verification_plan(id: str, requirement_id: str, body: ProposePlan) -> Model:
        return service.propose_verification_plan(id, requirement_id, body.revision, body)

    @app.post("/api/missions/{id}/requirements/{requirement_id}/verification-evidence")
    def propose_verification_evidence(id: str, requirement_id: str, body: ProposeEvidence) -> Model:
        return service.propose_verification_evidence(id, requirement_id, body.revision, body)

    @app.post("/api/missions/{id}/requirements/{requirement_id}/verification-assessment")
    def propose_verification_assessment(
        id: str, requirement_id: str, body: ProposeAssessment
    ) -> Model:
        return service.propose_verification_assessment(id, requirement_id, body.revision, body)

    @app.post("/api/missions/{id}/requirements/{requirement_id}/assessment-findings")
    def raise_assessment_finding(id: str, requirement_id: str, body: RaiseFinding) -> Model:
        return service.raise_assessment_finding(id, requirement_id, body)

    @app.post("/api/missions/{id}/assessment-findings/{finding_id}/actions")
    def act_on_finding(id: str, finding_id: str, body: FindingAction) -> Model:
        return service.act_on_finding(id, finding_id, body)

    def mission_snapshot(id: str, revision: int | None) -> Model:
        return (
            store.get(id)
            if revision is None
            else Model.model_validate(store.revision(id, revision))
        )

    @app.get("/api/missions/{id}/interface-control", response_class=HTMLResponse)
    def interface_control(
        id: str,
        revision: int | None = Query(default=None, ge=0),
        baseline_id: str | None = Query(default=None, min_length=1),
    ) -> HTMLResponse:
        if baseline_id is not None and revision is not None:
            raise HTTPException(422, "Choose either a revision or a baseline")
        snapshot = (
            Model.model_validate(store.baseline(id, baseline_id))
            if baseline_id is not None
            else mission_snapshot(id, revision)
        )
        return HTMLResponse(
            interface_document(snapshot),
            headers={
                "Content-Disposition": f'attachment; filename="interface-control-r{snapshot.revision}.html"',
                "Cache-Control": "no-store",
                "X-Content-Type-Options": "nosniff",
            },
        )

    @app.get("/api/missions/{id}/traceability")
    def traceability(id: str, revision: int | None = Query(default=None, ge=0)) -> Payload:
        return traceability_report(mission_snapshot(id, revision))

    @app.get("/api/missions/{id}/traceability/export/{format}")
    def export_traceability(
        id: str, format: str, revision: int | None = Query(default=None, ge=0)
    ) -> Response:
        data = traceability_report(mission_snapshot(id, revision))
        if format == "json":
            content, media = json.dumps(data, indent=2), "application/json"
        elif format == "csv":
            content, media = traceability_csv(data), "text/csv"
        else:
            raise HTTPException(404, "Use json or csv")
        return Response(
            content,
            media_type=media,
            headers={
                "Content-Disposition": f'attachment; filename="traceability-r{data["revision"]}.{format}"'
            },
        )

    @app.get("/api/missions/{id}/function-allocations")
    def function_allocations(id: str) -> Payload:
        return function_allocation_report(store.get(id))

    @app.get("/api/missions/{id}/requirement-formalization")
    def formalization_overview(id: str) -> Payload:
        return overview(store.get(id))

    @app.post("/api/missions/{id}/requirements/{requirement_id}/clarify")
    def clarify_requirement(id: str, requirement_id: str, body: Note) -> Model:
        return Formalizer(store).note(id, requirement_id, body)

    @app.post("/api/missions/{id}/requirements/{requirement_id}/formalize")
    def formalize_requirement(id: str, requirement_id: str, body: Submit) -> Model:
        return Formalizer(store).propose(id, requirement_id, body)

    @app.get("/api/requirement-metrics")
    def requirement_metrics() -> dict[str, dict[str, str]]:
        return METRICS

    @app.get("/api/missions")
    def missions(archived: bool = False) -> list[MissionSummary]:
        return store.list(archived=archived)

    @app.post("/api/missions/{id}/archive")
    def archive(id: str, body: Archive) -> Model:
        return service.archive(id, body.revision, body.archived)

    @app.post("/api/missions/{id}/requirement-collaboration")
    def start_requirement_collaboration(id: str, body: RequirementStart) -> Model:
        return RequirementCollaboration(store).start(id, body)

    @app.post("/api/missions/{id}/requirement-collaboration/{run_id}/step")
    def requirement_step(id: str, run_id: str, body: Command) -> Model:
        return RequirementCollaboration(store).step(id, run_id, body.revision)

    @app.post("/api/missions/{id}/requirement-collaboration/{run_id}/run", status_code=202)
    def run_requirement_collaboration(
        id: str, run_id: str, body: Command, background: BackgroundTasks
    ) -> Model:
        runner = RequirementCollaboration(store)
        model = runner.begin_execution(id, run_id, body.revision)
        background.add_task(
            runner.execute_remaining, id, run_id, model.entities[run_id].data["execution"]["id"]
        )
        return model

    @app.post("/api/missions/{id}/requirement-collaboration/{run_id}/answers")
    def requirement_answers(id: str, run_id: str, body: RequirementAnswers) -> Model:
        return RequirementCollaboration(store).answer(id, run_id, body)

    @app.post("/api/missions/{id}/requirement-collaboration/{run_id}/submit")
    def requirement_submit(id: str, run_id: str, body: Command) -> Model:
        return RequirementCollaboration(store).submit(id, run_id, body.revision)

    @app.post("/api/missions/{id}/requirement-collaboration/{run_id}/cancel")
    def requirement_cancel(id: str, run_id: str, body: Command) -> Model:
        return RequirementCollaboration(store).cancel(id, run_id, body.revision)

    @app.post("/api/missions/{id}/requirement-collaboration/{run_id}/retry")
    def requirement_retry(id: str, run_id: str, body: RequirementRetry) -> Model:
        return RequirementCollaboration(store).retry(id, run_id, body)

    @app.post("/api/missions/{id}/collaboration")
    def start_collaboration(id: str, body: CollaborationStart) -> Model:
        return collaboration.start(id, body)

    @app.post("/api/missions/{id}/collaboration/{run_id}/step")
    def collaboration_step(id: str, run_id: str, body: Command) -> Model:
        return collaboration.step(id, run_id, body.revision)

    @app.post("/api/missions/{id}/collaboration/{run_id}/run", status_code=202)
    def run_collaboration(
        id: str, run_id: str, body: Command, background: BackgroundTasks
    ) -> Model:
        model = collaboration.begin_execution(id, run_id, body.revision)
        background.add_task(
            collaboration.execute_remaining,
            id,
            run_id,
            model.entities[run_id].data["execution"]["id"],
        )
        return model

    @app.post("/api/missions/{id}/collaboration/{run_id}/cancel")
    def cancel_collaboration(id: str, run_id: str, body: Command) -> Model:
        return collaboration.cancel(id, run_id, body.revision)

    @app.post("/api/missions/{id}/collaboration/{run_id}/clarify")
    def clarify_collaboration(id: str, run_id: str, body: CollaborationClarification) -> Model:
        return collaboration.clarify(id, run_id, body)

    @app.get("/api/missions/{id}/collaboration/{run_id}/recovery")
    def collaboration_recovery(id: str, run_id: str) -> RecoveryDetails:
        return collaboration.recovery(id, run_id)

    @app.post("/api/missions/{id}/collaboration/{run_id}/recover")
    def recover_collaboration(id: str, run_id: str, body: CollaborationRecovery) -> Model:
        return collaboration.recover(id, run_id, body)

    @app.post("/api/missions", status_code=201)
    def create(body: Create) -> Model:
        return service.create(body.name, body.brief)

    @app.get("/api/missions/{id}")
    def get(id: str) -> Model:
        return store.get(id)

    @app.post("/api/missions/{id}/sensitivity")
    def sensitivity(id: str, body: Study) -> Payload:
        return study(store.get(id), body)

    @app.post("/api/missions/{id}/sensitivity-studies", status_code=201)
    def save_study(id: str, body: SaveStudy) -> SavedStudy:
        name = body.name.strip()
        if not name:
            raise ValueError("Study name cannot be blank")
        model = store.get(id)
        if model.archived:
            raise ValueError("Restore the archived mission before saving studies")
        result = study(model, body.study)
        return store.save_study(id, name, result)

    @app.get("/api/missions/{id}/sensitivity-studies")
    def saved_studies(id: str) -> list[StudySummary]:
        return store.studies(id)

    @app.get("/api/missions/{id}/sensitivity-studies/{study_id}")
    def saved_study(id: str, study_id: str) -> SavedStudy:
        return store.study(id, study_id)

    @app.post("/api/missions/{id}/sensitivity-studies/{study_id}/propose")
    def propose_trial(id: str, study_id: str, body: ProposeTrial) -> Model:
        if len(body.reason.strip()) < 3:
            raise ValueError("Explain why this trial should be proposed")
        return service.propose_study_trial(id, study_id, **body.model_dump())

    @app.post("/api/missions/{id}/objects/{object_id}/edit")
    def edit(id: str, object_id: str, body: Edit) -> Model:
        return service.edit(id, object_id, body.revision, body.changes, body.reason)

    @app.post("/api/missions/{id}/review-impact")
    def review_impact(id: str, body: Impact) -> Model:
        return service.review_impact(id, **body.model_dump())

    @app.post("/api/missions/{id}/initialize-inputs")
    def initialize_inputs(id: str, body: Command) -> Model:
        return service.initialize_inputs(id, body.revision)

    @app.post("/api/missions/{id}/initialize-delivery")
    def initialize_delivery(id: str, body: Command) -> Model:
        return service.initialize_delivery(id, body.revision)

    @app.post("/api/missions/{id}/initialize-access")
    def initialize_access(id: str, body: Command) -> Model:
        return service.initialize_access(id, body.revision)

    @app.post("/api/missions/{id}/reopen")
    def reopen(id: str, body: Reopen) -> Model:
        return service.reopen(id, **body.model_dump())

    @app.get("/api/missions/{id}/baselines")
    def baselines(id: str) -> list[BaselineSummary]:
        return store.baselines(id)

    @app.post("/api/missions/{id}/advance")
    def advance(id: str, body: Command) -> Model:
        return service.advance(id, body.revision)

    @app.post("/api/missions/{id}/proposals")
    def submit(id: str, body: Proposal) -> Model:
        return service.submit(id, body)

    @app.post("/api/missions/{id}/proposals/{pid}/decision")
    def decide(id: str, pid: str, body: Decide) -> Model:
        return service.decide(id, pid, body.action, body.reason, body.revision)

    @app.post("/api/missions/{id}/select")
    def select(id: str, body: Select) -> Model:
        return service.select(id, **body.model_dump())

    @app.post("/api/missions/{id}/baseline")
    def baseline(id: str, body: Approve) -> Model:
        return service.baseline(id, **body.model_dump())

    @app.post("/api/missions/{id}/pause")
    def pause(id: str, body: Command) -> Model:
        old = store.get(id)
        service.guard(old, body.revision)
        m = old.model_copy(deep=True)
        m.paused = not m.paused
        if m.paused:
            for run in m.entities.values():
                if run.kind == "AgentRun" and run.data.get("workflow") in [
                    "duty-collaboration",
                    "requirement-collaboration",
                ]:
                    stop_execution(
                        run, "Mission paused; resume and explicitly run again to continue"
                    )
        for p in m.proposals.values():
            if p.status in ["submitted", "challenged"] and p.target_revision == old.revision:
                p.target_revision = old.revision + 1
        return store.save(m, "human", "Paused workflow" if m.paused else "Resumed workflow", old)

    @app.get("/api/missions/{id}/history")
    def history(id: str) -> list[Payload]:
        store.get(id)
        return [
            {k: v for k, v in event.items() if k not in ["previous_state", "resulting_state"]}
            for event in store.history(id)
        ]

    @app.get("/api/missions/{id}/revisions/{revision}")
    def revision(id: str, revision: int) -> Model:
        return store.revision(id, revision)

    @app.post("/api/missions/{id}/restore")
    def restore(id: str, body: Restore) -> Model:
        old = store.get(id)
        if old.archived:
            raise ValueError("Restore the archived mission to the active list first")
        if body.revision != old.revision:
            raise ValueError("Stale revision")
        m = store.revision(id, body.source_revision)
        m.archived = False
        m.baseline = None
        m.entities = {
            k: v for k, v in m.entities.items() if v.kind != "Baseline" and k != "baseline-approval"
        }
        if m.phase == "Baselined":
            m.phase = "Ready for baseline"
        review_restored_plans(m, old)
        review_restored_evidence(m, old)
        review_restored_assessments(m, old)
        for p in m.proposals.values():
            if p.status in ["submitted", "challenged"]:
                p.target_revision = old.revision + 1
        return store.save(
            m, "human", f"Restored from revision {body.source_revision}; history retained", old
        )

    @app.get("/api/missions/{id}/objects/{object_id}/relations")
    def relations(id: str, object_id: str) -> Payload:
        m = store.get(id)
        if object_id not in m.entities:
            raise KeyError("Object does not exist")
        return {
            "outgoing": m.entities[object_id].relations,
            "incoming": [
                {"source": e.id, "type": r.type}
                for e in m.entities.values()
                for r in e.relations
                if r.target == object_id
            ],
        }

    @app.get("/api/missions/{id}/export/{format}")
    def export(id: str, format: str, baseline_id: str | None = None) -> Response:
        m = store.baseline(id, baseline_id)
        if format == "json":
            data, media = json.dumps(m, indent=2), "application/json"
        elif format == "md":
            data, media = report(m), "text/markdown"
        elif format == "csv":
            data, media = csv_export(m), "text/csv"
        else:
            raise HTTPException(404, "Use json, md, or csv")
        return Response(
            data,
            media_type=media,
            headers={
                "Content-Disposition": f'attachment; filename="mission-{m["baseline"]}.{format}"'
            },
        )

    @app.get("/api/missions/{id}/events")
    async def events(id: str, request: Request) -> StreamingResponse:
        store.get(id)

        async def stream() -> AsyncIterator[str]:
            last = -1
            for _ in range(120):
                if await request.is_disconnected():
                    break
                current = await asyncio.to_thread(store.get, id)
                if current.revision != last:
                    last = current.revision
                    yield f"event: revision\ndata: {json.dumps({'revision': last, 'phase': current.phase})}\n\n"
                else:
                    yield ": heartbeat\n\n"
                await asyncio.sleep(1)

        return StreamingResponse(
            stream(), media_type="text/event-stream", headers={"Cache-Control": "no-cache"}
        )

    return app


app = create_app()
