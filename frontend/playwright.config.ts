import { defineConfig, devices } from "@playwright/test";

/**
 * e2e против живых backend и frontend. Часы backend фиксированы (SDACHA_NOW), база — свежая
 * на каждый прогон, демо-данные backend создаёт сам. Порт backend отдельный (8010), чтобы
 * не мешать запущенному вручную серверу.
 */
export const SERVER_NOW = "2026-12-03T10:30:00Z"; // 13:30 МСК
const BACKEND_PORT = 8010;

export default defineConfig({
  testDir: "e2e",
  fullyParallel: false,
  workers: 1,
  retries: 0,
  reporter: [["list"]],
  use: {
    baseURL: "http://127.0.0.1:5173",
    ...devices["Desktop Chrome"],
    viewport: { width: 1280, height: 900 },
    trace: "retain-on-failure",
  },
  webServer: [
    {
      command:
        `rm -f ../frontend/.e2e.db && SDACHA_DB=../frontend/.e2e.db SDACHA_NOW=${SERVER_NOW} ` +
        `uv run uvicorn app.main:app_factory --factory --port ${BACKEND_PORT}`,
      cwd: "../backend",
      url: `http://127.0.0.1:${BACKEND_PORT}/api/users`,
      reuseExistingServer: false,
      timeout: 120_000,
    },
    {
      command: "npx vite --host 127.0.0.1",
      env: { SDACHA_BACKEND: `http://127.0.0.1:${BACKEND_PORT}` },
      url: "http://127.0.0.1:5173",
      reuseExistingServer: false,
      timeout: 60_000,
    },
  ],
});
