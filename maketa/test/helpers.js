import fs from 'node:fs/promises';
import os from 'node:os';
import path from 'node:path';
import { Store } from '../server/store.js';

export async function tempStore(t) {
  const root = await fs.mkdtemp(path.join(os.tmpdir(), 'maketa-test-'));
  t.after(() => fs.rm(root, { recursive: true, force: true }));
  return new Store(root);
}
