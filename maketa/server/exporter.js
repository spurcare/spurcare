import fs from 'node:fs/promises';
import path from 'node:path';
import { createRequire } from 'node:module';
import { zipSync, strToU8 } from 'fflate';
import { LIBRARIES } from './builder.js';

const require = createRequire(import.meta.url);
const own = require('../package.json').dependencies;

export const slug = (name) =>
  name.normalize('NFKD').toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '').slice(0, 40) || 'my-app';

/** The project as an ordinary Vite app that no longer needs Maketa. */
export async function sourceZip(store, project) {
  const root = store.filesDir(project.id);
  const folder = slug(project.name);
  const files = {};
  for (const f of await store.listFiles(project.id)) files[f] = new Uint8Array(await fs.readFile(path.join(root, f)));
  const add = (name, text) => { files[name] = strToU8(text); };
  add('package.json', JSON.stringify({
    name: folder, private: true, version: '1.0.0', type: 'module',
    scripts: { dev: 'vite', build: 'vite build', preview: 'vite preview' },
    dependencies: Object.fromEntries(LIBRARIES.map((l) => [l, own[l]])),
    devDependencies: {
      '@tailwindcss/vite': own.tailwindcss, '@types/react': '^19', '@types/react-dom': '^19',
      '@vitejs/plugin-react': '^6', tailwindcss: own.tailwindcss, typescript: own.typescript, vite: '^8',
    },
  }, null, 2) + '\n');
  add('vite.config.ts', `import { fileURLToPath } from 'node:url';
import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';
import tailwindcss from '@tailwindcss/vite';

export default defineConfig({
  base: './',
  plugins: [react(), tailwindcss()],
  resolve: { alias: { '@': fileURLToPath(new URL('./src', import.meta.url)) } },
});
`);
  add('tsconfig.json', JSON.stringify({
    compilerOptions: {
      target: 'ES2022', lib: ['ES2022', 'DOM', 'DOM.Iterable'], module: 'ESNext', moduleResolution: 'bundler',
      jsx: 'react-jsx', strict: true, noEmit: true, skipLibCheck: true, types: ['vite/client'], paths: { '@/*': ['./src/*'] },
    },
    include: ['src'],
  }, null, 2) + '\n');
  add('.gitignore', 'node_modules/\ndist/\n');
  add('README.md', `# ${project.name}\n\nInstall [Node.js](https://nodejs.org), then in this folder:\n\n\`\`\`bash\nnpm install\n\`\`\`\n\n\`\`\`bash\nnpm run dev\n\`\`\`\n\n\`npm run build\` puts the finished site in \`dist/\`, ready for any web host.\n`);
  return zipSync(Object.fromEntries(Object.entries(files).map(([k, v]) => [`${folder}/${k}`, v])));
}

export const siteZip = (files) => zipSync(Object.fromEntries(Object.entries(files).map(([k, v]) => [k, new Uint8Array(v)])));
