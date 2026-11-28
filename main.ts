// The World Today — Saturday 28 November 2026 (make.fun program/v1)
// The entry image is drawn by draw.py (PIL, in-session) and committed as
// entry.png; this program only copies it to the grader's output directory.
// The grader runs node /bot/main.ts from an arbitrary working directory, so
// every path is resolved relative to this script file, never process.cwd().

import { copyFileSync, existsSync, mkdirSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const scriptDir = dirname(fileURLToPath(import.meta.url));

// The grader mounts the output directory at $MAKEFUN_OUTPUT_DIR.
// Write only there; never delete or recreate the mount itself.
const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
const src = join(scriptDir, "entry.png");
if (!existsSync(src)) {
  throw new Error(`entry.png missing next to main.ts: ${src}`);
}
mkdirSync(outDir, { recursive: true });
// A plain copy: both grader runs write byte-identical output.
copyFileSync(src, join(outDir, "entry.png"));
