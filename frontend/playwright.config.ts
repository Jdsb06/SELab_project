import { defineConfig, devices } from "@playwright/test";

const externalBase = process.env.LEDGER_E2E_BASE_URL;
const baseURL = externalBase ?? "http://127.0.0.1:8011";

export default defineConfig({
    ...(externalBase
        ? {}
        : {
              webServer: {
                  command:
                      "cd .. && PYTHONPATH=. .venv/bin/python tests/e2e/dashboard_server.py",
                  url: baseURL + "/health",
                  reuseExistingServer: false,
                  timeout: 30000,
              },
          }),
    testDir: "e2e",
    use: {
        baseURL,
        screenshot: "only-on-failure",
        trace: "retain-on-failure",
        video: "retain-on-failure",
    },
    projects: [
        { name: "chromium", use: { ...devices["Desktop Chrome"] } },
        { name: "firefox", use: { ...devices["Desktop Firefox"] } },
        { name: "webkit", use: { ...devices["Desktop Safari"] } },
    ],
});
