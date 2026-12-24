import { test, expect } from "@playwright/test";

test("traceability shows explicit paths, filters and exports a revision without changing it", async ({
  page,
  request,
}) => {
  const scenario = await (await request.get("/api/scenario")).json();
  const name = "Traceability " + Date.now();
  let m = await (
    await request.post("/api/missions", {
      data: { name, brief: scenario.brief },
    })
  ).json();
  async function post(path: string, body: object = {}) {
    const response = await request.post(`/api/missions/${m.id}/${path}`, {
      data: { revision: m.revision, ...body },
    });
    expect(response.ok(), await response.text()).toBeTruthy();
    m = await response.json();
  }
  async function approve() {
    const p: any = Object.values(m.proposals).find(
      (p: any) => p.status === "submitted",
    );
    await post(`proposals/${p.id}/decision`, {
      action: "accept",
      reason: "Prepare traceability fixture",
    });
  }
  for (let i = 0; i < 3; i++) {
    await approve();
    await post("advance");
  }
  for (const [id, targets] of [
    ["req-observe", ["detect"]],
    ["detect", ["imager"]],
  ] as const) {
    await post(`objects/${id}/edit`, {
      changes: { allocation_ids: targets },
      reason: "Review explicit responsibility",
    });
    await approve();
    await post("review-impact", {
      confirm: true,
      reason: "Reassess affected content",
    });
    await post("advance");
  }
  const before = m;
  await page.goto("/");
  await page.getByRole("button", { name: name + " →", exact: true }).click();
  await expect(
    page.getByText("Working · validating and recording model changes…", {
      exact: true,
    }),
  ).not.toBeVisible();
  await page.getByRole("button", { name: "Traceability", exact: true }).click();
  const panel = page.getByRole("region", { name: "Traceability explorer" });
  const metrics = panel.getByRole("region", { name: "Requirement coverage" });
  const structural = metrics.getByRole("button", {
    name: "Show gaps · Structural findings",
  });
  await expect(structural).toContainText("1 / 5");
  await expect(structural).toContainText("20%");
  await structural.click();
  await expect(panel.getByText(/4 of 5 requirements shown/)).toBeVisible();
  await expect(panel.getByLabel("Coverage filter")).toHaveValue("complete");
  await structural.click();
  await panel.getByLabel("Search traceability").fill("Thermal payload");
  await expect(panel.getByText(/1 of 5 requirements shown/)).toBeVisible();
  await expect(
    panel.getByRole("table").getByRole("button", { name: "Thermal payload" }),
  ).toBeVisible();
  await panel
    .getByRole("table")
    .getByRole("button", { name: /shall acquire wildfire/ })
    .click();
  await expect(
    panel.getByRole("heading", { name: /shall acquire wildfire/ }),
  ).toBeFocused();
  const downloadEvent = page.waitForEvent("download");
  await panel.getByRole("button", { name: "Export traceability JSON" }).click();
  const downloaded = await downloadEvent;
  expect(downloaded.suggestedFilename()).toBe(
    `traceability-r${m.revision}.json`,
  );
  const data = await (
    await request.get(
      `/api/missions/${m.id}/traceability/export/json?revision=${m.revision}`,
    )
  ).json();
  expect(data.requirements).toHaveLength(5);
  expect(await (await request.get(`/api/missions/${m.id}`)).json()).toEqual(
    before,
  );
  expect(data.coverage.total).toBe(5);
  expect(data.coverage.complete).toBe(1);
  await panel.screenshot({ path: "test-results/traceability.png" });
  await panel
    .getByRole("button", { name: "Open verification planning" })
    .click();
  await expect(
    page
      .getByRole("region", { name: "Verification planning" })
      .getByRole("button", { name: /req-observe/ }),
  ).toHaveAttribute("aria-pressed", "true");
  await expect(
    page.getByRole("article", { name: "Verification plan details" }),
  ).toBeFocused();
});
