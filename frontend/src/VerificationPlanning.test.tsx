import { fireEvent, render, screen } from "@testing-library/react";
import { expect, test, vi } from "vitest";
import VerificationPlanning from "./VerificationPlanning";
import AssessmentFindings, { blocksBaseline } from "./AssessmentFindings";
import type { Model } from "./types";

function fixture() {
  const req = {
    id: "latency",
    kind: "Requirement",
    title: "Deliver imagery",
    revision: 5,
    state: "accepted",
    data: {
      verification_method: "analysis",
      level: "system",
      priority: "must",
    },
  };
  return {
    id: "mission",
    revision: 9,
    selected: "selective",
    entities: {
      latency: req,
      lifetime: { ...req, id: "lifetime", title: "Operate for two years" },
      "check-latency-selective": {
        kind: "VerificationItem",
        state: "accepted",
        data: { status: "pass" },
      },
      "check-latency-wide": {
        kind: "VerificationItem",
        state: "stale",
        data: { status: "pass" },
      },
      "verification-plan-latency": {
        kind: "VerificationPlan",
        revision: 8,
        state: "accepted",
        data: {
          requirement: "latency",
          requirement_revision: 5,
          method: "test",
          level: "system",
          responsible: "Ground team",
          review_point: "Acceptance",
          rationale: "Exercise end-to-end",
          success_criterion: "Within deadline",
          required_evidence: "Delivery logs",
        },
      },
    },
  } as unknown as Model;
}

test("filters separate plans from verification results and respect the selected concept", () => {
  const model = fixture();
  const props = { act: vi.fn(), onInspect: vi.fn(), busy: false };
  const { rerender } = render(
    <VerificationPlanning {...props} model={model} />,
  );
  fireEvent.click(screen.getByText("Inspect requirement"));
  expect(props.onInspect).toHaveBeenCalledWith("latency");
  expect(screen.getByText("wide · stale")).toBeVisible();
  expect(screen.getByText("selective (selected) · pass")).toBeVisible();
  fireEvent.change(screen.getByLabelText("Show requirements"), {
    target: { value: "Unresolved checks" },
  });
  expect(screen.queryByText("Approved plan")).not.toBeInTheDocument();
  expect(
    screen.getByRole("heading", { name: "Operate for two years" }),
  ).toBeVisible();
  rerender(
    <VerificationPlanning {...props} model={{ ...model, selected: null }} />,
  );
  fireEvent.change(screen.getByLabelText("Search plans"), {
    target: { value: "ground team" },
  });
  expect(screen.getByText("Approved plan")).toBeVisible();
  expect(props.act).not.toHaveBeenCalled();
});

test("a previous plan needs explicit resubmission and cannot be proposed during impact review or on a baseline", () => {
  const model = fixture();
  const props = { act: vi.fn(), onInspect: vi.fn(), busy: false };
  model.entities.latency.revision++;
  const { rerender } = render(
    <VerificationPlanning {...props} model={model} />,
  );
  expect(screen.getByText("Previous plan")).toBeVisible();
  fireEvent.click(screen.getByText("Review previous plan"));
  fireEvent.click(screen.getByText("Propose verification plan"));
  expect(props.act).toHaveBeenCalledWith(
    "/requirements/latency/verification-plan",
    {
      method: "test",
      level: "system",
      responsible: "Ground team",
      review_point: "Acceptance",
      rationale: "Exercise end-to-end",
      success_criterion: "Within deadline",
      required_evidence: "Delivery logs",
    },
  );
  rerender(
    <VerificationPlanning {...props} model={{ ...model, baseline: "saved" }} />,
  );
  expect(
    screen.queryByText("Propose verification plan"),
  ).not.toBeInTheDocument();
  model.entities.latency.state = "stale";
  rerender(<VerificationPlanning {...props} model={model} />);
  expect(screen.getByText(/Complete the impact review/)).toBeVisible();
  expect(
    screen.queryByText("Propose verification plan"),
  ).not.toBeInTheDocument();
});

