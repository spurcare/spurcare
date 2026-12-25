const API = () => process.env.SUPABASE_API_URL || 'https://api.supabase.com';

export class DataError extends Error {}

/** Check the two public values an app needs. Secret keys are refused: they would be visible to every visitor. */
export function checkConnection({ url, key }) {
  const m = /^https:\/\/([a-z0-9]{10,40})\.supabase\.co\/?$/.exec(String(url ?? '').trim());
  if (!m) throw new DataError('That is not a Supabase project URL. It looks like https://abcdefghijkl.supabase.co');
  key = String(key ?? '').trim();
  const secret = 'That is a secret key, which anyone visiting your app could read. Use the publishable (or "anon") key instead.';
  if (key.startsWith('sb_secret_')) throw new DataError(secret);
  if (key.startsWith('sb_publishable_')) return { url: `https://${m[1]}.supabase.co`, ref: m[1], key };
  try {
    const role = JSON.parse(Buffer.from(key.split('.')[1], 'base64url').toString()).role;
    if (role === 'anon') return { url: `https://${m[1]}.supabase.co`, ref: m[1], key };
    if (role) throw new DataError(secret);
  } catch (e) { if (e instanceof DataError) throw e; }
  throw new DataError('That key was not recognised. Copy the publishable key from your Supabase project under Settings, API Keys.');
}

export const clientFile = ({ url, key }) => `// Written by Maketa. The publishable key is meant to be public: row level security protects the data.
import { createClient } from '@supabase/supabase-js';

export const supabase = createClient(${JSON.stringify(url)}, ${JSON.stringify(key)});
`;

/** Run one SQL file on the owner's database. Only called when they press Run. */
export async function runSql({ token, ref, sql }) {
  let res;
  try {
    res = await fetch(`${API()}/v1/projects/${ref}/database/query`, {
      method: 'POST', headers: { authorization: `Bearer ${token}`, 'content-type': 'application/json' },
      body: JSON.stringify({ query: `begin;\n${sql}\n;commit;` }), signal: AbortSignal.timeout(60_000),
    });
  } catch { throw new DataError("Maketa couldn't reach Supabase. Check your connection, then try again."); }
  if (res.ok) return;
  const body = await res.json().catch(() => ({}));
  if (res.status === 401 || res.status === 403) throw new DataError('Supabase did not accept your access token for this project.');
  throw new DataError(`The database refused this step: ${String(body.message ?? res.status).slice(0, 400)}`);
}
