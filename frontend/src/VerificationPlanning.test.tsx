import { fireEvent, render, screen } from "@testing-library/react";
import { expect, test, vi } from "vitest";
import VerificationPlanning from "./VerificationPlanning";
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
