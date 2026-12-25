import crypto from 'node:crypto';
import fs from 'node:fs/promises';
import path from 'node:path';
import { NotFound } from './store.js';
import { Runs, Busy } from './runs.js';
import { buildProject, buildSite } from './builder.js';
import { formatErrors } from './ai/prompt.js';
import { checkKey, AIError } from './ai/openrouter.js';
import { sourceZip, siteZip, slug } from './exporter.js';
import { publishToNetlify, PublishError } from './publish.js';
import { checkConnection, clientFile, runSql, DataError } from './supabase.js';
import { typeOf } from './preview.js';

const MAX_BODY = 40 * 1024 * 1024;
const IMAGE = /^data:image\/(png|jpeg|webp|gif);base64,([A-Za-z0-9+/=]+)$/;
const SQL_FILE = /^supabase\/migrations\/[\w.-]+\.sql$/;

export class Bad extends Error { constructor(message, status = 400) { super(message); this.status = status; } }

async function readJson(req) {
  const chunks = [];
  let size = 0;
  for await (const c of req) {
    size += c.length;
    if (size > MAX_BODY) throw new Bad('Those pictures are too large.', 413);
    chunks.push(c);
  }
  try { return chunks.length ? JSON.parse(Buffer.concat(chunks).toString('utf8')) : {}; }
  catch { throw new Bad('That request could not be read.'); }
}

const summary = (p) => ({ id: p.id, name: p.name, updatedAt: p.updatedAt, current: p.current, cost: p.cost, published: p.published });

function requestText(text, pick, imagePaths) {
  const notes = [];
  if (pick) notes.push(`The person clicked this element in the preview, and the request is about it: <${pick.tag}> at ${pick.loc}${pick.text ? `, showing "${pick.text}"` : ''}. If that component is repeated or shared, change only what they mean.`);
  if (imagePaths.length) notes.push(`They attached ${imagePaths.length === 1 ? 'this picture' : 'these pictures'}, shown below and saved in the project as ${imagePaths.map((p) => './' + p.slice(7)).join(', ')}. Work out from the request whether to use them in the project or only as a guide.`);
  return [text, ...notes].join('\n\n');
}

