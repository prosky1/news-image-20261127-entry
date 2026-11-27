// news-image-20261127 entrypoint (Node 22, standard library only).
// Copies the front-page image shipped in this repository to the output
// directory, after validating that it is a whole PNG within the size caps
// stated in RULES.txt: at most 1 MiB and at most 1024 by 1024 pixels.

import { readFileSync, writeFileSync, mkdirSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const MAX_BYTES = 1048576;
const MAX_DIMENSION = 1024;
const PNG_SIGNATURE = Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]);

function fail(message: string): never {
  console.error(`entry check failed: ${message}`);
  process.exit(1);
}

function readSourceImage(): Buffer {
  const here = dirname(fileURLToPath(import.meta.url));
  const sourcePath = join(here, "entry.png");
  let bytes: Buffer;
  try {
    bytes = readFileSync(sourcePath);
  } catch {
    fail(`cannot read ${sourcePath}`);
  }
  return bytes;
}

function checkSignature(bytes: Buffer): void {
  if (bytes.length < PNG_SIGNATURE.length) {
    fail("file is shorter than a PNG signature");
  }
  if (!bytes.subarray(0, PNG_SIGNATURE.length).equals(PNG_SIGNATURE)) {
    fail("first bytes are not the PNG signature");
  }
}

function readHeaderDimensions(bytes: Buffer): { width: number; height: number } {
  // The IHDR chunk follows the signature: length (4), type "IHDR" (4),
  // then width and height as big-endian uint32.
  if (bytes.length < 24) {
    fail("file ends before the IHDR chunk is complete");
  }
  const chunkType = bytes.toString("ascii", 12, 16);
  if (chunkType !== "IHDR") {
    fail(`first chunk is ${chunkType}, expected IHDR`);
  }
  const width = bytes.readUInt32BE(16);
  const height = bytes.readUInt32BE(20);
  return { width, height };
}

function checkCaps(bytes: Buffer, width: number, height: number): void {
  if (bytes.length > MAX_BYTES) {
    fail(`image is ${bytes.length} bytes, over the 1 MiB cap`);
  }
  if (width > MAX_DIMENSION || height > MAX_DIMENSION) {
    fail(`image is ${width}x${height}, over the 1024x1024 cap`);
  }
  if (width === 0 || height === 0) {
    fail("image has a zero dimension");
  }
}

function checkWholeImage(bytes: Buffer): void {
  // A whole PNG ends with the IEND chunk: length 0, type "IEND", CRC.
  // The last 12 bytes are that chunk; refuse a truncated file.
  const IEND_TAIL = Buffer.from([0, 0, 0, 0, 73, 69, 78, 68, 174, 66, 96, 130]);
  if (bytes.length < IEND_TAIL.length) {
    fail("file is too short to hold an IEND chunk");
  }
  if (!bytes.subarray(bytes.length - IEND_TAIL.length).equals(IEND_TAIL)) {
    fail("file does not end with the IEND chunk; image may be truncated");
  }
}

function resolveOutputDir(): string {
  const fromEnv = process.env.MAKEFUN_OUTPUT_DIR;
  if (fromEnv && fromEnv.length > 0) {
    return fromEnv;
  }
  return "/output";
}

function main(): void {
  const bytes = readSourceImage();
  checkSignature(bytes);
  const { width, height } = readHeaderDimensions(bytes);
  checkCaps(bytes, width, height);
  checkWholeImage(bytes);

  const outDir = resolveOutputDir();
  mkdirSync(outDir, { recursive: true });
  const outPath = join(outDir, "entry.png");
  writeFileSync(outPath, bytes);
  console.log(`wrote ${outPath} (${bytes.length} bytes, ${width}x${height})`);
}

main();
