import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs/promises';
import path from 'node:path';
import { tempStore } from './helpers.js';
import { buildProject, buildSite } from '../server/builder.js';
import { runTool, safePath, ToolError } from '../server/ai/tools.js';

async function project(t, files = {}) {
  const store = await tempStore(t);
  const { id } = await store.create('Test');
  for (const [p, c] of Object.entries(files)) await store.writeFile(id, p, c);
  return { store, id, root: store.filesDir(id), build: async (m) => buildProject(store.filesDir(id), await store.listFiles(id), m) };
}

test('the starter project builds', async (t) => {
  const p = await project(t);
  const out = await p.build();
  assert.deepEqual(out.errors ?? [], []);
  assert.match(out.css, /min-h-screen/);
});

test('libraries, aliases and Tailwind classes work, and elements carry their source line', async (t) => {
  const p = await project(t, {
    'src/App.tsx': `import { useState } from 'react';
import { HashRouter, Routes, Route } from 'react-router';
import { motion } from 'motion/react';
import { Coffee } from 'lucide-react';
import { cn } from '@/lib/utils';
export default function App() {
  const [n] = useState(1);
  return <HashRouter><Routes><Route path="/" element={<motion.p className={cn('text-[#123456]', n && 'p-7')}><Coffee /></motion.p>} /></Routes></HashRouter>;
}`,
  });
  const out = await p.build();
  assert.deepEqual(out.errors ?? [], []);
  assert.match(out.css, /#123456/);
  assert.match(out.js, /data-mk/);
  const site = await buildSite(p.root, await p.store.listFiles(p.id));
  assert.ok(site.ok);
  assert.doesNotMatch(site.files['index.html'].toString(), /main\.tsx/);
  const js = Object.entries(site.files).find(([k]) => k.endsWith('.js'))[1].toString();
  assert.doesNotMatch(js, /data-mk/);
});

test('mistakes are reported with the file and line', async (t) => {
  const cases = [
    ['export default function App() { return <div> }', /src\/App\.tsx/, /./],
    [`import x from 'left-pad';\nexport default () => <p>{x}</p>;`, /src\/App\.tsx/, /not available/],
    [`import { NoSuchIcon } from 'lucide-react';\nexport default () => <NoSuchIcon />;`, /src\/App\.tsx/, /NoSuchIcon/],
    [`import { Hero } from './Hero';\nexport default () => <Hero />;`, /src\/App\.tsx/, /Could not find/],
    [`export default () => (\n  <Missing />);`, /src\/App\.tsx/, /Missing.*never imported/],
    [`import { supabase } from '@/lib/supabase';\nexport default () => <p>{String(supabase)}</p>;`, /App/, /No Supabase project is connected/],
  ];
  await Promise.all(cases.map(async ([code, file, text]) => {
    const out = await (await project(t, { 'src/App.tsx': code })).build();
    assert.equal(out.ok, false, code);
    assert.match(out.errors[0].file ?? '', file, code);
    assert.match(out.errors[0].text, text, code);
  }));
});

test('an unknown type name alone does not fail the build', async (t) => {
  const p = await project(t, { 'src/App.tsx': 'type P = { a: Whatever };\nexport default function App(p: P) { return <p>{String(p.a)}</p>; }' });
  assert.equal((await p.build()).ok, true);
});

test('generated code cannot bundle files from outside its project', async (t) => {
  const p = await project(t, { 'src/App.tsx': `import s from '../../../../settings.json';\nexport default () => <p>{JSON.stringify(s)}</p>;` });
  await p.store.saveSettings({ apiKey: 'sk-secret' });
  const out = await p.build();
  assert.equal(out.ok, false);
  assert.match(out.errors[0].text, /outside the project/);
  const css = await project(t, { 'src/index.css': '@import "../../../../settings.json";' });
  assert.equal((await css.build()).ok, false);
});

test('the model can only write inside the project', () => {
  for (const bad of ['../x.ts', 'src/../../x.ts', '/etc/passwd', 'src\\..\\x.ts', 'package.json', '.env', 'public/x.html', 'src/x.sh', '', null]) {
    assert.throws(() => safePath(bad), ToolError, String(bad));
  }
  assert.equal(safePath('/src/App.tsx'), 'src/App.tsx');
  assert.equal(safePath('./src/pages/Home.tsx'), 'src/pages/Home.tsx');
});

test('protected files are refused and edits must match exactly once', async (t) => {
  const { store, id, root } = await project(t, { 'src/A.ts': 'const a = 1;\nconst b = 1;\n' });
  await assert.rejects(runTool(store, id, 'write_file', { path: 'src/main.tsx', content: 'x' }), /managed by Maketa/);
  await assert.rejects(runTool(store, id, 'edit_file', { path: 'src/A.ts', find: '= 1', replace: '= 2' }), /more than once/);
  await assert.rejects(runTool(store, id, 'edit_file', { path: 'src/A.ts', find: 'nope', replace: '' }), /not in src\/A\.ts/);
  await runTool(store, id, 'edit_file', { path: 'src/A.ts', find: 'a = 1', replace: "a = '$&$1'" });
  assert.equal(await fs.readFile(path.join(root, 'src/A.ts'), 'utf8'), "const a = '$&$1';\nconst b = 1;\n");
});

test('versions restore files and keep uploaded pictures', async (t) => {
  const { store, id } = await project(t, { 'src/App.tsx': 'one' });
  const n = await store.saveVersion(id, 'First');
  await store.writeFile(id, 'src/App.tsx', 'two');
  await store.writeFile(id, 'src/Extra.tsx', 'x');
  await store.writeFile(id, 'public/uploads/a.png', 'img');
  await store.restoreFiles(id, n);
  const files = await store.readText(id);
  assert.equal(files['src/App.tsx'], 'one');
  assert.ok(!('src/Extra.tsx' in files));
  assert.ok((await store.listFiles(id)).includes('public/uploads/a.png'));
  await assert.rejects(store.restoreFiles(id, 99), /no longer available/);
});

test('settings are private to the owner and simultaneous updates are not lost', async (t) => {
  const store = await tempStore(t);
  await store.saveSettings({ apiKey: 'k' });
  assert.equal((await fs.stat(path.join(store.root, 'settings.json'))).mode & 0o077, 0);
  const { id } = await store.create('x');
  await Promise.all(Array.from({ length: 20 }, () => store.update(id, (p) => { p.cost += 1; })));
  assert.equal((await store.get(id)).cost, 20);
});
