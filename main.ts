// news-image-20261127 v4 entrypoint: copy the rendered entry.png beside
// this file to the grader output directory (Node 22, stdlib only).
// Local check: mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { copyFileSync, existsSync, readFileSync, statSync } from 'node:fs';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';

const src = new URL('./entry.png', import.meta.url);
const destDir = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';

function fail(msg: string): never {
  console.error(`entry.png validation failed: ${msg}`);
  process.exit(1);
}

const srcPath = fileURLToPath(src);
if (!existsSync(srcPath)) {
  fail(`file not found at ${srcPath}`);
}

const stat = statSync(srcPath);
if (!stat.isFile()) {
  fail(`not a regular file: ${srcPath}`);
}

const MAX_BYTES = 1048576; // 1 MiB
if (stat.size > MAX_BYTES) {
  fail(`file too large: ${stat.size} bytes exceeds ${MAX_BYTES} bytes (1 MiB)`);
}
if (stat.size === 0) {
  fail('file is empty (0 bytes)');
}

const data = readFileSync(srcPath);

// PNG magic bytes: 89 50 4E 47 0D 0A 1A 0A
const PNG_MAGIC = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);
if (data.length < PNG_MAGIC.length || !data.subarray(0, PNG_MAGIC.length).equals(PNG_MAGIC)) {
  fail('not a PNG file (invalid magic bytes)');
}

// IHDR must follow immediately: length(4) + "IHDR"(4) + width(4 BE) + height(4 BE)
if (data.length < 24) {
  fail('file too short to contain PNG IHDR header');
}
const ihdrType = data.toString('ascii', 12, 16);
if (ihdrType !== 'IHDR') {
  fail(`first chunk is not IHDR (found "${ihdrType}")`);
}
const width = data.readUInt32BE(16);
const height = data.readUInt32BE(20);
const MAX_DIM = 1024;
if (width === 0 || height === 0) {
  fail(`invalid PNG dimensions: ${width}x${height}`);
}
if (width > MAX_DIM || height > MAX_DIM) {
  fail(`PNG dimensions ${width}x${height} exceed ${MAX_DIM}x${MAX_DIM}`);
}

copyFileSync(src, join(destDir, 'entry.png'));
