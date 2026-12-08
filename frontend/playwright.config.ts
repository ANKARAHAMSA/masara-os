import { defineConfig } from "@playwright/test";

// Windows runs the browser specs in the installed Microsoft Edge. macOS and Linux use Playwright's own Chromium
// (`npx playwright install chromium` once). Set MASARA_BROWSER_CHANNEL (for example "chrome") to override.
const channel = process.env.MASARA_BROWSER_CHANNEL || (process.platform === "win32" ? "msedge" : undefined);

export default defineConfig({
  testDir: "e2e",
  workers: 1,
  retries: 0,
  use: {
    baseURL: "https://127.0.0.1:8444",
    ignoreHTTPSErrors: true,
    ...(channel ? { channel } : {}),
    headless: true,
  },
});
