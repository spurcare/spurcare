import fs from 'node:fs/promises';
import path from 'node:path';

const MAX_BYTES = 200_000;
const ALLOWED = [
  /^index\.html$/,
  /^src\/[\w@.[\]()/-]+\.(tsx?|jsx?|css|json|svg)$/,
  /^public\/[\w@./-]+\.(svg|txt|json|xml|webmanifest|css)$/,
  /^supabase\/migrations\/[\w.-]+\.sql$/,
];
const PROTECTED = {
  'src/main.tsx': 'it starts the app. Put your code in src/App.tsx',
  'src/lib/supabase.ts': 'Maketa writes it when a Supabase project is connected. Import { supabase } from "@/lib/supabase"',
};

export class ToolError extends Error {}

/** Turn a path from the model into a safe project path, or refuse it. */
export function safePath(input) {
  if (typeof input !== 'string' || !input.trim()) throw new ToolError('A file path is required.');
  const raw = input.trim().replace(/^(\.?\/)+/, '');
  if (raw.includes('\\') || raw.includes('\0') || raw.split('/').includes('..')) {
    throw new ToolError(`"${input}" is outside the project.`);
  }
  const p = path.posix.normalize(raw);
  if (!ALLOWED.some((re) => re.test(p))) {
    throw new ToolError(`"${input}" can't be written. Use src/ (.tsx .ts .css .json .svg), public/ (.svg .txt .json .xml), supabase/migrations/ (.sql) or index.html.`);
  }
  return p;
}

function writable(input) {
  const p = safePath(input);
  if (PROTECTED[p]) throw new ToolError(`${p} is managed by Maketa: ${PROTECTED[p]}.`);
  return p;
}

const str = (description) => ({ type: 'string', description });
const tool = (name, description, properties) => ({
  type: 'function',
  function: { name, description, parameters: { type: 'object', properties, required: Object.keys(properties), additionalProperties: false } },
});

export const TOOLS = [
  tool('write_file', 'Create a file, or replace a whole file. Always give the complete contents.', {
    path: str('Project path, e.g. src/components/Hero.tsx'),
    content: str('The complete file contents'),
  }),
  tool('edit_file', 'Change part of an existing file. Best for small changes.', {
    path: str('Project path'),
    find: str('Exact text to replace, copied from the file. It must occur exactly once, so include enough surrounding lines.'),
    replace: str('The text to put in its place'),
  }),
  tool('delete_file', 'Delete a file that is no longer used.', { path: str('Project path') }),
  tool('read_file', 'Read the current contents of a project file.', { path: str('Project path') }),
];

/** Run one tool call. Returns { result, path?, action?, lines? }; throws ToolError for the model to correct. */
export async function runTool(store, id, name, args) {
  const root = store.filesDir(id);
  const read = async (p) => {
    try { return await fs.readFile(path.join(root, p), 'utf8'); }
    catch { throw new ToolError(`${p} does not exist.`); }
  };
  switch (name) {
    case 'write_file': {
      const p = writable(args.path);
      if (typeof args.content !== 'string') throw new ToolError('content is required.');
      if (Buffer.byteLength(args.content) > MAX_BYTES) throw new ToolError(`${p} is too large. Split it into smaller files.`);
      const content = args.content.endsWith('\n') ? args.content : args.content + '\n';
      await store.writeFile(id, p, content);
      return { result: `Wrote ${p}.`, path: p, action: 'write', lines: content.split('\n').length - 1 };
    }
    case 'edit_file': {
      const p = writable(args.path);
      const before = await read(p);
      if (typeof args.find !== 'string' || !args.find) throw new ToolError('find is required.');
      if (typeof args.replace !== 'string') throw new ToolError('replace is required.');
      const at = before.indexOf(args.find);
      if (at < 0) throw new ToolError(`That text is not in ${p}. Read the file and copy the text exactly, or use write_file.`);
      if (before.indexOf(args.find, at + 1) >= 0) throw new ToolError(`That text occurs more than once in ${p}. Include more surrounding lines.`);
      const after = before.slice(0, at) + args.replace + before.slice(at + args.find.length);
      await store.writeFile(id, p, after);
      return { result: `Edited ${p}.`, path: p, action: 'edit', lines: args.replace.split('\n').length };
    }
    case 'delete_file': {
      const p = writable(args.path);
      await read(p);
      await store.deleteFile(id, p);
      return { result: `Deleted ${p}.`, path: p, action: 'delete' };
    }
    case 'read_file': {
      return { result: await read(safePath(args.path)) };
    }
    default:
      throw new ToolError(`There is no tool called ${name}.`);
  }
}
