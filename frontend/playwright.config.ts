import { defineConfig, devices } from "@playwright/test";
export default defineConfig({
    webServer: {
        command:
            "cd .. && PYTHONPATH=. .venv/bin/python tests/e2e/dashboard_server.py",
        url: "http://127.0.0.1:8011/health",
        reuseExistingServer: false,
        timeout: 30000,
    },
    testDir: "e2e",
    use: {
        baseURL: "http://127.0.0.1:8011",
        screenshot: "on",
        trace: "retain-on-failure",
    },
    projects: [
        { name: "chromium", use: { ...devices["Desktop Chrome"] } },
        { name: "firefox", use: { ...devices["Desktop Firefox"] } },
    ],
});
