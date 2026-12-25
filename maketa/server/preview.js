import fs from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { pageHtml } from './builder.js';

const RUNTIME = fileURLToPath(new URL('../runtime/preview.js', import.meta.url));
const TYPES = {
  html: 'text/html; charset=utf-8', js: 'text/javascript; charset=utf-8', css: 'text/css; charset=utf-8', svg: 'image/svg+xml',
  png: 'image/png', jpg: 'image/jpeg', jpeg: 'image/jpeg', webp: 'image/webp', gif: 'image/gif', ico: 'image/x-icon',
  json: 'application/json', webmanifest: 'application/manifest+json', txt: 'text/plain; charset=utf-8', xml: 'application/xml', woff2: 'font/woff2',
};
export const typeOf = (file) => TYPES[path.extname(file).slice(1).toLowerCase()] ?? 'application/octet-stream';

/**
 * Serves generated apps from their own origin, so they can't reach the Maketa API or each other's storage.
 * http://<id>.localhost:PORT/ normally; http://localhost:PORT/p/<id>/ for browsers without *.localhost.
 */
export function previewHandler(store) {
  return async (req, res) => {
    const send = (status, body, type = 'text/plain; charset=utf-8') => {
      res.writeHead(status, { 'content-type': type, 'cache-control': 'no-store', 'x-content-type-options': 'nosniff', 'referrer-policy': 'no-referrer' });
      res.end(body);
    };
    try {
      const host = (req.headers.host ?? '').split(':')[0];
      let pathname = decodeURIComponent(new URL(req.url, 'http://x').pathname);
      let id = /^(p[a-z0-9]{9})\.localhost$/.exec(host)?.[1];
      if (!id) {
        const m = /^\/p\/(p[a-z0-9]{9})(\/.*)?$/.exec(pathname);
        if (!m || !['localhost', '127.0.0.1'].includes(host)) return send(404, 'Not found');
        if (!m[2]) { res.writeHead(302, { location: `/p/${m[1]}/` }); return res.end(); }
        id = m[1]; pathname = m[2];
      }
      const dir = store.previewDir(id);
      if (pathname === '/' || pathname === '/index.html') {
        const html = await fs.readFile(path.join(dir, 'index.html'), 'utf8').catch(() => null);
        if (html === null) return send(404, 'Nothing built yet');
        return send(200, pageHtml(html, {
          head: '    <script src="./__maketa/runtime.js"></script>\n    <link rel="stylesheet" href="./__maketa/app.css" />',
          script: '<script defer src="./__maketa/app.js"></script>',
        }), TYPES.html);
      }
      if (pathname === '/__maketa/runtime.js') return send(200, await fs.readFile(RUNTIME), TYPES.js);
      const base = pathname.startsWith('/__maketa/') ? dir : path.join(store.filesDir(id), 'public');
      const file = path.resolve(base, '.' + pathname.replace('/__maketa', ''));
      if (!file.startsWith(base + path.sep)) return send(404, 'Not found');
      const data = await fs.readFile(file).catch(() => null);
      return data ? send(200, data, typeOf(file)) : send(404, 'Not found');
    } catch { send(404, 'Not found'); }
  };
}
