export type FileItem = { key: string; path: string; action: 'write' | 'edit' | 'delete'; state: 'writing' | 'done' | 'failed'; lines: number };
export type Part = { type: 'text' | 'note'; text: string } | { type: 'files'; files: FileItem[] };
export type Pick = { loc: string; tag: string; text: string };
export type Message = {
  role: 'user' | 'assistant'; text: string; at: number; kind?: 'ask' | 'fix'; images?: string[]; pick?: Pick;
  parts?: Part[]; outcome?: 'built' | 'answered' | 'broken' | 'stopped' | 'error'; version?: number | null; cost?: number; ms?: number; error?: string; code?: string;
};
export type Project = {
  id: string; name: string; updatedAt: number; messages: Message[]; versions: { n: number; at: number; label: string }[]; current: number; cost: number;
  buildError: string | null; running: boolean; supabase: { url: string; ref: string } | null;
  published: { url: string; at: number; version: number } | null; migrations: { path: string; applied: boolean }[];
};
export type Summary = Pick2<Project, 'id' | 'name' | 'updatedAt' | 'current' | 'cost' | 'published'>;
type Pick2<T, K extends keyof T> = { [P in K]: T[P] };
export type Settings = { hasKey: boolean; keyEnd: string; model: string; effort: string; hasNetlify: boolean; hasSupabaseToken: boolean };
export type RunState = { status: string; phase: 'thinking' | 'writing' | 'building' | 'fixing' | 'waiting'; parts: Part[]; live: { path: string; code: string } | null; notes: string; cost: number; startedAt: number };
export type Ask = { text: string; images?: string[]; pick?: Pick | null; kind?: 'ask' | 'fix' };

export async function api<T = any>(method: string, path: string, body?: unknown): Promise<T> {
  let res: Response;
  try {
    res = await fetch('/api' + path, {
      method, headers: { 'x-maketa': '1', ...(body ? { 'content-type': 'application/json' } : {}) }, body: body ? JSON.stringify(body) : undefined,
    });
  } catch { throw new Error('Maketa has stopped. Start it again, then reload this page.'); }
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(data.error || 'Something went wrong. Try again.');
  return data;
}

// Safari does not resolve *.localhost everywhere, so it uses the path form.
const pathMode = /^((?!chrome|chromium|android|firefox).)*safari/i.test(navigator.userAgent);
export const previewUrl = (id: string, port: number) => (pathMode ? `http://localhost:${port}/p/${id}/` : `http://${id}.localhost:${port}/`);

export const money = (n: number) => (n === 0 ? '$0' : n < 0.01 ? `$${n.toFixed(4)}` : `$${n.toFixed(2)}`);
export function ago(t: number) {
  const s = (Date.now() - t) / 1000;
  const f = new Intl.RelativeTimeFormat('en', { numeric: 'auto' });
  if (s < 60) return 'just now';
  if (s < 3600) return f.format(-Math.round(s / 60), 'minute');
  if (s < 86400) return f.format(-Math.round(s / 3600), 'hour');
  return f.format(-Math.round(s / 86400), 'day');
}

/** Shrink a picture before sending it: large photos cost more and add nothing. */
export async function readImage(file: File): Promise<string> {
  if (!/^image\/(png|jpeg|webp|gif)$/.test(file.type)) throw new Error('Pictures must be PNG, JPEG, WebP or GIF.');
  const bitmap = await createImageBitmap(file).catch(() => { throw new Error(`${file.name} could not be read.`); });
  const scale = Math.min(1, 1600 / Math.max(bitmap.width, bitmap.height));
  if (scale === 1 && file.size < 1_500_000) {
    return new Promise((ok, no) => { const r = new FileReader(); r.onload = () => ok(r.result as string); r.onerror = no; r.readAsDataURL(file); });
  }
  const canvas = document.createElement('canvas');
  canvas.width = Math.round(bitmap.width * scale); canvas.height = Math.round(bitmap.height * scale);
  canvas.getContext('2d')!.drawImage(bitmap, 0, 0, canvas.width, canvas.height);
  return canvas.toDataURL(file.type === 'image/jpeg' ? 'image/jpeg' : 'image/webp', 0.86);
}
