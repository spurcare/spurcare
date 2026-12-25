import fs from 'node:fs/promises';
import path from 'node:path';
import { streamChat, partialString, AIError } from './openrouter.js';
import { TOOLS, runTool, ToolError } from './tools.js';
import { SYSTEM, projectContext, formatErrors } from './prompt.js';
import { buildProject } from '../builder.js';

const MAX_STEPS = 24;
const MAX_REPAIRS = 4;
const HISTORY = 12;

const CONTINUE_CUT = 'Your last message was cut off before this call finished, so nothing was saved for it. Send this file again. If it is long, split it into smaller files.';

function pastMessages(messages) {
  return messages.slice(-HISTORY).filter((m) => m.text).map((m) => ({ role: m.role, content: m.text }));
}

async function imageParts(store, id, images) {
  return Promise.all(images.map(async (rel) => {
    const data = await fs.readFile(path.join(store.filesDir(id), rel));
    const ext = path.extname(rel).slice(1).replace('jpg', 'jpeg');
    return { type: 'image_url', image_url: { url: `data:image/${ext};base64,${data.toString('base64')}` } };
  }));
}

/**
 * Carry out one request: let the model edit files, build, and send errors back until it works.
 * `view` receives progress. Returns { outcome: 'built' | 'answered' | 'broken', build?, errors? }.
 */
export async function runAgent({ store, project, request, images = [], settings, signal, view, waits }) {
  const id = project.id;
  const history = pastMessages(project.messages.slice(0, -1));
  const context = projectContext({
    files: await store.readText(id), allFiles: await store.listFiles(id),
    supabase: project.supabase, appliedSql: project.appliedSql, buildError: project.buildError,
  });
  const text = `${context}\n\n# Request\n${request}`;
  const messages = [
    { role: 'system', content: SYSTEM },
    ...history,
    { role: 'user', content: images.length ? [{ type: 'text', text }, ...(await imageParts(store, id, images))] : text },
  ];

  const isFirst = project.versions.length === 0;
  let changed = Boolean(project.buildError);
  let touched = false;
  let repairs = 0;
  let nudged = false;

  for (let step = 0; step < MAX_STEPS; step++) {
    signal.throwIfAborted();
    view.phase(repairs ? 'fixing' : 'thinking');
    const reply = await streamChat({
      apiKey: settings.apiKey, signal, waits,
      body: {
        model: settings.model, messages, tools: TOOLS, max_tokens: 60_000,
        ...(settings.effort ? { reasoning: { effort: settings.effort } } : {}),
      },
      onText: (t) => view.text(t),
      onReasoning: (t) => view.note(t),
      onTool: (call, index) => {
        const file = partialString(call.args, 'path');
        if (!file) return;
        view.writing(`${step}:${index}`, call.name, file, partialString(call.args, call.name === 'edit_file' ? 'replace' : 'content') ?? '');
      },
      onRestart: () => view.restart(),
    });
    view.cost(reply.cost);
    view.commit();

    if (reply.toolCalls.length) {
      const calls = reply.toolCalls.map((c, i) => {
        let args = null;
        try { args = JSON.parse(c.args || '{}'); } catch {}
        return { ...c, id: c.id || `call_${step}_${i}`, parsed: args };
      });
      messages.push({
        role: 'assistant', content: reply.text || null,
        // Some providers reject a history whose arguments are not valid JSON.
        tool_calls: calls.map((c) => ({ id: c.id, type: 'function', function: { name: c.name, arguments: c.parsed ? c.args || '{}' : '{}' } })),
        ...(reply.reasoningDetails.length ? { reasoning_details: reply.reasoningDetails } : {}),
      });
      for (const [i, c] of calls.entries()) {
        signal.throwIfAborted();
        let content;
        try {
          if (!c.parsed) throw new ToolError(reply.finish === 'length' ? CONTINUE_CUT : 'The arguments were not valid JSON. Send the call again.');
          const done = await runTool(store, id, c.name, c.parsed);
          content = done.result;
          if (done.path) { changed = touched = true; view.wrote(`${step}:${i}`, done); }
        } catch (e) {
          if (!(e instanceof ToolError)) throw e;
          content = `Error: ${e.message}`;
          view.refused(`${step}:${i}`);
        }
        messages.push({ role: 'tool', tool_call_id: c.id, content });
      }
      continue;
    }

    messages.push({ role: 'assistant', content: reply.text || '(done)' });
    if (!changed) {
      if (isFirst && !nudged && !reply.text.includes('?')) {
        nudged = true;
        messages.push({ role: 'user', content: 'No files were written. Write them now with write_file.' });
        continue;
      }
      return { outcome: 'answered' };
    }

    view.phase('building');
    const build = await buildProject(store.filesDir(id), await store.listFiles(id));
    if (build.ok) return { outcome: 'built', build };
    if (repairs >= MAX_REPAIRS) return { outcome: 'broken', errors: formatErrors(build.errors) };
    repairs++;
    touched = false;
    view.repair();
    messages.push({ role: 'user', content: `The build failed:\n${formatErrors(build.errors)}\n\nFix the cause with the tools, then finish with the same kind of short summary of the whole request. Don't mention these errors.` });
  }
  if (!touched && !changed) return { outcome: 'answered' };
  const build = await buildProject(store.filesDir(id), await store.listFiles(id));
  return build.ok ? { outcome: 'built', build } : { outcome: 'broken', errors: formatErrors(build.errors) };
}

export { AIError };
