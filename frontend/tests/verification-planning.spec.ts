import { test, expect } from "@playwright/test";

test("verification plan needs approval, survives reload and leaves checks unresolved", async ({
  page,
}) => {
  const missionName = "Verification planning " + Date.now();
  await page.goto("/");
  await expect(page.getByLabel("Natural-language mission brief")).toHaveValue(
    /Design a 12U CubeSat/,
  );
  await page.getByLabel("Mission name").fill(missionName);
  const button = (name: string) =>
    page.getByRole("button", { name, exact: true });
  await button("Create mission →").click();
  await button("Approve assumptions").click();
  await button("Advance workflow →").click();
  await button("Approve requirements").click();
  await button("Verification planning").click();
  const panel = page.getByRole("region", { name: "Verification planning" });
  await panel.getByRole("button", { name: /req-latency/ }).click();
  await expect(panel.getByLabel("Verification method")).toHaveValue("analysis");
  await panel.getByLabel("Verification method").selectOption("test");
  await panel
    .getByLabel("Success criterion")
    .fill("Each image reaches the user within 30 minutes of acquisition.");
  await panel
    .getByLabel("Required evidence")
    .fill("Synchronized acquisition and receipt logs");
  await panel
    .getByLabel("Responsible person or role")
    .fill("Ground segment lead");
  await panel.getByLabel("Review milestone").fill("System acceptance");
  await panel
    .getByLabel("Plan rationale")
    .fill("Measure actual delivery time under load.");
  await button("Propose verification plan").click();
  await expect(
    page
      .locator(".proposal")
      .getByText("Synchronized acquisition and receipt logs", { exact: true }),
  ).toBeVisible();
  await expect(panel.getByText("Approved plan", { exact: true })).toHaveCount(
    0,
  );
  await button("Approve verification plan").click();
  await expect(panel.getByText("Approved plan", { exact: true })).toBeVisible();
  await expect(panel.getByText("selective · unverified")).toBeVisible();
  await panel.screenshot({ path: "test-results/verification-planning.png" });
  await button("Revise plan").click();
  await expect(button("Propose verification plan")).toBeDisabled();
  await panel.getByLabel("Review milestone").fill("Operations review");
  await button("Propose verification plan").click();
  await button("Reject").click();
  await expect(button("Reject")).toHaveCount(0);
  await page.reload();
  await button(missionName + " →").click();
  await button("Verification planning").click();
  await panel.getByLabel("Show requirements").selectOption("Planned");
  await expect(
    panel.getByText("System acceptance", { exact: true }),
  ).toBeVisible();
  await expect(
    panel.getByText("Operations review", { exact: true }),
  ).toHaveCount(0);
  await expect(panel.getByText("wide · unverified")).toBeVisible();
});
