#!/usr/bin/env node
/**
 * spa-entry-rename.mjs — Lot A CNR.
 *
 * Vercel sert dist/public/index.html pour "/" avant d'appliquer les rewrites,
 * donc la home statique (home.html) n'était jamais servie. On renomme l'entrée
 * SPA en app.html après le build ; les rewrites SPA pointent vers /app.html.
 */
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const dir = path.join(root, 'dist', 'public');
const src = path.join(dir, 'index.html');
const dst = path.join(dir, 'app.html');

if (fs.existsSync(src)) {
  fs.renameSync(src, dst);
  console.log('[spa-entry] dist/public/index.html -> dist/public/app.html');
} else {
  console.log('[spa-entry] dist/public/index.html absent, no-op');
}
