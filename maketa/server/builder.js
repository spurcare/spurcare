import fs from 'node:fs/promises';
import { existsSync, statSync, readFileSync } from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import { createRequire } from 'node:module';
import { fileURLToPath } from 'node:url';
import * as esbuild from 'esbuild';
import { compile } from 'tailwindcss';
import { Scanner } from '@tailwindcss/oxide';
import ts from 'typescript';

const HOME = fileURLToPath(new URL('../', import.meta.url));
const require = createRequire(import.meta.url);
const JSX_SHIM = path.join(HOME, 'runtime', 'jsx-dev-runtime.js');

/** Libraries generated apps may import. Exported projects list the same ones. */
export const LIBRARIES = [
  'react', 'react-dom', 'react-router', 'lucide-react', 'recharts', 'motion', 'date-fns',
  'clsx', 'tailwind-merge', 'zustand', '@supabase/supabase-js',
];

const EXT = ['', '.tsx', '.ts', '.jsx', '.js', '.json', '/index.tsx', '/index.ts', '/index.jsx', '/index.js'];
const packageName = (s) => s.split('/').slice(0, s.startsWith('@') ? 2 : 1).join('/');

function projectPlugin(root, css, preview) {
  const inside = (p) => p === root || p.startsWith(root + path.sep);
  return {
    name: 'maketa-project',
    setup(build) {
      build.onResolve({ filter: /.*/ }, (args) => {
        if (args.kind === 'entry-point' || !inside(args.importer)) return;
        const spec = args.path;
        if (/^(https?:|data:)/.test(spec)) return { external: true };
        if (/^(\.|\/|@\/)/.test(spec)) {
          const base = spec.startsWith('@/') ? path.join(root, 'src', spec.slice(2))
            : spec.startsWith('/') ? path.join(root, spec)
            : path.resolve(path.dirname(args.importer), spec);
          // Generated code must never pull a file from outside its own project into the bundle.
          if (!inside(base)) return { errors: [{ text: `"${spec}" is outside the project.` }] };
          const hit = EXT.map((e) => base + e).find((p) => existsSync(p) && statSync(p).isFile());
          if (hit) return { path: hit };
          const hint = spec === '@/lib/supabase' ? ' No Supabase project is connected yet, so save data in the browser instead.' : '';
          return { errors: [{ text: `Could not find "${spec}". Create that file or fix the import.${hint}` }] };
        }
        if (preview && spec === 'react/jsx-dev-runtime') return { path: JSX_SHIM };
        if (!LIBRARIES.includes(packageName(spec))) {
          return { errors: [{ text: `"${spec}" is not available. Use only: ${LIBRARIES.join(', ')}.` }] };
        }
        return { path: spec, namespace: 'maketa-lib', pluginData: null };
      });
      // Resolve libraries from Maketa's own node_modules, wherever the project lives.
      build.onLoad({ filter: /.*/, namespace: 'maketa-lib' }, (args) => ({
        contents: `export * from ${JSON.stringify(args.path)};\n` +
          (hasDefault(args.path) ? `export { default } from ${JSON.stringify(args.path)};\n` : ''),
        resolveDir: HOME, loader: 'js',
      }));
      build.onLoad({ filter: /\.css$/ }, (args) => {
        if (!inside(args.path)) return;
        if (!css.includes(args.path)) css.push(args.path);
        return { contents: '', loader: 'js' };
      });
    },
  };
}

const defaults = new Map();
function hasDefault(spec) {
  if (!defaults.has(spec)) defaults.set(spec, /^(react|react-dom|react-dom\/client|clsx)$/.test(spec));
  return defaults.get(spec);
}

function describe(messages) {
  return messages.slice(0, 12).map((m) => ({
    file: m.location?.file ?? null,
    line: m.location?.line ?? null,
    text: m.text + (m.location?.lineText ? `\n    ${m.location.lineText.trim().slice(0, 200)}` : ''),
  }));
}

async function buildCss(root, files) {
  const main = path.join(root, 'src/index.css');
  const ordered = [main, ...files.filter((f) => f !== main)];
  const source = ordered.filter(existsSync).map((f) => readFileSync(f, 'utf8')).join('\n');
  const compiler = await compile(source, {
    base: path.dirname(main),
    async loadStylesheet(id, base) {
      if (id === 'tailwindcss' || id.startsWith('tailwindcss/')) {
        const rest = id === 'tailwindcss' ? 'index' : id.slice('tailwindcss/'.length).replace(/\.css$/, '');
        const file = path.join(path.dirname(require.resolve('tailwindcss/package.json')), `${path.basename(rest)}.css`);
        return { path: file, base: path.dirname(file), content: await fs.readFile(file, 'utf8') };
      }
      const file = path.resolve(base, id);
      if (!file.startsWith(root + path.sep) || !existsSync(file)) throw new Error(`Could not find the stylesheet "${id}".`);
      return { path: file, base: path.dirname(file), content: await fs.readFile(file, 'utf8') };
    },
    async loadModule(id) { throw new Error(`Tailwind plugins such as "${id}" are not available. Write the styles in src/index.css.`); },
  });
  const scanner = new Scanner({
    sources: [
      { base: path.join(root, 'src'), pattern: '**/*', negated: false },
      { base: root, pattern: 'index.html', negated: false },
    ],
  });
  return compiler.build(scanner.scan());
}

// --- names that would crash at runtime --------------------------------------

