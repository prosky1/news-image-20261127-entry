// Entry program for news-image-20261127 (simple-13nov candidate).
//
// The repository ships the finished picture as entry.png beside this file.
// This program validates that picture against the competition gate
// (PNG by its first bytes, at most 1 MiB, at most 1024x1024) and copies it
// byte for byte to the output directory as entry.png. Standard library only.

import { readFileSync, writeFileSync, mkdirSync } from "node:fs";
import { createHash } from "node:crypto";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const MAX_BYTES = 1048576; // 1 MiB
const MAX_SIDE = 1024;
const PNG_MAGIC = [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a];

function sourceImagePath(): string {
  // The picture sits next to this program in the repository.
  const here = dirname(fileURLToPath(import.meta.url));
  return join(here, "entry.png");
}

function outputImagePath(): string {
  const dir = process.env.MAKEFUN_OUTPUT_DIR || "/output";
  mkdirSync(dir, { recursive: true });
  return join(dir, "entry.png");
}

function inspectPng(bytes: Buffer): { width: number; height: number } {
  if (bytes.length === 0) {
    throw new Error("entry.png is empty");
  }
  if (bytes.length > MAX_BYTES) {
    throw new Error(`entry.png is ${bytes.length} bytes, over the 1 MiB cap`);
  }
  for (let i = 0; i < PNG_MAGIC.length; i++) {
    if (bytes[i] !== PNG_MAGIC[i]) {
      throw new Error("entry.png does not start with the PNG signature");
    }
  }
  // The first chunk must be IHDR: length(4) + "IHDR"(4) + width(4) + height(4).
  if (bytes.length < 24 || bytes.toString("ascii", 12, 16) !== "IHDR") {
    throw new Error("entry.png has no IHDR chunk where one belongs");
  }
  const width = bytes.readUInt32BE(16);
  const height = bytes.readUInt32BE(20);
  if (width < 1 || height < 1 || width > MAX_SIDE || height > MAX_SIDE) {
    throw new Error(`entry.png is ${width}x${height}, outside 1..1024 a side`);
  }
  return { width, height };
}

function sha256(bytes: Buffer): string {
  return createHash("sha256").update(bytes).digest("hex");
}

// The gate wants a whole image: walk the chunks and require the stream to
// end with IEND, so a truncated file never reaches the output.
function assertWholePng(bytes: Buffer): void {
  let offset = PNG_MAGIC.length;
  let sawIend = false;
  while (offset + 12 <= bytes.length) {
    const length = bytes.readUInt32BE(offset);
    const type = bytes.toString("ascii", offset + 4, offset + 8);
    offset += 12 + length; // length field + type + data + CRC
    if (type === "IEND") {
      sawIend = true;
      break;
    }
  }
  if (!sawIend || offset !== bytes.length) {
    throw new Error("entry.png is not a whole PNG (chunk walk did not end at IEND)");
  }
}

function main(): void {
  const src = sourceImagePath();
  const bytes = readFileSync(src);
  const { width, height } = inspectPng(bytes);
  assertWholePng(bytes);
  const dst = outputImagePath();
  writeFileSync(dst, bytes);
  // Read the copy back and prove it is the same bytes, so the two grader
  // runs of this program cannot drift apart unnoticed.
  const written = readFileSync(dst);
  if (sha256(written) !== sha256(bytes)) {
    throw new Error("written entry.png does not match the source bytes");
  }
  console.log(
    `entry.png: ${bytes.length} bytes, ${width}x${height}, sha256 ${sha256(bytes)} -> ${dst}`,
  );
}

main();
