import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { expect, test, vi } from "vitest";
import InterfaceChecks from "./InterfaceChecks";
import { fetchExport, download } from "./api";
import type { Model } from "./types";

vi.mock("./api", () => ({ fetchExport: vi.fn(), download: vi.fn() }));

function checks(revision: number, state = "accepted") {
  const model = {
    id: "m",
    revision,
    entities: {
      cable: {
        id: "cable",
        title: "Cable",
        kind: "Interface",
        state,
        data: {},
      },
    },
  } as unknown as Model;
  return <InterfaceChecks model={model} busy={true} onInspect={vi.fn()} />;
}

test("a draft stays pinned to its revision, hides after changes and retries errors", async () => {
  const { rerender } = render(checks(3, "proposed"));
  expect(
    screen.queryByRole("button", { name: "Preview ICD" }),
  ).not.toBeInTheDocument();
  rerender(checks(4));
  vi.mocked(fetchExport)
    .mockRejectedValueOnce(Error("Connection lost"))
    .mockResolvedValueOnce(new Response("<h1>Cable</h1>"));
  fireEvent.click(screen.getByRole("button", { name: "Preview ICD" }));
  expect(await screen.findByRole("alert")).toHaveTextContent("Connection lost");
  fireEvent.click(screen.getByRole("button", { name: "Preview ICD" }));
  const frame = await screen.findByTitle("Interface control document preview");
  expect(fetchExport).toHaveBeenLastCalledWith(
    "/missions/m/interface-control?revision=4",
  );
  expect(frame).toHaveAttribute("sandbox", "");
  expect(frame).toHaveAttribute("srcdoc", "<h1>Cable</h1>");
  expect(screen.queryByRole("alert")).not.toBeInTheDocument();
  rerender(checks(5));
  expect(frame).not.toBeInTheDocument();
  fireEvent.click(screen.getByRole("button", { name: "Download ICD (HTML)" }));
  await waitFor(() =>
    expect(download).toHaveBeenCalledWith(
      "/missions/m/interface-control?revision=5",
      "html",
      "interface-control-r5.html",
    ),
  );
});
