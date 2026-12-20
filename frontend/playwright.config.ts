import { existsSync, mkdtempSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { defineConfig } from "@playwright/test";

// Workers reload this config and inherit the runner's private database path.
if (process.env.TEST_WORKER_INDEX === undefined) {
  const dir = mkdtempSync(join(tmpdir(), "mission-foundry-e2e-"));
  process.env.MF_PLAYWRIGHT_DB = `sqlite:///${join(dir, "test.db")}`;
  process.once("exit", () => rmSync(dir, { recursive: true, force: true }));
}

export default defineConfig({
  testDir: "./tests",
  timeout: 90000,
  use: {
    baseURL: "http://127.0.0.1:5174",
    headless: true,
    launchOptions: {
      executablePath:
        process.env.CHROME_PATH ||
        (existsSync("/usr/bin/google-chrome")
          ? "/usr/bin/google-chrome"
          : undefined),
      args: ["--no-sandbox"],
    },
    screenshot: "only-on-failure",
  },
  webServer: [
    {
      command:
        "cd ../backend && ../.venv/bin/alembic upgrade head && ../.venv/bin/uvicorn app.api.main:app --port 8011",
      env: { DATABASE_URL: process.env.MF_PLAYWRIGHT_DB! },
      url: "http://127.0.0.1:8011/api/scenario",
      reuseExistingServer: false,
    },
    {
      command: "npm run dev -- --port 5174 --strictPort",
      env: { API_TARGET: "http://127.0.0.1:8011" },
      url: "http://127.0.0.1:5174",
      reuseExistingServer: false,
    },
  ],
});