test("empty, blank and pending plans cannot be submitted", () => {
  const model = fixture();
  const props = { act: vi.fn(), onInspect: vi.fn(), busy: false };
  const { rerender } = render(
    <VerificationPlanning {...props} model={{ ...model, entities: {} }} />,
  );
  expect(screen.getByText(/Approve the initial requirements/)).toBeVisible();
  rerender(<VerificationPlanning {...props} model={model} />);
  fireEvent.click(screen.getByText("Revise plan"));
  fireEvent.change(screen.getByLabelText("Required evidence"), {
    target: { value: "    " },
  });
  expect(screen.getByText("Propose verification plan")).toBeDisabled();
  fireEvent.change(screen.getByLabelText("Required evidence"), {
    target: { value: "Flight logs" },
  });
  expect(screen.getByText("Propose verification plan")).toBeEnabled();
  rerender(<VerificationPlanning {...props} busy model={model} />);
  expect(screen.getByText("Propose verification plan")).toBeDisabled();
});

function evidenceFixture() {
  const model = fixture();
  model.entities["verification-plan-latency"].id = "verification-plan-latency";
  for (const [id, finding] of [
    ["first", "supports"],
    ["second", "contradicts"],
  ]) {
    model.entities[id] = {
      ...model.entities.latency,
      id,
      kind: "Evidence",
      state: "accepted",
      data: {
        record_type: "verification_evidence",
        requirement: "latency",
        requirement_revision: 5,
        plan: "verification-plan-latency",
        plan_revision: 8,
        source: id + " archive",
        locator: "Table 7",
        finding,
        excerpt: "<b>Untrusted observation</b>",
        accessed_on: "2026-02-28",
      },
    };
  }
  return model;
}

test("only current opposing assessments conflict and earlier evidence remains readable", () => {
  const model = evidenceFixture();
  const props = { act: vi.fn(), onInspect: vi.fn(), busy: false };
  const { rerender } = render(
    <VerificationPlanning {...props} model={model} />,
  );
  expect(screen.getByRole("status")).toHaveTextContent("Conflicting evidence");
  fireEvent.change(screen.getByLabelText("Show requirements"), {
    target: { value: "Conflicting evidence" },
  });
  model.entities.second.data.plan_revision = 7;
  rerender(<VerificationPlanning {...props} model={model} />);
  expect(
    screen.getByText("No requirements match these filters."),
  ).toBeVisible();
  fireEvent.change(screen.getByLabelText("Show requirements"), {
    target: { value: "Planned" },
  });
  expect(screen.queryByRole("status")).not.toBeInTheDocument();
  fireEvent.click(screen.getByText("Earlier evidence (1)"));
  fireEvent.click(screen.getByText(/second archive · Table 7/));
  expect(
    screen
      .getAllByText("<b>Untrusted observation</b>")
      .some((el) => el.closest("details")?.open),
  ).toBe(true);
  expect(props.act).not.toHaveBeenCalled();
});

test("missing evidence excludes unplanned requirements and baselines remain read-only", () => {
  const model = evidenceFixture();
  model.entities.first.state = "superseded";
  model.entities.second.data.requirement_revision = 4;
  const props = { act: vi.fn(), onInspect: vi.fn(), busy: false };
  const { rerender } = render(
    <VerificationPlanning {...props} model={model} />,
  );
  fireEvent.change(screen.getByLabelText("Show requirements"), {
    target: { value: "Missing evidence" },
  });
  expect(screen.queryByText("Operate for two years")).not.toBeInTheDocument();
  expect(screen.getByText("Add evidence")).toBeEnabled();
  expect(screen.getByText("Earlier evidence (2)")).toBeVisible();
  rerender(
    <VerificationPlanning
      {...props}
      model={{ ...model, baseline: "snapshot" }}
    />,
  );
  expect(screen.queryByText("Add evidence")).not.toBeInTheDocument();
  expect(screen.getByText("Earlier evidence (2)")).toBeVisible();
});

