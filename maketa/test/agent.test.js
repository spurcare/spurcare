import test from 'node:test';
import assert from 'node:assert/strict';
import http from 'node:http';
import { tempStore } from './helpers.js';
import { Runs, Busy } from '../server/runs.js';
import { partialString } from '../server/ai/openrouter.js';

/** A stand-in for OpenRouter: each step answers one request. */
async function setup(t, steps) {
  const seen = [];
  const server = http.createServer(async (req, res) => {
    let body = ''; for await (const c of req) body += c;
    seen.push(JSON.parse(body));
    const step = steps[Math.min(seen.length - 1, steps.length - 1)];
    if (typeof step === 'function') return step(req, res);
    if (step.status) { res.writeHead(step.status, { 'content-type': 'application/json' }); return res.end(JSON.stringify({ error: { message: 'x' } })); }
    res.writeHead(200, { 'content-type': 'text/event-stream' });
    const send = (d) => res.write(`data: ${JSON.stringify(d)}\n\n`);
    res.write(': OPENROUTER PROCESSING\n\n');
    if (step.text) for (const c of step.text.match(/.{1,5}/gs)) send({ choices: [{ delta: { content: c } }] });
    (step.calls ?? []).forEach(([name, args], index) => {
      const json = typeof args === 'string' ? args : JSON.stringify(args);
      send({ choices: [{ delta: { tool_calls: [{ index, id: `c${seen.length}_${index}`, function: { name, arguments: '' } }] } }] });
      for (let i = 0; i < json.length; i += 7) send({ choices: [{ delta: { tool_calls: [{ index, function: { arguments: json.slice(i, i + 7) } }] } }] });
    });
    send({ choices: [{ delta: {}, finish_reason: step.finish ?? (step.calls ? 'tool_calls' : 'stop') }], usage: { cost: 0.01 } });
    res.end('data: [DONE]\n\n');
  });
  await new Promise((r) => server.listen(0, '127.0.0.1', r));
  t.after(() => { server.closeAllConnections(); server.close(); });
  process.env.OPENROUTER_BASE_URL = `http://127.0.0.1:${server.address().port}`;
  const store = await tempStore(t);
  await store.saveSettings({ apiKey: 'sk-test' });
  const { id } = await store.create('A shop');
  const runs = new Runs(store, { waits: [5, 5] });
  const go = async (text = 'Make a shop') => { await (await runs.start(id, { text })).done; return store.get(id); };
  return { store, id, runs, seen, go };
}

const app = (body) => ['write_file', { path: 'src/App.tsx', content: `export default function App() {\n  return ${body};\n}\n` }];

test('a request becomes files, a working version and a short reply', async (t) => {
  const s = await setup(t, [
    { text: 'Starting.', calls: [app('<h1 className="text-lg">Hi</h1>'), ['edit_file', { path: 'index.html', find: '<title>New project</title>', replace: '<title>Olive &amp; Oak | Home</title>' }]] },
    { text: 'Your shop is ready.' },
  ]);
  const p = await s.go();
  const reply = p.messages.at(-1);
  assert.equal(reply.outcome, 'built');
  assert.equal(reply.text, 'Your shop is ready.');
  assert.equal(p.versions.length, 1);
  assert.equal(p.name, 'Olive & Oak');
  assert.equal(p.cost, 0.02);
  assert.deepEqual(reply.parts.find((x) => x.type === 'files').files.map((f) => f.path), ['src/App.tsx', 'index.html']);
  assert.equal(s.seen[0].model, 'deepseek/deepseek-v4.1-flash-1214');
});

test('build errors go back to the model until the project works', async (t) => {
  const s = await setup(t, [{ calls: [app('<Missing />')] }, { text: 'Done.' }, { calls: [app('<p>ok</p>')] }, { text: 'Ready.' }]);
  const p = await s.go();
  assert.equal(p.messages.at(-1).outcome, 'built');
  assert.match(s.seen[2].messages.at(-1).content, /src\/App\.tsx:2: .*Missing/);
  assert.equal(p.versions.length, 1);
});

