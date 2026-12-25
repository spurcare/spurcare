const API = () => process.env.NETLIFY_API_URL || 'https://api.netlify.com/api/v1';

export class PublishError extends Error {}

async function call(token, pathname, init = {}) {
  let res;
  try {
    res = await fetch(`${API()}${pathname}`, { ...init, headers: { authorization: `Bearer ${token}`, ...init.headers }, signal: AbortSignal.timeout(120_000) });
  } catch { throw new PublishError("Maketa couldn't reach Netlify. Check your connection, then try again."); }
  if (res.status === 401) throw new PublishError('Netlify did not accept your token. Create a new one and save it here.');
  if (res.status === 404) return null;
  if (!res.ok) {
    const detail = (await res.text().catch(() => '')).slice(0, 200);
    throw new PublishError(`Netlify could not publish this (${res.status}). ${detail}`.trim());
  }
  return res.json();
}

/** Upload a finished site. Reuses the same address when the project was published before. */
export async function publishToNetlify({ token, zip, siteId, pollMs = 1500 }) {
  const upload = { method: 'POST', headers: { 'content-type': 'application/zip' }, body: zip };
  let site = siteId ? await call(token, `/sites/${siteId}`) : null;
  site ??= await call(token, '/sites', { method: 'POST', headers: { 'content-type': 'application/json' }, body: '{}' });
  if (!site?.id) throw new PublishError('Netlify did not create the site. Try again.');
  let deploy = await call(token, `/sites/${site.id}/deploys`, upload);
  for (let i = 0; deploy && deploy.state !== 'ready' && i < 60; i++) {
    if (deploy.state === 'error') throw new PublishError(`Netlify could not publish this. ${deploy.error_message ?? ''}`.trim());
    await new Promise((r) => setTimeout(r, pollMs));
    deploy = await call(token, `/deploys/${deploy.id}`);
  }
  if (deploy?.state !== 'ready') throw new PublishError('Netlify is still working on it. Check your Netlify account in a few minutes.');
  return { siteId: site.id, url: site.ssl_url || site.url };
}
