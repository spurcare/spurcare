// Start-up for a double click: checks Node, installs what is missing, adds a desktop icon, then runs Maketa.
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import crypto from 'node:crypto';
import { spawnSync } from 'node:child_process';
import { fileURLToPath, pathToFileURL } from 'node:url';

const HOME = fileURLToPath(new URL('../', import.meta.url));

/** The file placed on a Mac desktop. Falls back to any installed Node if the recorded one is gone. */
export function macShortcut(home, node) {
  const q = (s) => `'${s.replace(/'/g, `'\\''`)}'`;
  return `#!/bin/bash
cd ${q(home)} || { echo "The Maketa folder was moved. Open it and double-click Start Maketa again."; exit 1; }
NODE=${q(node)}
[ -x "$NODE" ] || NODE=node
exec "$NODE" server/launch.js
`;
}

/** Put Maketa on the desktop. Returns true when the icon is there. */
export function addDesktopIcon({ platform = process.platform, home = HOME, desktop = path.join(os.homedir(), 'Desktop'), run = spawnSync } = {}) {
  if (platform === 'darwin') {
    const file = path.join(desktop, 'Maketa.command');
    fs.writeFileSync(file, macShortcut(home, process.execPath));
    fs.chmodSync(file, 0o755);
    return true;
  }
  if (platform === 'win32') {
    // Paths travel as environment variables, so spaces and quotes in them can't break the script.
    const script = `$ErrorActionPreference='Stop'
$d=[Environment]::GetFolderPath('Desktop')
$s=(New-Object -ComObject WScript.Shell).CreateShortcut((Join-Path $d 'Maketa.lnk'))
$s.TargetPath=$env:MK_TARGET; $s.WorkingDirectory=$env:MK_DIR; $s.IconLocation=$env:MK_ICON; $s.Save()`;
    const out = run('powershell.exe', ['-NoProfile', '-NonInteractive', '-Command', script], {
      stdio: 'ignore',
      env: { ...process.env, MK_TARGET: path.join(home, 'Start Maketa.bat'), MK_DIR: home, MK_ICON: path.join(home, 'desktop', 'maketa.ico') },
    });
    return out.status === 0;
  }
  return false;
}

function install() {
  const stamp = path.join(HOME, 'node_modules', '.maketa');
  const want = crypto.createHash('sha256').update(fs.readFileSync(path.join(HOME, 'package-lock.json'))).digest('hex');
  if (fs.existsSync(stamp) && fs.readFileSync(stamp, 'utf8') === want) return;
  console.log('\n  Getting Maketa ready. This happens once and can take a minute.\n');
  process.env.PATH = path.dirname(process.execPath) + path.delimiter + (process.env.PATH ?? '');
  const out = spawnSync('npm install --no-audit --no-fund', { cwd: HOME, shell: true, stdio: 'inherit' });
  if (out.status !== 0) throw new Error('Some parts could not be downloaded. Check your internet connection, then start Maketa again.');
  fs.writeFileSync(stamp, want);
}

function iconOnce() {
  const root = process.env.MAKETA_DIR || path.join(os.homedir(), 'Maketa');
  const marker = path.join(root, '.desktop-icon');
  // Remember which folder the icon opens: moving Maketa makes a new one, deleting the icon does not.
  if (process.env.MAKETA_NO_OPEN || (fs.existsSync(marker) && fs.readFileSync(marker, 'utf8') === HOME)) return;
  let done = false;
  try { done = addDesktopIcon(); } catch {}
  if (done) {
    fs.mkdirSync(root, { recursive: true });
    fs.writeFileSync(marker, HOME);
    console.log('  Maketa is now on your desktop.');
  } else if (process.platform === 'win32') {
    console.log('  The desktop icon could not be added. Right-click "Start Maketa" and choose Send to, Desktop.');
  }
}

if (process.argv[1] && import.meta.url === pathToFileURL(fs.realpathSync(process.argv[1])).href) {
  try {
    if (Number(process.versions.node.split('.')[0]) < 22) throw new Error(`Maketa needs Node.js 22 or newer, and this computer has ${process.versions.node}. Get the new one at https://nodejs.org`);
    install();
    iconOnce();
    await import('./index.js');
  } catch (e) {
    console.error(`\n  ${e.message}\n`);
    process.exitCode = 1;
  }
}
