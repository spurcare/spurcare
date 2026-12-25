import test from 'node:test';
import assert from 'node:assert/strict';
import http from 'node:http';
import fs from 'node:fs/promises';
import path from 'node:path';
import { unzipSync, strFromU8 } from 'fflate';
import { tempStore } from './helpers.js';
import { createApp } from '../server/app.js';
import { previewHandler } from '../server/preview.js';
import { Runs } from '../server/runs.js';
import { buildProject } from '../server/builder.js';

async function listen(t, handler) {
  const server = http.createServer(handler);
  await new Promise((r) => server.listen(0, '127.0.0.1', r));
  t.after(() => { server.closeAllConnections(); server.close(); });
  return server.address().port;
}
function request(port, method, url, { headers = {}, body } = {}) {
  return new Promise((resolve, reject) => {
    const req = http.request({ host: '127.0.0.1', port, method, path: url, headers: { host: `localhost:${port}`, ...headers } }, async (res) => {
      const chunks = []; for await (const c of res) chunks.push(c);
      const raw = Buffer.concat(chunks);
      let json; try { json = JSON.parse(raw); } catch {}
      resolve({ status: res.statusCode, headers: res.headers, raw, json });
    });
    req.on('error', reject);
    req.end(body ? JSON.stringify(body) : undefined);
  });
}
async function setup(t) {
  const store = await tempStore(t);
  const runs = new Runs(store, { waits: [] });
  const port = await listen(t, createApp({ store, runs, ui: store.root, previewPort: 1 }));
  const { id } = await store.create('Olive Shop');
  await store.writeFile(id, 'src/App.tsx', 'export default () => <h1 className="p-3">Olive</h1>;\n');
  await store.saveVersion(id, 'First');
  await runs.publishPreview(id, await buildProject(store.filesDir(id), await store.listFiles(id)));
  const call = (method, url, body, headers) => request(port, method, url, { body, headers: { 'x-maketa': '1', ...headers } });
  return { store, runs, port, id, call };
}

test('other websites and generated apps cannot use the API', async (t) => {
  const { port, id, call, store } = await setup(t);
  for (const headers of [
    { origin: 'https://evil.example' }, { origin: `http://${id}.localhost:${port + 1}` }, { origin: 'null' },
    { 'sec-fetch-site': 'cross-site' }, { 'sec-fetch-site': 'same-site' }, { host: 'evil.example' }, { host: `${id}.localhost:${port}` },
  ]) {
    assert.equal((await call('GET', '/api/state', undefined, headers)).status, 403, JSON.stringify(headers));
    assert.equal((await call('DELETE', `/api/projects/${id}`, undefined, headers)).status, 403, JSON.stringify(headers));
  }
  assert.equal((await request(port, 'DELETE', `/api/projects/${id}`)).status, 403);
  assert.ok(await store.get(id));
});

test('keys never reach the browser', async (t) => {
  const { call, store, id } = await setup(t);
  await store.saveSettings({ apiKey: 'sk-or-v1-supersecret-abcd', netlifyToken: 'nfp_hidden', supabaseToken: 'sbp_hidden' });
  const all = (await call('GET', '/api/state')).raw.toString() + (await call('GET', `/api/projects/${id}`)).raw.toString();
  assert.doesNotMatch(all, /supersecret|nfp_hidden|sbp_hidden/);
  assert.match(all, /"keyEnd":"abcd"/);
});

test('previews are served from their own address and stay inside the project', async (t) => {
  const { store, id } = await setup(t);
  await store.writeFile(id, 'public/robots.txt', 'hello');
  await store.saveSettings({ apiKey: 'sk-secret' });
  const port = await listen(t, previewHandler(store));
  const own = { headers: { host: `${id}.localhost:${port}` } };
  const page = await request(port, 'GET', '/', own);
  assert.match(page.raw.toString(), /__maketa\/runtime\.js[\s\S]*__maketa\/app\.js/);
  assert.equal((await request(port, 'GET', '/__maketa/app.js', own)).status, 200);
  assert.equal((await request(port, 'GET', '/robots.txt', own)).raw.toString(), 'hello');
  assert.equal((await request(port, 'GET', `/p/${id}/robots.txt`)).raw.toString(), 'hello');
  for (const bad of ['/../project.json', '/%2e%2e/%2e%2e/project.json', '/__maketa/../../project.json', '/__maketa/%2e%2e/project.json', '/..%2f..%2f..%2f..%2fsettings.json']) {
    assert.equal((await request(port, 'GET', bad, own)).status, 404, bad);
  }
});

