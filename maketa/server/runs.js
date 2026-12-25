import path from 'node:path';
import fs from 'node:fs/promises';
import { runAgent, AIError } from './ai/agent.js';
import { formatErrors } from './ai/prompt.js';
import { buildProject } from './builder.js';

export class Busy extends Error {}

const titleOf = (html) => {
  const raw = /<title>([^<]*)<\/title>/i.exec(html)?.[1]?.replace(/&amp;/g, '&').replace(/&#39;|&apos;/g, "'").replace(/&quot;/g, '"').trim();
  return raw && raw !== 'New project' ? raw.split(/\s+[|–—·-]\s+/)[0].slice(0, 60) : null;
};

/** Runs requests and holds their progress, so the page can reload without losing sight of a build. */
export class Runs {
  constructor(store, { waits } = {}) {
    this.store = store;
    this.waits = waits;
    this.active = new Map();
    this.listeners = new Map();
  }

  state(id) { return this.active.get(id)?.state ?? null; }

  subscribe(id, fn) {
    if (!this.listeners.has(id)) this.listeners.set(id, new Set());
    this.listeners.get(id).add(fn);
    return () => this.listeners.get(id)?.delete(fn);
  }

  #emit(id, event) { for (const fn of this.listeners.get(id) ?? []) fn(event); }

  stop(id) { this.active.get(id)?.abort.abort(); }

  /** Write a good build where the preview server reads it. */
  async publishPreview(id, build) {
    const dir = this.store.previewDir(id);
    await fs.mkdir(dir, { recursive: true });
    await fs.writeFile(path.join(dir, 'app.js'), build.js);
    await fs.writeFile(path.join(dir, 'app.css'), build.css);
    await fs.writeFile(path.join(dir, 'index.html'), build.html);
  }

  async start(id, { text, request = text, images = [], pick = null, kind = 'ask' }) {
    if (this.active.has(id)) throw new Busy('Maketa is still working on your last request.');
    const abort = new AbortController();
    const state = { status: 'running', phase: 'thinking', parts: [], live: null, notes: '', cost: 0, startedAt: Date.now() };
    const run = { state, abort };
    this.active.set(id, run);
    let project;
    try {
      project = await this.store.update(id, (p) => {
        p.messages.push({ role: 'user', text, at: Date.now(), kind, ...(images.length ? { images } : {}), ...(pick ? { pick } : {}) });
      });
    } catch (e) { this.active.delete(id); throw e; }
    run.done = this.#work(project, run, { request, images }).finally(() => {
      this.active.delete(id);
      this.#emit(id, { type: 'finished' });
    });
    return run;
  }

  async #work(project, run, { request, images }) {
    const { id } = project;
    const { state, abort } = run;
    let timer = null;
    const changed = () => { timer ??= setTimeout(() => { timer = null; this.#emit(id, { type: 'state', state }); }, 80); };
    const view = makeView(state, changed);
    changed();

    const lastUser = project.messages.at(-1);
    let result = {};
    let version = null;
    try {
      const settings = await this.store.settings();
      if (!settings.apiKey) throw new AIError('Add your OpenRouter API key in Settings to start building.', { code: 'key' });
      result = await runAgent({ store: this.store, project, request, images, settings, signal: abort.signal, view, waits: this.waits });
      if (result.outcome === 'built') {
        await this.publishPreview(id, result.build);
        version = await this.store.saveVersion(id, lastUser.text);
      }
    } catch (e) {
      result = abort.signal.aborted ? { outcome: 'stopped' }
        : { outcome: 'error', error: e instanceof AIError ? e.message : 'Something went wrong inside Maketa. Try again.', code: e.code };
      if (!(e instanceof AIError) && !abort.signal.aborted) console.error(e);
      // Keep files written before the interruption, if together they still make a working project.
      const wrote = state.parts.some((p) => p.type === 'files' && p.files.some((f) => f.state === 'done'));
      if (wrote) {
        const build = await buildProject(this.store.filesDir(id), await this.store.listFiles(id)).catch(() => null);
        if (build?.ok) {
          await this.publishPreview(id, build);
          version = await this.store.saveVersion(id, `${lastUser.text} (partly done)`);
        } else result.errors = build ? formatErrors(build.errors) : 'The project does not build.';
      }
    }
    clearTimeout(timer);

    const parts = state.parts
      .map((p) => (p.type === 'files' ? { ...p, files: p.files.filter((f) => f.state === 'done') } : p))
      .filter((p) => (p.type === 'files' ? p.files.length : p.text.trim()));
    const html = (await this.store.readText(id))['index.html'] ?? '';
    await this.store.update(id, (p) => {
      p.messages.push({
        role: 'assistant', at: Date.now(), parts, outcome: result.outcome, version, cost: state.cost,
        text: parts.filter((x) => x.type === 'text').at(-1)?.text.trim() ?? '',
        ms: Date.now() - state.startedAt,
        ...(result.error ? { error: result.error, code: result.code } : {}),
      });
      p.cost += state.cost;
      if (result.errors) p.buildError = result.errors;
      if (!p.renamed && version) p.name = titleOf(html) ?? p.name;
    }).catch(() => {}); // the project may have been deleted meanwhile
  }
}

function makeView(state, changed) {
  let mark = 0; // parts before this index belong to finished steps
  const last = (type) => { const p = state.parts.at(-1); return p?.type === type && state.parts.length > mark ? p : null; };
  const files = () => {
    let p = state.parts.at(-1);
    if (p?.type !== 'files') state.parts.push((p = { type: 'files', files: [] }));
    return p.files;
  };
  const find = (key) => state.parts.flatMap((p) => p.files ?? []).find((f) => f.key === key);
  return {
    phase(p) { state.phase = p; if (p === 'building') state.live = null; if (p === 'thinking' || p === 'fixing') state.notes = ''; changed(); },
    note(t) { state.notes = (state.notes + t).slice(-3000); changed(); }, // shows the model is at work while it plans
    text(t) { const p = last('text') ?? state.parts[state.parts.push({ type: 'text', text: '' }) - 1]; p.text += t; state.phase = 'writing'; changed(); },
    writing(key, tool, file, code) {
      if (tool === 'read_file') return;
      let f = find(key);
      if (!f) files().push((f = { key, path: file, action: tool === 'edit_file' ? 'edit' : tool === 'delete_file' ? 'delete' : 'write', state: 'writing', lines: 0 }));
      f.path = file.replace(/^(\.?\/)+/, '');
      f.lines = code ? code.split('\n').length : 0;
      if (code) state.live = { path: f.path, code };
      state.phase = 'writing';
      changed();
    },
    wrote(key, done) {
      let f = find(key);
      if (!f) files().push((f = { key }));
      Object.assign(f, { path: done.path, action: done.action, lines: done.lines ?? 0, state: 'done' });
      changed();
    },
    refused(key) { const f = find(key); if (f) f.state = 'failed'; changed(); },
    repair() { state.phase = 'fixing'; mark = state.parts.length; state.parts.push({ type: 'note', text: 'Fixing an error it found' }); mark = state.parts.length; changed(); },
    commit() { mark = state.parts.length; changed(); },
    restart() { state.parts.length = mark; state.live = null; state.phase = 'waiting'; changed(); },
    cost(c) { state.cost += c || 0; changed(); },
  };
}
