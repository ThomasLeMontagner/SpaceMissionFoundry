import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { expect, test, vi } from "vitest";
import TraceabilityView from "./TraceabilityView";
import { request, download } from "./api";
import type { Model } from "./types";
vi.mock("./api", () => ({ request: vi.fn(), download: vi.fn() }));
const report = {
  mission_id: "m",
  revision: 7,
  scope: "Links are not verification",
  objects: { r: { title: "Observe" }, c: { title: "Thermal payload" } },
  requirements: [
    {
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
  render(<TraceabilityView model={model} onInspect={inspect} />);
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
      requirements: [],
    });
  const { rerender } = render(
    <TraceabilityView model={model} onInspect={vi.fn()} />,
  );
  rerender(
    <TraceabilityView model={{ ...model, id: "other" }} onInspect={vi.fn()} />,
  );
  await screen.findByText(/0 of 0 requirements/);
  resolve(report);
  await waitFor(() =>
    expect(screen.queryByText(/1 of 1 requirements/)).not.toBeInTheDocument(),
  );
});
