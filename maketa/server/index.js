import http from 'node:http';
import fs from 'node:fs/promises';
import path from 'node:path';
import { spawn } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import * as esbuild from 'esbuild';
import { Store } from './store.js';
import { createApp } from './app.js';
import { previewHandler } from './preview.js';

const HOME = fileURLToPath(new URL('../', import.meta.url));

async function buildUi(out) {
  await fs.rm(out, { recursive: true, force: true });
  await esbuild.build({
    absWorkingDir: HOME, entryPoints: { app: 'ui/main.tsx' }, outdir: out, bundle: true, minify: true, format: 'esm',
    target: 'es2022', jsx: 'automatic', define: { 'process.env.NODE_ENV': '"production"' },
    loader: { '.woff2': 'file' }, assetNames: '[name]-[hash]', publicPath: '/assets/', logLevel: 'error',
  });
  await fs.copyFile(path.join(HOME, 'ui/index.html'), path.join(out, 'index.html'));
  await fs.copyFile(path.join(HOME, 'ui/icon.svg'), path.join(out, 'icon.svg'));
}

const listen = (handler, port) => new Promise((resolve, reject) => {
  const server = http.createServer(handler);
  server.once('error', reject);
  // This computer only: nothing on the network can reach it.
  server.listen(port, '127.0.0.1', () => resolve(server));
});

async function openPair(store, ui) {
  const first = Number(process.env.PORT) || 5180;
  for (let port = first; port < first + 20; port += 2) {
    let preview;
    try {
      preview = await listen(previewHandler(store), port + 1);
      await listen(createApp({ store, ui, previewPort: port + 1 }), port);
      return port;
    } catch (e) {
      preview?.close();
      if (e.code !== 'EADDRINUSE') throw e;
    }
  }
  throw new Error('No free port found. Close other copies of Maketa and try again.');
}

function openBrowser(url) {
  if (process.env.MAKETA_NO_OPEN) return;
  const [cmd, args] = process.platform === 'darwin' ? ['open', [url]] : process.platform === 'win32' ? ['cmd', ['/c', 'start', '', url]] : ['xdg-open', [url]];
  spawn(cmd, args, { stdio: 'ignore', detached: true }).on('error', () => {}).unref();
}

/** The address of a Maketa already using these projects. Two at once could overwrite each other's work. */
async function alreadyRunning(root) {
  const url = `http://localhost:${Number(process.env.PORT) || 5180}`;
  const running = await fetch(`${url}/api/ping`, { signal: AbortSignal.timeout(1500) }).then((r) => r.json(), () => null);
  return running?.maketa === root ? url : null;
}

const store = new Store();
const other = await alreadyRunning(store.root);
if (other) {
  console.log(`\n  Maketa is already running. Opening ${other}\n`);
  openBrowser(other);
  process.exit(0);
}
const ui = path.join(HOME, '.ui-build');
await fs.mkdir(store.root, { recursive: true });
await buildUi(ui);
const url = `http://localhost:${await openPair(store, ui)}`;
console.log(`\n  Maketa is running at ${url}\n  Projects are saved in ${store.root}\n  Keep this window open while you use Maketa. Close it to stop.\n`);

openBrowser(url);
