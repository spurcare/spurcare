import fs from 'node:fs/promises';
import path from 'node:path';
import os from 'node:os';
import crypto from 'node:crypto';
import { fileURLToPath } from 'node:url';

const TEMPLATE = fileURLToPath(new URL('../template/', import.meta.url));
const ID = /^p[a-z0-9]{9}$/;
const TEXT = /\.(tsx?|jsx?|css|json|svg|html|txt|xml|webmanifest|sql|md)$/i;

export const DEFAULT_MODEL = 'deepseek/deepseek-v4.1-flash-1214';

export class NotFound extends Error {}

async function writeAtomic(file, data, mode) {
  await fs.mkdir(path.dirname(file), { recursive: true });
  const tmp = `${file}.${crypto.randomBytes(4).toString('hex')}.tmp`;
  await fs.writeFile(tmp, data, mode ? { mode } : undefined);
  await fs.rename(tmp, file);
}

async function walk(dir, base = dir, out = []) {
  let entries = [];
  try { entries = await fs.readdir(dir, { withFileTypes: true }); } catch { return out; }
  for (const e of entries) {
    const full = path.join(dir, e.name);
    if (e.isDirectory()) await walk(full, base, out);
    else if (e.isFile()) out.push(path.relative(base, full).split(path.sep).join('/'));
  }
  return out.sort();
}

export class Store {
  constructor(root = process.env.MAKETA_DIR || path.join(os.homedir(), 'Maketa')) {
    this.root = root;
    this.locks = new Map();
  }

  // --- settings -----------------------------------------------------------

  async settings() {
    let saved = {};
    try { saved = JSON.parse(await fs.readFile(path.join(this.root, 'settings.json'), 'utf8')); } catch {}
    return {
      model: DEFAULT_MODEL,
      effort: 'high',
      ...saved,
      apiKey: saved.apiKey || process.env.OPENROUTER_API_KEY || '',
    };
  }

  async saveSettings(patch) {
    return this.#lock('settings', async () => {
      const file = path.join(this.root, 'settings.json');
      let saved = {};
      try { saved = JSON.parse(await fs.readFile(file, 'utf8')); } catch {}
      for (const [k, v] of Object.entries(patch)) {
        if (v === null || v === '') delete saved[k];
        else saved[k] = v;
      }
      // Owner-only: this file holds the API keys.
      await writeAtomic(file, JSON.stringify(saved, null, 2), 0o600);
    });
  }

  // --- projects -----------------------------------------------------------

  dir(id) {
    if (!ID.test(id)) throw new NotFound('No such project.');
    return path.join(this.root, 'projects', id);
  }
  filesDir(id) { return path.join(this.dir(id), 'files'); }
  previewDir(id) { return path.join(this.dir(id), 'preview'); }

  async create(name) {
    const id = 'p' + Array.from(crypto.randomBytes(9), (b) => (b % 36).toString(36)).join('');
    const now = Date.now();
    const project = {
      id, name, createdAt: now, updatedAt: now,
      messages: [], versions: [], current: 0, cost: 0,
      buildError: null, supabase: null, appliedSql: [], published: null,
    };
    await fs.cp(TEMPLATE, this.filesDir(id), { recursive: true });
    await writeAtomic(path.join(this.dir(id), 'project.json'), JSON.stringify(project));
    return project;
  }

  async get(id) {
    try {
      return JSON.parse(await fs.readFile(path.join(this.dir(id), 'project.json'), 'utf8'));
    } catch (e) {
      if (e.code === 'ENOENT') throw new NotFound('No such project.');
      throw e;
    }
  }

  /** Read, change and save a project without losing a concurrent change. */
  async update(id, change) {
    return this.#lock(id, async () => {
      const project = await this.get(id);
      await change(project);
      project.updatedAt = Date.now();
      await writeAtomic(path.join(this.dir(id), 'project.json'), JSON.stringify(project));
      return project;
    });
  }

  async list() {
    let ids = [];
    try { ids = await fs.readdir(path.join(this.root, 'projects')); } catch {}
    const projects = [];
    for (const id of ids) {
      if (!ID.test(id)) continue;
      try { projects.push(await this.get(id)); } catch {}
    }
    return projects.sort((a, b) => b.updatedAt - a.updatedAt);
  }

  async remove(id) {
    await this.get(id);
    await fs.rm(this.dir(id), { recursive: true, force: true });
  }

  // --- files --------------------------------------------------------------

  async listFiles(id) { return walk(this.filesDir(id)); }

  async readText(id) {
    const out = {};
    for (const p of await this.listFiles(id)) {
      if (TEXT.test(p)) out[p] = await fs.readFile(path.join(this.filesDir(id), p), 'utf8');
    }
    return out;
  }

  async writeFile(id, rel, data) { await writeAtomic(path.join(this.filesDir(id), rel), data); }
  async deleteFile(id, rel) { await fs.rm(path.join(this.filesDir(id), rel), { force: true }); }

  // --- versions -----------------------------------------------------------

  async saveVersion(id, label) {
    const files = {};
    for (const p of await this.listFiles(id)) {
      files[p] = (await fs.readFile(path.join(this.filesDir(id), p))).toString('base64');
    }
    let n;
    await this.update(id, async (project) => {
      n = (project.versions.at(-1)?.n ?? 0) + 1;
      await writeAtomic(path.join(this.dir(id), 'versions', `${n}.json`), JSON.stringify(files));
      project.versions.push({ n, at: Date.now(), label: label.slice(0, 140) });
      project.current = n;
      project.buildError = null;
    });
    return n;
  }

  /** Put the working files back to a saved version. Uploaded pictures are kept. */
  async restoreFiles(id, n) {
    let files;
    try {
      files = JSON.parse(await fs.readFile(path.join(this.dir(id), 'versions', `${Number(n)}.json`), 'utf8'));
    } catch { throw new NotFound('That version is no longer available.'); }
    for (const p of await this.listFiles(id)) {
      if (!(p in files) && !p.startsWith('public/uploads/')) await this.deleteFile(id, p);
    }
    for (const [p, b64] of Object.entries(files)) await this.writeFile(id, p, Buffer.from(b64, 'base64'));
  }

  #lock(key, fn) {
    const prev = this.locks.get(key) ?? Promise.resolve();
    const next = prev.catch(() => {}).then(fn);
    this.locks.set(key, next.catch(() => {}));
    return next;
  }
}
