import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs/promises';
import os from 'node:os';
import path from 'node:path';
import { execFileSync } from 'node:child_process';
import { addDesktopIcon } from '../server/launch.js';

test('the Mac desktop icon starts Maketa from its own folder, whatever the folder is called', async (t) => {
  const root = await fs.mkdtemp(path.join(os.tmpdir(), "maketa it's Φάκελος "));
  t.after(() => fs.rm(root, { recursive: true, force: true }));
  await fs.mkdir(path.join(root, 'server'));
  await fs.writeFile(path.join(root, 'server/launch.js'), 'console.log("started in " + process.cwd())');
  assert.equal(addDesktopIcon({ platform: 'darwin', home: root, desktop: root }), true);
  const file = path.join(root, 'Maketa.command');
  assert.equal((await fs.stat(file)).mode & 0o777, 0o755);
  assert.match(execFileSync(file).toString(), new RegExp(`started in ${await fs.realpath(root)}`));
});

test('the Windows icon points at the start file and reports failure', () => {
  let call;
  const run = (status) => (cmd, args, options) => { call = { cmd, args, options }; return { status }; };
  assert.equal(addDesktopIcon({ platform: 'win32', home: '/m', run: run(0) }), true);
  assert.equal(call.cmd, 'powershell.exe');
  assert.match(call.options.env.MK_TARGET, /Start Maketa\.bat$/);
  assert.match(call.options.env.MK_ICON, /maketa\.ico$/);
  assert.equal(addDesktopIcon({ platform: 'win32', home: '/m', run: run(1) }), false);
});

test('the start files keep the line endings their systems need', async () => {
  const bat = await fs.readFile(new URL('../Start Maketa.bat', import.meta.url), 'latin1');
  assert.ok(bat.split('\n').slice(0, -1).every((l) => l.endsWith('\r')));
  assert.doesNotMatch(await fs.readFile(new URL('../Start Maketa.command', import.meta.url), 'latin1'), /\r/);
});
