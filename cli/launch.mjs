// Cross-platform launcher for the studio CLI (Windows shells can't set env vars inline).
// NODE_USE_ENV_PROXY makes Node's fetch honour HTTPS_PROXY where one is set; it is harmless elsewhere.
import { spawn } from "node:child_process";
import { createRequire } from "node:module";
import { fileURLToPath } from "node:url";

const require = createRequire(import.meta.url);
const tsx = require.resolve("tsx/cli");
const studio = fileURLToPath(new URL("./studio.ts", import.meta.url));
const child = spawn(process.execPath, [tsx, studio, ...process.argv.slice(2)], {
  stdio: "inherit",
  env: { ...process.env, NODE_USE_ENV_PROXY: "1", NODE_NO_WARNINGS: "1" },
});
// Ctrl+C reaches the child too; it cancels Blender and saves the project, so wait for it to exit.
for (const sig of ["SIGINT", "SIGTERM"]) process.on(sig, () => {});
child.on("exit", (code, signal) => process.exit(code ?? (signal ? 1 : 0)));
