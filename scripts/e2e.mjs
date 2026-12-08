// Cross-platform entry for `npm run e2e`: runs scripts/browser_tests.py with the workspace virtualenv's Python
// (.venv/Scripts/python.exe on Windows, .venv/bin/python on macOS and Linux). Arguments are Playwright filters.
// Set MASARA_PYTHON to use another interpreter.
import { spawnSync } from "node:child_process";
import { existsSync } from "node:fs";
import path from "node:path";

const root = path.resolve(import.meta.dirname, "..");
const python =
  process.env.MASARA_PYTHON || path.join(root, ".venv", process.platform === "win32" ? "Scripts/python.exe" : "bin/python");
if (!existsSync(python)) {
  console.error(`Python not found at ${python}. Install the locked dependencies using README.md first.`);
  process.exit(1);
}
const run = spawnSync(python, [path.join(root, "scripts", "browser_tests.py"), ...process.argv.slice(2)], { stdio: "inherit" });
process.exit(run.status ?? 1);