test("inconclusive sources are searchable without claiming verification", () => {
  const model = evidenceFixture();
  model.entities.first.data.finding = "inconclusive";
  render(
    <VerificationPlanning
      model={model}
      busy={true}
      act={vi.fn()}
      onInspect={vi.fn()}
    />,
  );
  fireEvent.change(screen.getByLabelText("Search plans"), {
    target: { value: "first archive" },
  });
  expect(screen.queryByRole("status")).not.toBeInTheDocument();
  expect(
    screen.getByText(/first archive · Table 7/, { selector: "summary" }),
  ).toHaveTextContent("Inconclusive");
  expect(screen.getByText("Add evidence")).toBeDisabled();
  expect(screen.getByText("wide · stale")).toBeVisible();
});

function assessedFixture() {
  const model = evidenceFixture();
  model.entities["verification-assessment-latency"] = {
    ...model.entities.latency,
    id: "verification-assessment-latency",
    kind: "Claim",
    revision: 11,
    data: {
      record_type: "verification_assessment",
      requirement: "latency",
      requirement_revision: 5,
      plan: "verification-plan-latency",
      plan_revision: 8,
      success_criterion: "Within deadline",
      evidence_revisions: { first: 5, second: 5 },
      conclusion: "disputed",
      rationale: "Compare timestamps",
      limitations: "Bench conditions",
      follow_up: "Request more data",
    },
  };
  return model;
}

test("assessment submits review notes only and requires current sources", () => {
  const model = evidenceFixture();
  const act = vi.fn();
  render(
    <VerificationPlanning
      model={model}
      busy={false}
      act={act}
      onInspect={vi.fn()}
    />,
  );
  fireEvent.change(screen.getByLabelText("Show requirements"), {
    target: { value: "Awaiting assessment" },
  });
  expect(screen.queryByText("Operate for two years")).not.toBeInTheDocument();
  fireEvent.click(screen.getByText("Assess evidence"));
  expect(screen.getByText("Propose assessment")).toBeDisabled();
  for (const [label, value] of [
    ["Assessment rationale", "Compare observations"],
    ["Limitations", "Bench only"],
    ["Follow-up action", "Repeat test"],
  ]) {
    fireEvent.change(screen.getByLabelText(label), { target: { value } });
  }
  fireEvent.click(screen.getByText("Propose assessment"));
  expect(act).toHaveBeenCalledWith(
    "/requirements/latency/verification-assessment",
    {
      rationale: "Compare observations",
      limitations: "Bench only",
      follow_up: "Repeat test",
    },
  );
  expect(screen.queryByText(/Approved assessment/)).not.toBeInTheDocument();
});

test("disputed assessment links to exact source revisions and is read-only on a baseline", () => {
  const model = assessedFixture();
  const props = { act: vi.fn(), busy: false, onInspect: vi.fn() };
  const { rerender } = render(
    <VerificationPlanning model={model} {...props} />,
  );
  fireEvent.change(screen.getByLabelText("Show requirements"), {
    target: { value: "Disputed assessments" },
  });
  expect(screen.getByText("disputed", { exact: true })).toBeVisible();
  fireEvent.click(
    screen.getByRole("button", { name: /second archive · Table 7 · r5/ }),
  );
  expect(props.onInspect).toHaveBeenCalledWith("second");
  fireEvent.click(screen.getByText("Revise assessment"));
  expect(screen.getByText("Propose assessment")).toBeDisabled();
  rerender(
    <VerificationPlanning model={{ ...model, baseline: "saved" }} {...props} />,
  );
  expect(screen.queryByText("Propose assessment")).not.toBeInTheDocument();
  expect(screen.queryByText("Raise finding")).not.toBeInTheDocument();
  expect(screen.getByText("Request more data")).toBeVisible();
});

test("a changed source revision cannot inherit the prior assessment", () => {
  const model = assessedFixture();
  model.entities.first.revision++;
  render(
    <VerificationPlanning
      model={model}
      busy={false}
      act={vi.fn()}
      onInspect={vi.fn()}
    />,
  );
  fireEvent.change(screen.getByLabelText("Show requirements"), {
    target: { value: "Awaiting assessment" },
  });
  fireEvent.click(screen.getByText("Previous assessment"));
  expect(screen.queryByText("Raise finding")).not.toBeInTheDocument();
  expect(screen.getByText("first · r5 (historical)")).toBeVisible();
  expect(
    screen.queryByRole("button", { name: /first archive · Table 7 · r5/ }),
  ).not.toBeInTheDocument();
  fireEvent.click(screen.getByText("Reassess evidence"));
  expect(screen.getByLabelText("Limitations")).toHaveValue("");
});