test('when repairs fail the last working version stays up and the next request knows why', async (t) => {
  const s = await setup(t, [{ calls: [app('<p>good</p>')] }, { text: 'Ready.' }, { calls: [app('<Missing />')] }, { text: 'Done.' }]);
  await s.go();
  const p = await s.go('Change it');
  assert.equal(p.messages.at(-1).outcome, 'broken');
  assert.equal(p.current, 1);
  assert.match(p.buildError, /Missing/);
  const n = s.seen.length;
  await s.go('Again');
  assert.match(JSON.stringify(s.seen[n].messages.at(-1)), /left the project not building/);
});

test('a file cut off mid-way is not saved', async (t) => {
  const s = await setup(t, [
    { calls: [['write_file', '{"path":"src/App.tsx","content":"export default function App() { return <di']], finish: 'length' },
    { calls: [app('<p>whole</p>')] }, { text: 'Ready.' },
  ]);
  const p = await s.go();
  assert.equal(p.messages.at(-1).outcome, 'built');
  assert.match(s.seen[1].messages.at(-1).content, /cut off/);
  assert.equal(s.seen[1].messages.at(-2).tool_calls[0].function.arguments, '{}');
});

test('a refused path is explained to the model, not written', async (t) => {
  const s = await setup(t, [{ calls: [['write_file', { path: '../../settings.json', content: '{}' }], app('<p>x</p>')] }, { text: 'Ready.' }]);
  const p = await s.go();
  assert.equal(p.messages.at(-1).outcome, 'built');
  assert.match(s.seen[1].messages.at(-2).content, /outside the project/);
  assert.equal((await s.store.settings()).apiKey, 'sk-test');
});

for (const [status, words] of [[401, /did not accept your API key/], [402, /out of credit/], [429, /busy/], [500, /problem answering/]]) {
  test(`OpenRouter ${status} gives a plain message and keeps the working version`, async (t) => {
    const s = await setup(t, [{ calls: [app('<p>good</p>')] }, { text: 'Ready.' }, { status }]);
    await s.go();
    const p = await s.go('More');
    assert.equal(p.messages.at(-1).outcome, 'error');
    assert.match(p.messages.at(-1).error, words);
    assert.equal(p.current, 1);
    assert.equal(p.buildError, null);
  });
}

test('a short outage is retried without the person noticing', async (t) => {
  const s = await setup(t, [{ status: 503 }, { calls: [app('<p>x</p>')] }, { text: 'Ready.' }]);
  assert.equal((await s.go()).messages.at(-1).outcome, 'built');
});

test('no network gives a plain message', async (t) => {
  const s = await setup(t, [{ text: 'x' }]);
  process.env.OPENROUTER_BASE_URL = 'http://127.0.0.1:9';
  assert.match((await s.go()).messages.at(-1).error, /couldn't reach OpenRouter/);
});

test('Stop ends the run, keeps finished files, and progress can be seen from a second page', async (t) => {
  const s = await setup(t, [{ calls: [app('<p>first</p>')] }, (req, res) => { res.writeHead(200); res.write(': waiting\n\n'); }]);
  const run = await s.runs.start(s.id, { text: 'Go' });
  await assert.rejects(s.runs.start(s.id, { text: 'Twice' }), Busy);
  while (s.seen.length < 2) await new Promise((r) => setTimeout(r, 10));
  assert.equal(s.runs.state(s.id).parts[0].files[0].path, 'src/App.tsx');
  s.runs.stop(s.id);
  await run.done;
  const p = await s.store.get(s.id);
  assert.equal(p.messages.at(-1).outcome, 'stopped');
  assert.equal(p.versions.length, 1);
  assert.equal(s.runs.state(s.id), null);
});

test('a question changes nothing', async (t) => {
  const s = await setup(t, [{ calls: [app('<p>x</p>')] }, { text: 'Ready.' }, { text: 'It uses your browser to save data.' }]);
  await s.go();
  const p = await s.go('Where is my data saved?');
  assert.equal(p.messages.at(-1).outcome, 'answered');
  assert.equal(p.versions.length, 1);
});

test('unfinished arguments can be read while they stream', () => {
  assert.equal(partialString('{"path":"src/A.tsx","content":"a\\n\\"b\\u00e9', 'content'), 'a\n"bé');
  assert.equal(partialString('{"path":"src/A.tsx","content":"a\\', 'content'), 'a');
  assert.equal(partialString('{"pa', 'path'), null);
});