export function createApp({ store, ui, previewPort, runs = new Runs(store) }) {
  const routes = [];
  const on = (method, pattern, handler) => routes.push({ method, re: new RegExp(`^${pattern.replace(/:id/g, '(p[a-z0-9]{9})')}$`), handler });

  const publicSettings = async () => {
    const s = await store.settings();
    return {
      hasKey: Boolean(s.apiKey), keyEnd: s.apiKey.length > 12 ? s.apiKey.slice(-4) : '', model: s.model, effort: s.effort,
      hasNetlify: Boolean(s.netlifyToken), hasSupabaseToken: Boolean(s.supabaseToken),
    };
  };
  const full = async (id) => {
    const p = await store.get(id);
    const files = await store.listFiles(id);
    return {
      ...p, running: Boolean(runs.state(id)), supabase: p.supabase && { url: p.supabase.url, ref: p.supabase.ref },
      migrations: files.filter((f) => SQL_FILE.test(f)).map((f) => ({ path: f, applied: p.appliedSql.includes(f) })),
    };
  };
  const idle = (id) => { if (runs.state(id)) throw new Busy('Wait until Maketa finishes, or press Stop first.'); };

  async function saveImages(id, images = []) {
    if (!Array.isArray(images) || images.length > 4) throw new Bad('Attach up to 4 pictures at a time.');
    return Promise.all(images.map(async (url) => {
      const m = IMAGE.exec(url);
      if (!m) throw new Bad('Pictures must be PNG, JPEG, WebP or GIF.');
      const data = Buffer.from(m[2], 'base64');
      const rel = `public/uploads/${crypto.createHash('sha256').update(data).digest('hex').slice(0, 10)}.${m[1].replace('jpeg', 'jpg')}`;
      await store.writeFile(id, rel, data);
      return rel;
    }));
  }
  async function begin(id, { text, images, pick, kind }) {
    text = String(text ?? '').trim().slice(0, 20_000);
    if (!text) throw new Bad('Write what you would like first.');
    pick = pick && typeof pick.loc === 'string' ? { loc: pick.loc.slice(0, 200), tag: String(pick.tag).slice(0, 20), text: String(pick.text ?? '').slice(0, 80) } : null;
    idle(id);
    const saved = await saveImages(id, images);
    await runs.start(id, { text, request: requestText(text, pick, saved), images: saved, pick, kind: kind === 'fix' ? 'fix' : 'ask' });
  }
  async function site(id) {
    const out = await buildSite(store.filesDir(id), await store.listFiles(id));
    if (!out.ok) throw new Bad('The latest changes do not build yet. Fix them or go back to a working version first.', 409);
    return out.files;
  }

  on('GET', '/api/ping', () => ({ maketa: store.root }));
  on('GET', '/api/state', async () => ({ projects: (await store.list()).map(summary), settings: await publicSettings(), previewPort }));
  on('PUT', '/api/settings', async ({ body }) => {
    const patch = {};
    for (const k of ['apiKey', 'model', 'effort', 'netlifyToken', 'supabaseToken']) {
      if (body[k] === null || typeof body[k] === 'string') patch[k] = body[k]?.trim() ?? null;
    }
    if (patch.effort && !['none', 'low', 'high', 'max'].includes(patch.effort)) throw new Bad('Unknown setting.');
    const key = patch.apiKey ? await checkKey(patch.apiKey) : null;
    await store.saveSettings(patch);
    return { settings: await publicSettings(), key };
  });
  on('GET', '/api/credit', async () => { const s = await store.settings(); return s.apiKey ? checkKey(s.apiKey) : { remaining: null, used: 0 }; });

  on('POST', '/api/projects', async ({ body }) => {
    const text = String(body.text ?? '').trim();
    if (!text) throw new Bad('Describe what you want to make first.');
    const { id } = await store.create(text.split('\n')[0].slice(0, 48));
    try { await begin(id, body); } catch (e) { await store.remove(id); throw e; }
    return { id };
  });
  on('GET', '/api/projects/:id', ({ id }) => full(id));
  on('PATCH', '/api/projects/:id', async ({ id, body }) => {
    const name = String(body.name ?? '').trim().slice(0, 60);
    if (!name) throw new Bad('A project needs a name.');
    await store.update(id, (p) => { p.name = name; p.renamed = true; });
    return full(id);
  });
  on('DELETE', '/api/projects/:id', async ({ id }) => { runs.stop(id); await runs.active.get(id)?.done; await store.remove(id); return {}; });
  on('POST', '/api/projects/:id/messages', async ({ id, body }) => { await store.get(id); await begin(id, body); return {}; });
  on('POST', '/api/projects/:id/stop', async ({ id }) => { runs.stop(id); return {}; });
  on('GET', '/api/projects/:id/files', async ({ id }) => { await store.get(id); return { files: await store.readText(id), all: await store.listFiles(id) }; });
  on('POST', '/api/projects/:id/restore', async ({ id, body }) => {
    idle(id);
    const project = await store.get(id);
    const v = project.versions.find((x) => x.n === Number(body.version));
    if (!v) throw new NotFound('That version is no longer available.');
    await store.restoreFiles(id, v.n);
    // A version saved before data was connected must still find its connection file.
    if (project.supabase) await store.writeFile(id, 'src/lib/supabase.ts', clientFile(project.supabase));
    const build = await buildProject(store.filesDir(id), await store.listFiles(id));
    if (!build.ok) throw new Bad(`That version no longer builds.\n${formatErrors(build.errors)}`, 409);
    await runs.publishPreview(id, build);
    await store.update(id, (p) => { p.current = v.n; p.buildError = null; });
    return full(id);
  });

  on('GET', '/api/projects/:id/source.zip', async ({ id }) => {
    const p = await store.get(id);
    return { download: await sourceZip(store, p), name: `${slug(p.name)}-source.zip` };
  });
  on('GET', '/api/projects/:id/site.zip', async ({ id }) => {
    const p = await store.get(id);
    return { download: siteZip(await site(id)), name: `${slug(p.name)}-site.zip` };
  });
  on('POST', '/api/projects/:id/publish', async ({ id }) => {
    idle(id);
    const p = await store.get(id);
    const { netlifyToken } = await store.settings();
    if (!netlifyToken) throw new Bad('Add your Netlify token first.');
    const done = await publishToNetlify({ token: netlifyToken, zip: siteZip(await site(id)), siteId: p.published?.siteId });
    await store.update(id, (x) => { x.published = { ...done, at: Date.now(), version: x.current }; });
    return full(id);
  });

  on('PUT', '/api/projects/:id/data', async ({ id, body }) => {
    idle(id);
    const connection = checkConnection(body);
    await store.writeFile(id, 'src/lib/supabase.ts', clientFile(connection));
    await store.update(id, (p) => { if (p.supabase?.ref !== connection.ref) p.appliedSql = []; p.supabase = connection; });
    return full(id);
  });
  on('POST', '/api/projects/:id/sql', async ({ id, body }) => {
    idle(id);
    const p = await store.get(id);
    const file = String(body.path ?? '');
    const sql = SQL_FILE.test(file) ? (await store.readText(id))[file] : null;
    if (!sql) throw new NotFound('That database step does not exist.');
    if (!p.supabase) throw new Bad('Connect a Supabase project first.');
    if (!body.markOnly) {
      const { supabaseToken } = await store.settings();
      if (!supabaseToken) throw new Bad('Add your Supabase access token first, or copy the step and run it in Supabase yourself.');
      await runSql({ token: supabaseToken, ref: p.supabase.ref, sql });
    }
    await store.update(id, (x) => { if (!x.appliedSql.includes(file)) x.appliedSql.push(file); });
    return full(id);
  });

  /** Live progress. Sends the whole state each time, so a reloaded page catches up at once. */
  async function events(req, res, id) {
    await store.get(id);
    res.writeHead(200, { 'content-type': 'text/event-stream', 'cache-control': 'no-store', connection: 'keep-alive' });
    const send = (e) => res.write(`data: ${JSON.stringify(e)}\n\n`);
    const state = runs.state(id);
    send(state ? { type: 'state', state } : { type: 'idle' });
    const off = runs.subscribe(id, send);
    const beat = setInterval(() => res.write(': beat\n\n'), 20_000);
    req.on('close', () => { off(); clearInterval(beat); });
  }

  return async function handle(req, res) {
    const json = (status, data) => {
      res.writeHead(status, { 'content-type': 'application/json', 'cache-control': 'no-store', 'x-content-type-options': 'nosniff' });
      res.end(JSON.stringify(data));
    };
    try {
      // Only this computer's own Maketa page may use the API: not other sites, and not generated apps.
      const host = req.headers.host ?? '';
      if (!/^(localhost|127\.0\.0\.1)(:\d+)?$/.test(host)) return json(403, { error: 'Open Maketa at localhost.' });
      const { pathname } = new URL(req.url, `http://${host}`);
      if (!pathname.startsWith('/api/')) return await serveUi(res, pathname);
      const fromSite = req.headers['sec-fetch-site'];
      if ((req.headers.origin && req.headers.origin !== `http://${host}`) || (fromSite && !['same-origin', 'none'].includes(fromSite))) {
        return json(403, { error: 'Not allowed from here.' });
      }
      if (req.method !== 'GET' && req.headers['x-maketa'] !== '1') return json(403, { error: 'Not allowed from here.' });

      const live = /^\/api\/projects\/(p[a-z0-9]{9})\/events$/.exec(pathname);
      if (live && req.method === 'GET') return await events(req, res, live[1]);
      for (const r of routes) {
        const m = r.method === req.method && r.re.exec(pathname);
        if (!m) continue;
        const out = await r.handler({ id: m[1], body: req.method === 'GET' ? {} : await readJson(req) });
        if (!out.download) return json(200, out);
        res.writeHead(200, { 'content-type': 'application/zip', 'content-disposition': `attachment; filename="${out.name}"`, 'cache-control': 'no-store' });
        return res.end(Buffer.from(out.download));
      }
      return json(404, { error: 'Not found.' });
    } catch (e) {
      if (res.headersSent) return res.end();
      if (e instanceof NotFound) return json(404, { error: e.message });
      if (e instanceof Busy) return json(409, { error: e.message });
      if (e instanceof Bad) return json(e.status, { error: e.message });
      if (e instanceof AIError || e instanceof PublishError || e instanceof DataError) return json(422, { error: e.message });
      console.error(e);
      return json(500, { error: 'Something went wrong inside Maketa. Try again.' });
    }
  };

  async function serveUi(res, pathname) {
    const asset = pathname.startsWith('/assets/') ? path.basename(pathname) : 'index.html';
    const data = await fs.readFile(path.join(ui, asset)).catch(() => null);
    res.writeHead(data ? 200 : 404, {
      'content-type': data ? typeOf(asset) : 'text/plain', 'cache-control': 'no-cache', 'x-content-type-options': 'nosniff',
      'content-security-policy': `default-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data: blob:; frame-src http://*.localhost:${previewPort} http://localhost:${previewPort}; frame-ancestors 'none'`,
    });
    res.end(data ?? 'Not found');
  }
}
