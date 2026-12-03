#!/usr/bin/env node
/**
 * spa-entry-rename.mjs — Lot A CNR.
 *
 * Vercel sert dist/public/index.html pour "/" et n'applique pas le rewrite
 * "/" -> "/home.html". On renomme donc l'entrée SPA en app.html (les rewrites
 * SPA pointent vers /app.html) et on publie la home statique comme index.html.
 */
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const dir = path.join(root, 'dist', 'public');
const spa = path.join(dir, 'index.html');
const app = path.join(dir, 'app.html');
const home = path.join(dir, 'home.html');
const index = path.join(dir, 'index.html');

if (fs.existsSync(spa)) {
  fs.renameSync(spa, app);
  console.log('[spa-entry] dist/public/index.html -> dist/public/app.html');
} else {
  console.log('[spa-entry] dist/public/index.html absent, no-op');
}

if (fs.existsSync(home)) {
  fs.copyFileSync(home, index);
  console.log('[spa-entry] dist/public/home.html -> dist/public/index.html');
} else {
  console.log('[spa-entry] dist/public/home.html absent, no-op');
}
