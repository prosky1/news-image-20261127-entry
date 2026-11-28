// news-image-20261127 entrypoint (reviser rewrite, from RULES.txt only)
// Contract (RULES.txt): write one image to /output/entry.png (or
// $MAKEFUN_OUTPUT_DIR/entry.png when set); PNG or JPEG told apart by
// first bytes; at most 1 MiB and at most 1024x1024; a whole image;
// both runs must write the same bytes. Standard library only.
// Strategy: ship the finished picture beside this file as entry.png
// and relay its bytes verbatim to the output directory.

import { readFileSync, writeFileSync, mkdirSync } from "node:fs";
import { createHash } from "node:crypto";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const MAX_BYTES = 1048576; // 1 MiB, per RULES.txt
const MAX_DIMENSION = 1024;
const PNG_SIGNATURE = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);

interface EntryPaths {
  sourceFile: string;
  outputFile: string;
  outputDir: string;
}

interface LoadedImage {
  bytes: Buffer;
  byteLength: number;
}

function resolvePaths(): EntryPaths {
  const here = dirname(fileURLToPath(import.meta.url));
  const outputDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
  return {
    sourceFile: join(here, "entry.png"),
    outputDir,
    outputFile: join(outputDir, "entry.png"),
  };
}

function loadSourceImage(sourceFile: string): LoadedImage {
  const bytes = readFileSync(sourceFile);
  if (bytes.byteLength === 0) {
    throw new Error(`source image is empty: ${sourceFile}`);
  }
  return { bytes, byteLength: bytes.byteLength };
}

function sha256Hex(bytes: Buffer): string {
  return createHash("sha256").update(bytes).digest("hex");
}

function readPngDimensions(bytes: Buffer): { width: number; height: number } {
  // PNG layout: 8-byte signature, then IHDR chunk:
  // length(4) "IHDR"(4) width(4 BE) height(4 BE) ...
  if (bytes.byteLength < 24) {
    throw new Error("PNG too short to hold an IHDR chunk");
  }
  const chunkType = bytes.toString("ascii", 12, 16);
  if (chunkType !== "IHDR") {
    throw new Error(`first PNG chunk is ${chunkType}, expected IHDR`);
  }
  return { width: bytes.readUInt32BE(16), height: bytes.readUInt32BE(20) };
}

function inspectImage(image: LoadedImage): void {
  if (image.byteLength === 0) {
    throw new Error("image has no bytes");
  }
  if (image.byteLength > MAX_BYTES) {
    throw new Error(`image is ${image.byteLength} bytes, over the 1 MiB limit`);
  }
  if (!image.bytes.subarray(0, PNG_SIGNATURE.byteLength).equals(PNG_SIGNATURE)) {
    throw new Error("image does not start with the PNG signature");
  }
  const { width, height } = readPngDimensions(image.bytes);
  if (width === 0 || height === 0 || width > MAX_DIMENSION || height > MAX_DIMENSION) {
    throw new Error(`PNG dimensions ${width}x${height} outside 1..${MAX_DIMENSION}`);
  }
}

function verifyWrittenCopy(paths: EntryPaths, image: LoadedImage): void {
  const written = readFileSync(paths.outputFile);
  const expected = sha256Hex(image.bytes);
  const actual = sha256Hex(written);
  if (actual !== expected) {
    throw new Error(`output sha256 ${actual} does not match input ${expected}`);
  }
}

function persistImage(paths: EntryPaths, image: LoadedImage): void {
  mkdirSync(paths.outputDir, { recursive: true });
  writeFileSync(paths.outputFile, image.bytes);
}

function run(): void {
  const paths = resolvePaths();
  const image = loadSourceImage(paths.sourceFile);
  inspectImage(image);
  persistImage(paths, image);
  verifyWrittenCopy(paths, image);
}

run();
