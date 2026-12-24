import {
  test,
  expect,
  type APIRequestContext,
  type Page,
} from "@playwright/test";

async function evidenceMission(request: APIRequestContext, page: Page) {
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
  async function addSource(finding: "supports" | "contradicts") {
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
  return { button, panel, open, addSource };
}

test("review conflicting references without changing calculated results", async ({
  request,
  page,
}) => {
  const { panel, open, addSource } = await evidenceMission(request, page);
  await addSource("supports");
  await addSource("contradicts");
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

test("a new source requires a fresh assessment covering both sides", async ({
  request,
  page,
}) => {
  const { button, panel, open, addSource } = await evidenceMission(
    request,
    page,
  );
  await addSource("supports");
  const assessment = panel.getByRole("region", { name: "Evidence assessment" });
  async function propose() {
    await assessment
      .getByLabel("Assessment rationale")
      .fill("Compare acquisition and receipt timestamps");
    await assessment.getByLabel("Limitations").fill("Bench conditions only");
    await assessment
      .getByLabel("Follow-up action")
      .fill("Repeat with expected ground network load");
    await button("Propose assessment").click();
  }
  await button("Assess evidence").click();
  await propose();
  const review = page.locator(".proposal");
  await expect(review.getByText("supported", { exact: true })).toBeVisible();
  await expect(assessment.getByText(/Approved assessment/)).toHaveCount(0);
  await button("Approve verification assessment").click();
  await expect(assessment.getByText(/Approved assessment/)).toBeVisible();
  await addSource("contradicts");
  await expect(
    assessment.getByText("Previous assessment", { exact: true }),
  ).toBeVisible();
  await button("Reassess evidence").click();
  await propose();
  await expect(review.getByText("disputed", { exact: true })).toBeVisible();
  await expect(review.getByRole("button", { name: /Ground run/ })).toHaveCount(
    2,
  );
  await button("Approve verification assessment").click();
  await expect(assessment.getByText("disputed", { exact: true })).toBeVisible();
  await open();
  await panel
    .getByLabel("Show requirements")
    .selectOption("Disputed assessments");
  await expect(
    assessment.getByRole("button", { name: /Ground run/ }),
  ).toHaveCount(2);
  await expect(panel.getByText("selective · unverified")).toBeVisible();
  await expect(button("Revise assessment")).toBeEnabled();
  await assessment.screenshot({
    path: "test-results/verification-assessment.png",
  });
});

test("open a critical assessment finding and explicitly waive it after review", async ({
  request,
  page,
}) => {
  const { button, panel, open, addSource } = await evidenceMission(
    request,
    page,
  );
  await addSource("contradicts");
  await button("Assess evidence").click();
  const assessment = panel.getByRole("region", { name: "Evidence assessment" });
  await assessment
    .getByLabel("Assessment rationale")
    .fill("Recorded latency exceeded 30 minutes");
  await assessment.getByLabel("Limitations").fill("Only one run");
  await assessment
    .getByLabel("Follow-up action")
    .fill("Repeat with normal load");
  await button("Propose assessment").click();
  await button("Approve verification assessment").click();
  await button("Raise finding").click();
  const form = panel.getByRole("form", { name: "New assessment finding" });
  await form.getByLabel("Issue").fill("Receipt was five minutes late");
  await form.getByLabel("Severity").selectOption("critical");
  await expect(form.getByLabel("Responsible person or role")).toHaveValue(
    "Ground team",
  );
  await expect(form.getByLabel("Proposed resolution")).toHaveValue(
    "Repeat with normal load",
  );
  await button("Open finding").click();
  await button("Manage in Conflicts & review →").click();
  const review = page.getByRole("region", { name: "Assessment findings" });
  await expect(review.getByText(/Baseline approval is blocked/)).toBeVisible();
  await review.getByLabel("Review action").selectOption("waive");
  await review
    .getByLabel("Decision rationale")
    .fill("Accept delay during the conceptual study only");
  await expect(button("Waive finding")).toBeDisabled();
  await review.getByRole("checkbox", { name: /explicitly waive/ }).check();
  await button("Waive finding").click();
  await expect(
    review.getByText("critical · waived", { exact: true }),
  ).toBeVisible();
  await open();
  await button("Conflicts & review").click();
  await review.getByText("Finding history (2)").click();
  await expect(
    review.getByText("Accept delay during the conceptual study only"),
  ).toBeVisible();
  await review.getByLabel("Review action").selectOption("reopen");
  await review
    .getByLabel("Decision rationale")
    .fill("Revisit the timing before the next test");
  await button("Reopen finding").click();
  await expect(
    review.getByText("critical · open", { exact: true }),
  ).toBeVisible();
  await review.screenshot({ path: "test-results/assessment-findings.png" });
  await button("Traceability").click();
  const trace = page.getByRole("region", { name: "Traceability explorer" });
  await trace
    .getByRole("button", { name: "Show affected requirements" })
    .click();
  await expect(trace.getByText(/1 of 5 requirements shown/)).toBeVisible();
  await expect(
    trace.getByRole("button", { name: "Show gaps · No current assessment" }),
  ).toContainText("1 / 5");
  await trace
    .getByRole("button", { name: "Receipt was five minutes late" })
    .click();
  await expect(page.getByRole("dialog")).toContainText(
    "Receipt was five minutes late",
  );
});
