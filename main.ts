// news-image-20261127 entrypoint (Node 22, standard library only).
// The submitted image ships next to this script as entry.png; the program
// validates it and copies it byte-for-byte to the output directory so that
// repeated runs are deterministic. Outside the grader container, set
// MAKEFUN_OUTPUT_DIR to stand in for /output.

import { copyFileSync, existsSync, mkdirSync, readFileSync, statSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const ONE_MIB = 1_048_576;
const MAX_DIMENSION = 1024;
const PNG_SIGNATURE = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);

function fail(message: string): never {
  console.error(`error: ${message}`);
  process.exit(1);
}

function validatePng(buf: Buffer): { width: number; height: number } {
  if (buf.length < 8) {
    fail('entry.png is not a valid PNG (file too short for PNG signature)');
  }
  if (!buf.subarray(0, 8).equals(PNG_SIGNATURE)) {
    fail('entry.png is not a valid PNG (magic bytes mismatch)');
  }
  // IHDR chunk must immediately follow signature: 4-byte length, 4-byte type, then 13 bytes of data
  if (buf.length < 33) {
    fail('entry.png is not a valid PNG (truncated IHDR chunk)');
  }
  const ihdrType = buf.subarray(12, 16).toString('ascii');
  if (ihdrType !== 'IHDR') {
    fail(`entry.png is not a valid PNG (first chunk is "${ihdrType}", expected "IHDR")`);
  }
  const width = buf.readUInt32BE(16);
  const height = buf.readUInt32BE(20);
  if (width === 0 || height === 0) {
    fail(`entry.png has invalid dimensions ${width}x${height} (zero dimension)`);
  }
  if (width > MAX_DIMENSION || height > MAX_DIMENSION) {
    fail(`entry.png dimensions ${width}x${height} exceed the ${MAX_DIMENSION}x${MAX_DIMENSION} limit`);
  }
  return { width, height };
}

const here = dirname(fileURLToPath(import.meta.url));
const source = join(here, 'entry.png');
const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';
const target = join(outDir, 'entry.png');

if (!existsSync(source)) {
  fail(`entry.png not found next to main.ts (looked in ${here})`);
}

const info = statSync(source);
if (!info.isFile()) {
  fail('entry.png is not a regular file');
}
if (info.size === 0) {
  fail('entry.png is empty (0 bytes)');
}
if (info.size > ONE_MIB) {
  fail(`entry.png is ${info.size} bytes, over the 1 MiB limit`);
}

// Read bytes for format validation. Output is still written with copyFileSync
// so the copied file stays byte-identical to the source.
let header: Buffer;
try {
  header = readFileSync(source);
} catch (err) {
  const msg = err instanceof Error ? err.message : String(err);
  fail(`failed to read entry.png: ${msg}`);
}
validatePng(header);

try {
  mkdirSync(outDir, { recursive: true });
} catch (err) {
  const msg = err instanceof Error ? err.message : String(err);
  fail(`failed to create output directory ${outDir}: ${msg}`);
}
try {
  copyFileSync(source, target);
} catch (err) {
  const msg = err instanceof Error ? err.message : String(err);
  fail(`failed to copy entry.png to ${target}: ${msg}`);
}
