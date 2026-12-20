import { test, expect } from "@playwright/test";

test("review conflicting references without changing calculated results", async ({
  request,
  page,
}) => {
  const name = "Evidence review " + Date.now();
  const scenario = await (await request.get("/api/scenario")).json();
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
      reason: "Review source fixture",
    });
  }
  await approve();
  await post("advance");
  await approve();
  await post("requirements/req-latency/verification-plan", {
    method: "test",
    level: "system",
    success_criterion: "Deliver within 30 minutes",
    required_evidence: "Acquisition and receipt logs",
    responsible: "Ground team",
    review_point: "Acceptance",
    rationale: "Exercise end-to-end delay",
  });
  await approve();
  const button = (name: string) =>
    page.getByRole("button", { name, exact: true });
  const panel = page.getByRole("region", { name: "Verification planning" });
  async function open() {
    await page.goto("/");
    await button(name + " →").click();
    await button("Verification planning").click();
    await panel.getByRole("button", { name: /req-latency/ }).click();
  }
  await open();
  for (const finding of ["supports", "contradicts"]) {
    await button("Add evidence").click();
    const form = page.getByRole("form", { name: "New evidence record" });
    const source = finding === "supports" ? "Ground run 12" : "Ground run 13";
    await form.getByLabel("Source and version").fill(source);
    await form.getByLabel("Source location").fill("Table 7");
    await form.getByLabel("Access date").fill("2026-01-02");
    await form.getByLabel("Finding against criterion").selectOption(finding);
    await form
      .getByLabel("Excerpt or data reference")
      .fill(finding === "supports" ? "28 minutes" : "35 minutes");
    await form.getByLabel("Provenance").fill("Ground team archive");
    await form.getByLabel("Trust assessment").fill("Bench results only");
    await form
      .getByLabel("Finding rationale")
      .fill("Compared elapsed time with the deadline");
    await button("Propose evidence").click();
    const review = page.locator(".proposal");
    await expect(review.getByText(source, { exact: true })).toBeVisible();
    await expect(review.getByText(/Deliver within 30 minutes/)).toBeVisible();
    await expect(
      panel.locator(".source-entry summary").filter({ hasText: source }),
    ).toHaveCount(0);
    await button("Approve verification evidence").click();
    await expect(
      panel.locator(".source-entry summary").filter({ hasText: source }),
    ).toBeVisible();
  }
  await open();
  await panel
    .getByLabel("Show requirements")
    .selectOption("Conflicting evidence");
  await expect(panel.getByRole("status")).toContainText("Conflicting evidence");
  await expect(panel.getByText("selective · unverified")).toBeVisible();
  await expect(panel.locator(".source-entry")).toHaveCount(2);
  await panel.locator("summary").filter({ hasText: "Ground run 13" }).click();
  await expect(panel.getByText("35 minutes")).toBeVisible();
  await panel.screenshot({ path: "test-results/verification-evidence.png" });
});
