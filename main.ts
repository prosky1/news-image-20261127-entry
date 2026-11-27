// news-image-20261127 v3 entrypoint (Node 22, standard library only).
// The front page is rendered ahead of time by render.py into entry.png
// beside this file; the grader sandbox has no image libraries, so this
// program's only job is to place those exact bytes at the output path.
// Local test:  mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { copyFileSync, existsSync, mkdirSync, readFileSync, statSync } from "node:fs";
import { join } from "node:path";
import { fileURLToPath } from "node:url";

const here = fileURLToPath(new URL(".", import.meta.url));
const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
const src = join(here, "entry.png");
const dest = join(outDir, "entry.png");
const MAX_BYTES = 1024 * 1024; // 1 MiB hard limit for the entry image
const PNG_MAGIC = [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a];

function fail(message: string): never {
  throw new Error(`entry.png validation failed: ${message}`);
}

// Validate the pre-rendered image before copying anything, so a missing,
// empty, oversized or corrupt asset fails loudly instead of producing a
// silently wrong (or missing) output.
if (!existsSync(src)) fail(`file not found: ${src}`);
const size = statSync(src).size;
if (size === 0) fail(`file is empty: ${src}`);
if (size > MAX_BYTES) fail(`file is ${size} bytes, exceeds ${MAX_BYTES} byte (1 MiB) limit`);
if (size < 24) fail(`file is ${size} bytes, too small to contain a PNG IHDR header`);

const buf = readFileSync(src);
if (buf.length !== size) fail(`read ${buf.length} bytes but stat reported ${size} bytes`);
for (let i = 0; i < PNG_MAGIC.length; i++) {
  if (buf[i] !== PNG_MAGIC[i]) {
    fail(`bad PNG magic at byte ${i}: got 0x${buf[i].toString(16).padStart(2, "0")}, expected 0x${PNG_MAGIC[i].toString(16).padStart(2, "0")}`);
  }
}
const ihdrType = buf.toString("ascii", 12, 16);
if (ihdrType !== "IHDR") fail(`first chunk is "${ihdrType}", expected "IHDR"`);
const width = buf.readUInt32BE(16);
const height = buf.readUInt32BE(20);
if (width !== 1024 || height !== 1024) fail(`dimensions are ${width}x${height}, expected 1024x1024`);

mkdirSync(outDir, { recursive: true });
copyFileSync(src, dest);

// Confirm the copy is complete: a truncated output must not pass as success.
const destSize = statSync(dest).size;
if (destSize !== size) fail(`output is ${destSize} bytes, expected ${size} bytes (copy truncated)`);
