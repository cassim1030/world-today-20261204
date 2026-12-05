// news-image-20261204 entry (Node 22, standard library only).
//
// One image summing up the world's news of Friday 4 December 2026.
//
// The image is drawn in code by draw_image.py (Pillow, system fonts,
// no photographs, no network) and shipped beside this file as entry.png.
// This program only copies that file to the grader's output directory,
// then checks the gate's picture limits locally and reports them on
// stderr, so a bad picture is visible before submission instead of
// failing silently in the gate.
//
// Local run:
//
//   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts
//
// The grader runs it with /output as the output directory. It runs
// twice and both runs must write identical bytes; copying one fixed
// file guarantees that.

import { createHash } from "node:crypto";

import { copyFileSync, existsSync, mkdirSync, readFileSync, statSync } from "node:fs";

import { join } from "node:path";

const OUT_DIR = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";

const SRC = new URL("./entry.png", import.meta.url);

const DEST = join(OUT_DIR, "entry.png");

// The grader hands us a writable /output, but a local run with a fresh
// MAKEFUN_OUTPUT_DIR would fail the copy if the folder did not exist yet.
mkdirSync(OUT_DIR, { recursive: true });

if (!existsSync(SRC)) {
  console.error(`main.ts: entry.png is missing next to main.ts, nothing to copy`);
  process.exit(1);
}

copyFileSync(SRC, DEST);

// Read-back check: the copy must be byte-for-byte identical to the source.
// A silent short write would otherwise ship a corrupt picture.
const srcBytes = readFileSync(SRC);
const dstBytes = readFileSync(DEST);

if (!srcBytes.equals(dstBytes)) {
  console.error(`main.ts: copy mismatch: ${DEST} differs from ${SRC}`);
  process.exit(1);
}

// Gate limits for this competition: at most 1 MiB, at most 1024x1024 px.
const MAX_BYTES = 1_048_576;
const MAX_SIDE = 1024;

const bytes = statSync(DEST).size;
const dims = readDimensions(readFileSync(DEST));

const problems: string[] = [];

if (bytes > MAX_BYTES) {
  problems.push(`entry.png is ${bytes.toLocaleString("en-US")} bytes (max ${MAX_BYTES.toLocaleString("en-US")})`);
}

if (dims === null) {
  problems.push(`entry.png is neither a PNG nor a JPEG whose size can be read`);
} else if (dims.width > MAX_SIDE || dims.height > MAX_SIDE) {
  problems.push(`entry.png is ${dims.width}x${dims.height} px (max ${MAX_SIDE}x${MAX_SIDE})`);
}

if (problems.length > 0) {
  for (const p of problems) console.error(`main.ts: gate would refuse it: ${p}`);
  process.exit(1);
}

const sha256 = createHash("sha256").update(dstBytes).digest("hex");

console.error(
  `main.ts: copied entry.png (${bytes.toLocaleString("en-US")} bytes, ` +
  `${dims!.width}x${dims!.height} px, sha256 ${sha256}) to ${DEST}`,
);

// --- picture dimensions, read from the file header -------------------------
//
// PNG: 8-byte signature, then IHDR holds width/height as big-endian u32.
// JPEG: walk the segments to the first frame header (SOF), which holds
// height then width as big-endian u16. Anything else returns null.

function readDimensions(head: Buffer): { width: number; height: number } | null {
  const pngSig = [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a];

  if (head.length >= 24 && pngSig.every((v, i) => head[i] === v)) {
    const be32 = (at: number): number =>
      ((head[at]! << 24) | (head[at + 1]! << 16) | (head[at + 2]! << 8) | head[at + 3]!) >>> 0;

    return { width: be32(16), height: be32(20) };
  }

  if (head.length < 3 || head[0] !== 0xff || head[1] !== 0xd8 || head[2] !== 0xff) return null;

  const be16 = (at: number): number => (head[at]! << 8) | head[at + 1]!;

  let at = 2;

  while (at + 9 <= head.length && head[at] === 0xff) {
    const marker = head[at + 1]!;

    if (marker === 0xff) at += 1;

    else if (marker === 0x01 || (marker >= 0xd0 && marker <= 0xd8)) at += 2;

    else if (marker >= 0xc0 && marker <= 0xcf && marker !== 0xc4 && marker !== 0xc8 && marker !== 0xcc) {
      return { width: be16(at + 7), height: be16(at + 5) };
    } else if (marker === 0xd9 || marker === 0xda) return null;

    else at += 2 + be16(at + 2);
  }

  return null;
}