test('a project can be renamed, restored, downloaded and deleted', async (t) => {
  const { call, store, id } = await setup(t);
  assert.equal((await call('PATCH', `/api/projects/${id}`, { name: 'Ελιά' })).json.name, 'Ελιά');
  await store.writeFile(id, 'src/App.tsx', 'broken(');
  assert.equal((await call('GET', `/api/projects/${id}/site.zip`)).status, 409);
  assert.equal((await call('POST', `/api/projects/${id}/restore`, { version: 1 })).json.current, 1);
  const site = unzipSync((await call('GET', `/api/projects/${id}/site.zip`)).raw);
  assert.ok(site['index.html']);
  const source = unzipSync((await call('GET', `/api/projects/${id}/source.zip`)).raw);
  assert.match(strFromU8(source['my-app/package.json']), /"vite"/);
  assert.match(strFromU8(source['my-app/src/App.tsx']), /Olive/);
  assert.equal((await call('DELETE', `/api/projects/${id}`)).status, 200);
  assert.equal((await call('GET', `/api/projects/${id}`)).status, 404);
});

test('publishing creates a site once, then updates the same address', async (t) => {
  const seen = [];
  const port = await listen(t, async (req, res) => {
    const chunks = []; for await (const c of req) chunks.push(c);
    seen.push([req.method, req.url, req.headers['content-type'], Buffer.concat(chunks)]);
    res.end(JSON.stringify(/deploys/.test(req.url) ? { id: 'd1', state: 'ready' } : { id: 's1', ssl_url: 'https://olive.example' }));
  });
  process.env.NETLIFY_API_URL = `http://127.0.0.1:${port}`;
  const { call, store, id } = await setup(t);
  assert.match((await call('POST', `/api/projects/${id}/publish`)).json.error, /Netlify token/);
  await store.saveSettings({ netlifyToken: 'n' });
  assert.equal((await call('POST', `/api/projects/${id}/publish`)).json.published.url, 'https://olive.example');
  await call('POST', `/api/projects/${id}/publish`);
  assert.deepEqual(seen.map((s) => `${s[0]} ${s[1]}`), ['POST /sites', 'POST /sites/s1/deploys', 'GET /sites/s1', 'POST /sites/s1/deploys']);
  assert.ok(unzipSync(seen[1][3])['index.html']);
});

test('Supabase: secret keys are refused, and SQL runs only on request', async (t) => {
  const seen = [];
  const port = await listen(t, async (req, res) => {
    let b = ''; for await (const c of req) b += c;
    seen.push([req.url, JSON.parse(b).query]);
    res.writeHead(seen.length === 1 ? 201 : 400); res.end(JSON.stringify({ message: 'relation "x" already exists' }));
  });
  process.env.SUPABASE_API_URL = `http://127.0.0.1:${port}`;
  const { call, store, id } = await setup(t);
  const url = 'https://abcdefghijklmnop.supabase.co';
  const jwt = (role) => `x.${Buffer.from(JSON.stringify({ role })).toString('base64url')}.y`;
  for (const key of ['sb_secret_abc', jwt('service_role')]) assert.match((await call('PUT', `/api/projects/${id}/data`, { url, key })).json.error, /secret key/);
  assert.match((await call('PUT', `/api/projects/${id}/data`, { url: 'https://evil.example', key: jwt('anon') })).json.error, /not a Supabase project URL/);
  assert.equal((await call('PUT', `/api/projects/${id}/data`, { url, key: jwt('anon') })).json.supabase.ref, 'abcdefghijklmnop');
  assert.match((await store.readText(id))['src/lib/supabase.ts'], /createClient/);
  await store.writeFile(id, 'supabase/migrations/0001_init.sql', 'create table x();');
  await store.saveSettings({ supabaseToken: 's' });
  assert.equal(seen.length, 0);
  const sql = { path: 'supabase/migrations/0001_init.sql' };
  assert.equal((await call('POST', `/api/projects/${id}/sql`, sql)).json.migrations[0].applied, true);
  assert.match(seen[0][1], /create table x/);
  assert.match((await call('POST', `/api/projects/${id}/sql`, sql)).json.error, /already exists/);
  assert.equal((await call('POST', `/api/projects/${id}/sql`, { path: '../project.json' })).status, 404);
});

test('bad requests get a plain answer', async (t) => {
  const { call, id } = await setup(t);
  assert.match((await call('POST', '/api/projects', { text: '  ' })).json.error, /Describe/);
  assert.match((await call('POST', `/api/projects/${id}/messages`, { text: 'x', images: ['data:text/html;base64,AAAA'] })).json.error, /PNG/);
  assert.equal((await call('GET', '/api/projects/pzzzzzzzzz')).status, 404);
  assert.equal((await call('POST', `/api/projects/${id}/restore`, { version: 9 })).status, 404);
});
