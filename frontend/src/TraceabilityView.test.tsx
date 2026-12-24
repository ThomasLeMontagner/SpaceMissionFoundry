import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { expect, test, vi } from "vitest";
import TraceabilityView from "./TraceabilityView";
import { request, download } from "./api";
import type { Model } from "./types";
vi.mock("./api", () => ({ request: vi.fn(), download: vi.fn() }));
const results = { pass: 0, fail: 0, unverified: 1, stale: 0 };
const report = {
  coverage: {
    total: 1,
    complete: 0,
    planned: 0,
    evidenced: 0,
    assessed: 0,
    blocked: 0,
    checks: { wide: results, selective: results },
  },
  mission_id: "m",
  revision: 7,
  scope: "Links are not verification",
  objects: { r: { title: "Observe" }, c: { title: "Thermal payload" } },
  requirements: [
    {
      coverage: {
        complete: false,
        plan: null,
        sources: [],
        assessment: null,
        conclusion: null,
        critical_findings: [],
        checks: { wide: "unverified", selective: "unverified" },
      },
      id: "r",
      title: "Observe",
      state: "accepted",
      parents: [],
      ancestors: [],
      objectives: [],
      functions: [],
      direct_components: ["c"],
      component_paths: [],
      warnings: ["No originating objective reachable"],
    },
  ],
};
const model = {
  id: "m",
  revision: 7,
  entities: { r: {}, c: {} },
} as unknown as Model;

test("filters by target, inspects objects and exports the pinned revision", async () => {
  vi.mocked(request).mockResolvedValue(report);
  const inspect = vi.fn();
  render(
    <TraceabilityView model={model} onPlan={vi.fn()} onInspect={inspect} />,
  );
  await screen.findByRole("table");
  fireEvent.change(screen.getByLabelText("Search traceability"), {
    target: { value: "Thermal payload" },
  });
  expect(screen.getByText(/1 of 1 requirements/)).toBeInTheDocument();
  fireEvent.click(screen.getByRole("button", { name: "Thermal payload" }));
  expect(inspect).toHaveBeenCalledWith("c");
  fireEvent.click(screen.getByText("Export traceability CSV"));
  await waitFor(() =>
    expect(download).toHaveBeenCalledWith(
      "/missions/m/traceability/export/csv?revision=7",
      "csv",
      "traceability-r7.csv",
    ),
  );
  fireEvent.change(screen.getByLabelText("Search traceability"), {
    target: { value: "missing term" },
  });
  expect(screen.getByText(/No matching requirements/)).toBeInTheDocument();
});

test("late responses cannot replace another mission's report", async () => {
  let resolve!: (value: any) => void;
  vi.mocked(request)
    .mockImplementationOnce(
      () =>
        new Promise((r) => {
          resolve = r;
        }),
    )
    .mockResolvedValueOnce({
      ...report,
      mission_id: "other",
      coverage: { ...report.coverage, total: 0 },
      requirements: [],
    });
  const { rerender } = render(
    <TraceabilityView model={model} onPlan={vi.fn()} onInspect={vi.fn()} />,
  );
  rerender(
    <TraceabilityView
      model={{ ...model, id: "other" }}
      onPlan={vi.fn()}
      onInspect={vi.fn()}
    />,
  );
  await screen.findByText(/0 of 0 requirements/);
  expect(
    screen.getByText(/Approve requirements to see coverage/),
  ).toBeVisible();
  resolve(report);
  await waitFor(() =>
    expect(screen.queryByText(/1 of 1 requirements/)).not.toBeInTheDocument(),
  );
});

test("coverage gaps combine with search and preserve mission-wide totals", async () => {
  const base = report.requirements[0];
  const second = {
    ...base,
    id: "b",
    title: "Deliver",
    warnings: [],
    coverage: {
      ...base.coverage,
      complete: true,
      plan: "plan",
      sources: ["x"],
      assessment: "a",
      conclusion: "disputed",
      checks: { wide: "pass", selective: "fail" },
    },
  };
  vi.mocked(request).mockResolvedValue({
    ...report,
    coverage: {
      ...report.coverage,
      total: 2,
      complete: 1,
      planned: 1,
      evidenced: 1,
      assessed: 1,
      checks: {
        wide: { ...results, pass: 1 },
        selective: { ...results, fail: 1 },
      },
    },
    requirements: [base, second],
  });
  const onPlan = vi.fn();
  render(
    <TraceabilityView model={model} onInspect={vi.fn()} onPlan={onPlan} />,
  );
  const gap = await screen.findByRole("button", {
    name: /Show gaps · No current evidence/,
  });
  expect(gap).toHaveTextContent("50%");
  fireEvent.click(gap);
  expect(screen.getByText(/1 of 2 requirements shown/)).toBeVisible();
  expect(screen.queryByRole("button", { name: "Deliver" })).toBeNull();
  fireEvent.change(screen.getByLabelText("Search traceability"), {
    target: { value: "Deliver" },
  });
  expect(screen.getByText(/0 of 2 requirements shown/)).toBeVisible();
  expect(gap).toHaveTextContent("1 / 2");
  const select = screen.getByLabelText("Coverage filter");
  for (const value of ["disputed", "failed", "selective"]) {
    fireEvent.change(select, { target: { value } });
    expect(screen.getByRole("button", { name: "Deliver" })).toBeVisible();
  }
  fireEvent.click(
    screen.getByRole("button", { name: "Open verification planning" }),
  );
  expect(onPlan).toHaveBeenCalledWith("b");
  fireEvent.change(select, { target: { value: "wide" } });
  expect(screen.getByText(/0 of 2 requirements shown/)).toBeVisible();
});