test("open a finding using the plan assignment and approved follow-up", () => {
  const model = assessedFixture();
  const act = vi.fn();
  render(
    <VerificationPlanning
      model={model}
      busy={false}
      act={act}
      onInspect={vi.fn()}
    />,
  );
  fireEvent.change(screen.getByLabelText("Show requirements"), {
    target: { value: "Disputed assessments" },
  });
  fireEvent.click(screen.getByText("Raise finding"));
  fireEvent.change(screen.getByLabelText("Issue"), {
    target: { value: "Delay under load" },
  });
  fireEvent.click(screen.getByText("Open finding"));
  expect(act).toHaveBeenCalledWith(
    "/requirements/latency/assessment-findings",
    {
      issue: "Delay under load",
      responsible: "Ground team",
      review_point: "Acceptance",
      severity: "major",
      proposed_resolution: "Request more data",
    },
  );
});

function findingFixture() {
  const model = assessedFixture();
  const claim = model.entities["verification-assessment-latency"];
  model.entities.issue = {
    ...claim,
    id: "issue",
    kind: "ReviewFinding",
    state: "open",
    data: {
      record_type: "assessment_finding",
      requirement: "latency",
      assessment: claim.id,
      assessment_revision: 11,
      criterion: "Within deadline",
      conclusion: "disputed",
      severity: "critical",
      issue: "Delay under load",
      history: [],
      available_actions: ["propose", "waive"],
    },
  };
  return model;
}

test("waiver confirmation is explicit and cleared on an action change", () => {
  const model = findingFixture();
  const act = vi.fn();
  render(
    <AssessmentFindings
      model={model}
      act={act}
      busy={false}
      onInspect={vi.fn()}
    />,
  );
  const select = screen.getByLabelText("Review action");
  expect(screen.queryByText("Reject finding")).not.toBeInTheDocument();
  fireEvent.change(select, { target: { value: "waive" } });
  fireEvent.change(screen.getByLabelText("Decision rationale"), {
    target: { value: "Study only" },
  });
  const submit = screen.getByRole("button", { name: "Waive finding" });
  expect(submit).toBeDisabled();
  fireEvent.click(screen.getByRole("checkbox"));
  expect(submit).toBeEnabled();
  fireEvent.change(select, { target: { value: "propose" } });
  expect(screen.getByLabelText("Resolution for review")).toHaveValue("");
  fireEvent.change(screen.getByLabelText("Resolution for review"), {
    target: { value: "Retest under load" },
  });
  fireEvent.click(screen.getByRole("button", { name: "Propose resolution" }));
  expect(act).toHaveBeenCalledWith("/assessment-findings/issue/actions", {
    action: "propose",
    reason: "Retest under load",
    confirm_waiver: false,
  });
});

test("earlier assessments keep their blockers and cannot be edited on a baseline", () => {
  const model = findingFixture();
  model.entities["verification-assessment-latency"].revision++;
  const item = model.entities.issue;
  item.state = "proposed";
  expect(blocksBaseline(item)).toBe(true);
  expect(blocksBaseline({ ...item, state: "resolved" })).toBe(false);
  expect(
    blocksBaseline({ ...item, data: { ...item.data, severity: "major" } }),
  ).toBe(false);
  const props = { act: vi.fn(), onInspect: vi.fn() };
  const { rerender } = render(
    <AssessmentFindings model={model} busy {...props} />,
  );
  expect(screen.getByLabelText("Review action")).toBeDisabled();
  expect(screen.getByText(/earlier assessment/)).toBeVisible();
  expect(
    screen.queryByText("Inspect source assessment"),
  ).not.toBeInTheDocument();
  item.state = "waived";
  rerender(
    <AssessmentFindings
      model={{ ...model, baseline: "saved" }}
      busy={false}
      {...props}
    />,
  );
  expect(screen.queryByLabelText("Review action")).not.toBeInTheDocument();
  expect(screen.getByText("critical · waived")).toBeVisible();
});
