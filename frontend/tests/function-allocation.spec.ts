import { test, expect } from "@playwright/test";

test("owner adopts legacy function allocation through separate approval", async ({
  page,
  request,
}) => {
  const scenario = await (await request.get("/api/scenario")).json();
  const name = "Function allocation " + Date.now();
  let m = await (
    await request.post("/api/missions", {
      data: { name, brief: scenario.brief },
    })
  ).json();
  async function post(path: string, body: object = {}) {
    const result = await request.post(`/api/missions/${m.id}/${path}`, {
      data: { revision: m.revision, ...body },
    });
    expect(result.ok(), await result.text()).toBeTruthy();
    m = await result.json();
  }
  for (let i = 0; i < 3; i++) {
    const p: any = Object.values(m.proposals).find(
      (p: any) => p.status === "submitted",
    );
    await post(`proposals/${p.id}/decision`, {
      action: "accept",
      reason: "Prepare allocation fixture",
    });
    await post("advance");
  }
  await page.goto("/");
  await page.getByRole("button", { name: name + " →", exact: true }).click();
  await expect(
    page.getByText("Working · validating and recording model changes…", {
      exact: true,
    }),
  ).not.toBeVisible();
  await page
    .getByRole("button", { name: "Architectures", exact: true })
    .click();
  const panel = page.getByRole("region", {
    name: "Functional allocation",
    exact: true,
  });
  await panel.getByLabel("Function to allocate").selectOption("detect");
  await panel
    .getByRole("button", { name: "Use legacy declaration", exact: true })
    .click();
  await panel
    .getByLabel("Function allocation rationale")
    .fill("Payload implements the thermal detection function");
  await panel
    .getByRole("button", { name: "Propose function allocation for approval" })
    .click();
  let saved = await (await request.get(`/api/missions/${m.id}`)).json();
  expect(saved.entities.detect.data.allocated_element).toBe("imager");
  expect(
    saved.entities.detect.relations.some((r: any) => r.type === "allocated_to"),
  ).toBeFalsy();
  await page.getByRole("button", { name: /Conflicts.*review/i }).click();
  await page
    .getByRole("button", { name: "Approve design change", exact: true })
    .click();
  await expect(
    page.getByRole("heading", { name: "Review affected design content" }),
  ).toBeVisible();
  await page
    .getByRole("checkbox", {
      name: "I reviewed the affected assumptions, requirements and design inputs and reaffirm this content.",
      exact: true,
    })
    .check();
  await page
    .getByRole("button", { name: "Confirm impact review", exact: true })
    .click();
  await expect(
    page.getByText("Working · validating and recording model changes…", {
      exact: true,
    }),
  ).not.toBeVisible();
  await page
    .getByRole("button", { name: "Architectures", exact: true })
    .click();
  await panel.getByLabel("Function to allocate").selectOption("detect");
  await expect(
    panel.getByText("Current explicit assignments: imager — Thermal payload"),
  ).toBeVisible();
  await expect(
    panel.getByRole("button", { name: "Use legacy declaration" }),
  ).toHaveCount(0);
  saved = await (await request.get(`/api/missions/${m.id}`)).json();
  expect(saved.entities.detect.data.allocated_element).toBeUndefined();
  await panel.screenshot({ path: "test-results/function-allocation.png" });
});
