// Entry program for news-image-20261204 (Node 22, standard library only).
// The front page is drawn by draw.py into entry.png; this program just places
// that file at the path the grader reads.
//
// Run locally with:
//   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { existsSync, mkdirSync, readFileSync, statSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));

// An empty MAKEFUN_OUTPUT_DIR means "no directory given": fall back to the
// grader default instead of writing into the current directory.
const outDir = process.env.MAKEFUN_OUTPUT_DIR?.trim()
  ? process.env.MAKEFUN_OUTPUT_DIR.trim()
  : "/output";
const target = join(outDir, "entry.png");

const source = join(here, "entry.png");
if (!existsSync(source)) {
  throw new Error(`source image not found: ${source}`);
}
const bytes = readFileSync(source);
const pngSignature = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);
if (bytes.length < 8 || !bytes.subarray(0, 8).equals(pngSignature)) {
  throw new Error("entry.png is not a valid PNG file (bad PNG signature)");
}
if (bytes.length > 1048576) {
  throw new Error(`entry.png is ${bytes.length} bytes, over the 1 MiB cap`);
}
// Refuse to write over a file that sits where the output directory should be.
if (existsSync(outDir) && !statSync(outDir).isDirectory()) {
  throw new Error(`output path is a file, not a directory: ${outDir}`);
}
mkdirSync(outDir, { recursive: true });
writeFileSync(target, bytes);
// Read the copy back: the grader runs this program twice and compares the
// two outputs byte for byte, so a short write must fail loudly here.
if (statSync(target).size !== bytes.length) {
  throw new Error(`short write: ${target} is ${statSync(target).size} bytes, expected ${bytes.length}`);
}
console.log(`wrote ${target} (${bytes.length} bytes)`);
