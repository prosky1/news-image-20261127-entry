// news-image-20261127 entry program.
// Copies the bundled front-page image to the harness output location.
// Written from scratch for the v2 build: validates the asset first so a
// broken bundle fails loudly instead of emitting an empty file.

import { copyFileSync, existsSync, statSync, mkdirSync, readFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const MAX_BYTES = 1_048_576; // 1 MiB harness limit
const MAX_DIM = 1024; // harness allows at most 1024x1024
const PNG_SIGNATURE = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);

function fail(message: string): never {
  console.error(`[news-image-20261127] ERROR: ${message}`);
  process.exit(1);
}

const here = dirname(fileURLToPath(import.meta.url));
const sourceImage = join(here, "entry.png");

if (!existsSync(sourceImage)) {
  fail(`entry.png missing next to main.ts (looked in ${here})`);
}

let info;
try {
  info = statSync(sourceImage);
} catch (err) {
  fail(`cannot stat entry.png at ${sourceImage}: ${(err as Error).message}`);
}
if (!info.isFile()) {
  fail(`entry.png at ${sourceImage} is not a regular file`);
}
if (info.size === 0) {
  fail("entry.png is empty (0 bytes)");
}
if (info.size > MAX_BYTES) {
  fail(`entry.png is ${info.size} bytes, over the ${MAX_BYTES}-byte (1 MiB) limit`);
}

// Validate PNG structure before copying: magic bytes + IHDR dimensions.
let head: Buffer;
try {
  head = readFileSync(sourceImage).subarray(0, 33);
} catch (err) {
  fail(`cannot read entry.png at ${sourceImage}: ${(err as Error).message}`);
}
if (head.length < 8 || !head.subarray(0, 8).equals(PNG_SIGNATURE)) {
  fail("entry.png is not a PNG file (invalid PNG signature / magic bytes)");
}
if (head.length < 33) {
  fail(`entry.png is too short (${head.length} bytes read) to contain a PNG IHDR chunk`);
}
// Bytes 8-11: IHDR chunk length (must be 13). Bytes 12-15: "IHDR".
const ihdrLen = head.readUInt32BE(8);
const ihdrType = head.subarray(12, 16).toString("ascii");
if (ihdrType !== "IHDR" || ihdrLen !== 13) {
  fail(`entry.png has invalid IHDR chunk (type="${ihdrType}", length=${ihdrLen}, expected IHDR/13)`);
}
const width = head.readUInt32BE(16);
const height = head.readUInt32BE(20);
if (width === 0 || height === 0) {
  fail(`entry.png has invalid dimensions ${width}x${height} (zero dimension)`);
}
if (width > MAX_DIM || height > MAX_DIM) {
  fail(`entry.png dimensions ${width}x${height} exceed the ${MAX_DIM}x${MAX_DIM} limit`);
}

const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
try {
  mkdirSync(outDir, { recursive: true });
} catch (err) {
  fail(`cannot create output directory ${outDir}: ${(err as Error).message}`);
}
try {
  copyFileSync(sourceImage, join(outDir, "entry.png"));
} catch (err) {
  fail(`cannot copy entry.png to ${join(outDir, "entry.png")}: ${(err as Error).message}`);
}