const libs = new Map();
const CRASHES = new Set([2304, 2552, 18004]);
const OPTIONS = {
  target: ts.ScriptTarget.ESNext, module: ts.ModuleKind.ESNext, jsx: ts.JsxEmit.Preserve,
  lib: ['lib.esnext.d.ts', 'lib.dom.d.ts', 'lib.dom.iterable.d.ts'], types: [],
  noResolve: true, noEmit: true, strict: false, allowJs: true, skipLibCheck: true,
};

/** Find names used but never defined or imported, even on pages nobody has opened yet. */
export function findUndefinedNames(root, files) {
  const libDir = path.dirname(ts.getDefaultLibFilePath(OPTIONS));
  const host = ts.createCompilerHost(OPTIONS);
  const original = host.getSourceFile.bind(host);
  host.getSourceFile = (name, ...rest) => {
    if (!name.startsWith(libDir)) return original(name, ...rest);
    if (!libs.has(name)) libs.set(name, original(name, ...rest));
    return libs.get(name);
  };
  const names = files.filter((f) => /^src\/.*\.(tsx?|jsx?)$/.test(f)).map((f) => path.join(root, f));
  const program = ts.createProgram(names, OPTIONS, host);
  const errors = [];
  for (const name of names) {
    const source = program.getSourceFile(name);
    if (!source) continue;
    for (const d of program.getSemanticDiagnostics(source)) {
      if (!CRASHES.has(d.code) || inType(source, d.start)) continue;
      const { line } = source.getLineAndCharacterOfPosition(d.start);
      errors.push({
        file: path.relative(root, name).split(path.sep).join('/'), line: line + 1,
        text: `${ts.flattenDiagnosticMessageText(d.messageText, ' ')} It is used but never imported or defined.`,
      });
    }
  }
  return errors.slice(0, 12);
}

function inType(source, pos) {
  let node = source;
  for (;;) {
    const child = ts.forEachChild(node, (c) => (c.getStart(source) <= pos && pos < c.end ? c : undefined));
    if (!child) return false;
    if (ts.isTypeNode(child) || ts.isInterfaceDeclaration(child) || ts.isTypeAliasDeclaration(child)) {
      return !ts.isExpressionWithTypeArguments(child);
    }
    node = child;
  }
}

// --- build -------------------------------------------------------------------

const ENTRY = /<script\b[^>]*\bsrc=["']\/?(?:\.\/)?src\/main\.tsx["'][^>]*>\s*<\/script>/i;

/**
 * Bundle a project. mode "preview" keeps readable errors and marks elements with their source line;
 * "production" is minified for publishing.
 */
export async function buildProject(root, fileList, mode = 'preview') {
  root = await fs.realpath(root);
  const preview = mode === 'preview';
  const html = await fs.readFile(path.join(root, 'index.html'), 'utf8').catch(() => '');
  const fail = (errors) => ({ ok: false, errors });
  if (!/id=["']root["']/.test(html) || !ENTRY.test(html)) {
    return fail([{ file: 'index.html', line: null, text: 'index.html must keep <div id="root"></div> and <script type="module" src="/src/main.tsx"></script>.' }]);
  }

  const css = [];
  let js;
  try {
    const result = await esbuild.build({
      absWorkingDir: root,
      entryPoints: ['src/main.tsx'],
      bundle: true, write: false, format: 'iife', platform: 'browser', target: 'es2022',
      jsx: 'automatic', jsxDev: preview, minify: !preview, legalComments: 'none', logLevel: 'silent',
      tsconfigRaw: { compilerOptions: { jsx: 'react-jsx', target: 'es2022', useDefineForClassFields: true } },
      define: { 'process.env.NODE_ENV': JSON.stringify(preview ? 'development' : 'production'), 'import.meta.env': '{}' },
      loader: { '.svg': 'dataurl', '.png': 'dataurl', '.jpg': 'dataurl', '.jpeg': 'dataurl', '.webp': 'dataurl', '.gif': 'dataurl', '.woff2': 'dataurl' },
      plugins: [projectPlugin(root, css, preview)],
    });
    js = result.outputFiles[0].text;
  } catch (e) {
    if (!e.errors) throw e;
    return fail(describe(e.errors));
  }

  const missing = findUndefinedNames(root, fileList);
  if (missing.length) return fail(missing);

  let styles;
  try {
    styles = await buildCss(root, css);
    styles = (await esbuild.transform(styles, { loader: 'css', minify: !preview, target: ['chrome111', 'safari16.4', 'firefox128'], logLevel: 'silent' })).code;
  } catch (e) {
    return fail([{ file: 'src/index.css', line: null, text: e.message.split('\n').slice(0, 4).join('\n') }]);
  }
  return { ok: true, js, css: styles, html };
}

export function pageHtml(html, { head = '', script }) {
  return html.replace(ENTRY, () => script).replace(/<\/head>/i, () => `${head}\n  </head>`);
}

/** Files for a static host: index.html, hashed assets, and everything in public/. */
export async function buildSite(root, fileList) {
  const out = await buildProject(root, fileList, 'production');
  if (!out.ok) return out;
  const hash = (s) => crypto.createHash('sha256').update(s).digest('hex').slice(0, 10);
  const js = `assets/app-${hash(out.js)}.js`;
  const css = `assets/app-${hash(out.css)}.css`;
  const files = {
    'index.html': Buffer.from(pageHtml(out.html, {
      head: `    <link rel="stylesheet" href="./${css}" />`,
      script: `<script defer src="./${js}"></script>`,
    })),
    [js]: Buffer.from(out.js),
    [css]: Buffer.from(out.css),
  };
  for (const f of fileList) {
    if (f.startsWith('public/')) files[f.slice('public/'.length)] = await fs.readFile(path.join(root, f));
  }
  return { ok: true, files };
}
