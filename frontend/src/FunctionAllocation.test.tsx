import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { expect, test, vi } from "vitest";
import FunctionAllocation from "./FunctionAllocation";
import { request } from "./api";
import type { Model } from "./types";
vi.mock("./api", () => ({ request: vi.fn() }));

test("legacy declarations require a separately reviewed proposal", async () => {
  vi.mocked(request).mockResolvedValue({
    revision: 3,
    functions: [
      {
        id: "detect",
        title: "Detect events",
        state: "accepted",
        targets: [],
        legacy_target: "imager",
      },
    ],
    components: [
      { id: "imager", title: "Payload", state: "accepted", functions: [] },
    ],
    findings: [],
  });
  const model = {
    id: "m",
    revision: 3,
    entities: {
      detect: { title: "Detect events" },
      imager: { title: "Payload" },
    },
  } as unknown as Model;
  const act = vi.fn().mockResolvedValue(undefined),
    inspect = vi.fn();
  render(
    <FunctionAllocation
      model={model}
      busy={false}
      act={act}
      onInspect={inspect}
    />,
  );
  fireEvent.click(
    await screen.findByRole("button", { name: "Use legacy declaration" }),
  );
  expect(act).not.toHaveBeenCalled();
  expect(screen.getByLabelText("imager — Payload")).toBeChecked();
  fireEvent.change(screen.getByLabelText("Function allocation rationale"), {
    target: { value: "Review physical responsibility" },
  });
  fireEvent.click(
    screen.getByRole("button", {
      name: "Propose function allocation for approval",
    }),
  );
  await waitFor(() =>
    expect(act).toHaveBeenCalledWith("/objects/detect/edit", {
      changes: { allocation_ids: ["imager"] },
      reason: "Review physical responsibility",
    }),
  );
  fireEvent.click(screen.getByRole("button", { name: "Payload" }));
  expect(inspect).toHaveBeenCalledWith("imager");
});
