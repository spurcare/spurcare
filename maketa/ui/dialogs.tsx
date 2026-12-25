import { useEffect, useRef, useState, type ReactNode } from 'react';
import { X } from 'lucide-react';
import { ago, api, money, type Project, type Settings } from './api';

function Dialog({ title, close, children }: { title: string; close: () => void; children: ReactNode }) {
  const ref = useRef<HTMLDialogElement>(null);
  useEffect(() => { ref.current!.showModal(); }, []);
  return (
    <dialog ref={ref} aria-label={title} onClose={close} onClick={(e) => { if (e.target === ref.current) ref.current!.close(); }}>
      <div className="dialog">
        <header><h2>{title}</h2><button className="icon-btn" aria-label="Close" onClick={() => ref.current!.close()}><X size={19} /></button></header>
        {children}
      </div>
    </dialog>
  );
}

/** Runs one action at a time, showing its error in place. */
function useAction() {
  const [busy, setBusy] = useState('');
  const [error, setError] = useState('');
  const act = async (name: string, fn: () => Promise<unknown>) => {
    setBusy(name); setError('');
    try { await fn(); return true; } catch (e) { setError((e as Error).message); return false; } finally { setBusy(''); }
  };
  return { busy, act, message: error && <p className="notice bad" role="alert">{error}</p> };
}

const Out = ({ href, children }: { href: string; children: ReactNode }) => <a href={href} target="_blank" rel="noreferrer">{children}</a>;

const MODELS: [string, string][] = [
  ['deepseek/deepseek-v4.1-flash-1214', 'DeepSeek V4.1 Flash, December update (recommended)'],
  ['deepseek/deepseek-v4.1-flash-1017', 'DeepSeek V4.1 Flash, October update'],
  ['deepseek/deepseek-v4.1-flash', 'DeepSeek V4.1 Flash, first release'],
];

export function SettingsDialog({ settings, close, saved }: { settings: Settings; close: () => void; saved: (s: Settings) => void }) {
  const [key, setKey] = useState('');
  const [model, setModel] = useState(settings.model);
  const [other, setOther] = useState(!MODELS.some(([m]) => m === settings.model));
  const [effort, setEffort] = useState(settings.effort);
  const [credit, setCredit] = useState<{ remaining: number | null; used: number } | null>(null);
  const [note, setNote] = useState('');
  const { busy, act, message } = useAction();
  useEffect(() => { if (settings.hasKey) api('GET', '/credit').then(setCredit, (e) => setNote(e.message)); }, [settings.hasKey]);
  const save = (patch: object, done?: () => void) => act('save', async () => { const r = await api('PUT', '/settings', patch); saved(r.settings); if (r.key) setCredit(r.key); done?.(); });
  return (
    <Dialog title="Settings" close={close}>
      <form onSubmit={(e) => { e.preventDefault(); save({ ...(key ? { apiKey: key } : {}), model, effort }, close); }}>
        <label>OpenRouter API key
          <input type="password" autoComplete="off" value={key} onChange={(e) => setKey(e.target.value)} placeholder={settings.hasKey ? `Saved${settings.keyEnd ? `, ends in ${settings.keyEnd}` : ''}` : 'sk-or-…'} />
        </label>
        <p className="hint">{settings.hasKey
          ? note || (credit ? (credit.remaining === null ? `Working. ${money(credit.used)} used so far.` : `Working. ${money(credit.remaining)} left on this key.`) : 'Checking…')
          : <>Get one at <Out href="https://openrouter.ai/keys">openrouter.ai/keys</Out>. It is saved on this computer and sent only to OpenRouter.</>}</p>
        <label>Model
          <select value={other ? 'other' : model} onChange={(e) => { const o = e.target.value === 'other'; setOther(o); if (!o) setModel(e.target.value); }}>
            {MODELS.map(([id, name]) => <option key={id} value={id}>{name}</option>)}
            <option value="other">Another OpenRouter model</option>
          </select>
        </label>
        {other && <label>Model name on OpenRouter<input value={model} onChange={(e) => setModel(e.target.value)} placeholder="maker/model" required /></label>}
        <fieldset><legend>Thinking before it builds</legend>
          <label className="radio"><input type="radio" name="effort" checked={effort === 'low'} onChange={() => setEffort('low')} /> Quick</label>
          <label className="radio"><input type="radio" name="effort" checked={effort === 'high'} onChange={() => setEffort('high')} /> Careful</label>
        </fieldset>
        {(settings.hasNetlify || settings.hasSupabaseToken) && (
          <div className="saved-tokens">
            {settings.hasNetlify && <p>Netlify token saved. <button type="button" className="link" onClick={() => save({ netlifyToken: null })}>Remove</button></p>}
            {settings.hasSupabaseToken && <p>Supabase token saved. <button type="button" className="link" onClick={() => save({ supabaseToken: null })}>Remove</button></p>}
          </div>
        )}
        {message}
        <footer><button className="btn primary" disabled={!!busy}>{busy ? 'Checking…' : 'Save'}</button></footer>
      </form>
    </Dialog>
  );
}

export function RenameDialog({ project, close, done }: { project: { id: string; name: string }; close: () => void; done: () => void }) {
  const [name, setName] = useState(project.name);
  const { busy, act, message } = useAction();
  return (
    <Dialog title="Rename project" close={close}>
      <form onSubmit={async (e) => { e.preventDefault(); if (await act('save', () => api('PATCH', `/projects/${project.id}`, { name }))) { done(); close(); } }}>
        <label>Name<input value={name} maxLength={60} onChange={(e) => setName(e.target.value)} autoFocus required /></label>
        {message}
        <footer><button className="btn primary" disabled={!!busy || !name.trim()}>Rename</button></footer>
      </form>
    </Dialog>
  );
}

export function ConfirmDialog({ title, body, action, run, close }: { title: string; body: string; action: string; run: () => Promise<void>; close: () => void }) {
  const { busy, act, message } = useAction();
  return (
    <Dialog title={title} close={close}>
      <p>{body}</p>
      {message}
      <footer><button className="btn" onClick={close}>Keep it</button><button className="btn danger" disabled={!!busy} onClick={async () => { if (await act('run', run)) close(); }}>{action}</button></footer>
    </Dialog>
  );
}

export function VersionsDialog({ project, busy, restore, close }: { project: Project; busy: boolean; restore: (n: number) => Promise<void>; close: () => void }) {
  const { busy: acting, act, message } = useAction();
  return (
    <Dialog title="Versions" close={close}>
      <p className="hint">Every version that worked is kept. Going back never deletes the newer ones.</p>
      {message}
      <ol className="versions">
        {[...project.versions].reverse().map((v) => (
          <li key={v.n}>
            <div><strong>Version {v.n}</strong> <small>{ago(v.at)}</small><p>{v.label}</p></div>
            {v.n === project.current ? <span className="now">Showing now</span>
              : <button className="btn" disabled={busy || !!acting} onClick={async () => { if (await act(String(v.n), () => restore(v.n))) close(); }}>Go back to this</button>}
          </li>
        ))}
      </ol>
    </Dialog>
  );
}

type Shared = { project: Project; settings: Settings; setProject: (p: Project) => void; refresh: () => void; close: () => void };

export function PublishDialog({ project, settings, busy: running, setProject, refresh, close }: Shared & { busy: boolean }) {
  const [token, setToken] = useState('');
  const { busy, act, message } = useAction();
  const live = project.published;
  const publish = () => act('publish', async () => {
    if (token) { await api('PUT', '/settings', { netlifyToken: token }); setToken(''); refresh(); }
    setProject(await api('POST', `/projects/${project.id}/publish`));
  });
  return (
    <Dialog title="Publish" close={close}>
      {live && (
        <p className="live">Live at <Out href={live.url}>{live.url.replace('https://', '')}</Out><br />
          <small>{live.version === project.current ? `Published ${ago(live.at)}.` : `Shows version ${live.version}. You are on version ${project.current}.`}</small></p>
      )}
      <form onSubmit={(e) => { e.preventDefault(); publish(); }}>
        {!settings.hasNetlify && (
          <>
            <p>Maketa puts your site on a public web address through your own Netlify account.</p>
            <label>Netlify access token<input type="password" autoComplete="off" value={token} onChange={(e) => setToken(e.target.value)} required /></label>
            <p className="hint">In Netlify, open <Out href="https://app.netlify.com/user/applications#personal-access-tokens">Personal access tokens</Out> and create one. It is saved on this computer and sent only to Netlify.</p>
          </>
        )}
        {message}
        <button className="btn primary wide" disabled={!!busy || running}>{busy ? 'Publishing…' : live ? 'Publish this version' : 'Publish to a public address'}</button>
        <p className="hint">Anyone with the address can open it.</p>
      </form>
      <h3>Take it with you</h3>
      <ul className="takeaway">
        <li><a className="btn" href={`/api/projects/${project.id}/site.zip`} download>Download the site</a><span>Finished files for any web host.</span></li>
        <li><a className="btn" href={`/api/projects/${project.id}/source.zip`} download>Download the code</a><span>A standard Vite and React project that works without Maketa.</span></li>
      </ul>
    </Dialog>
  );
}

export function DataDialog({ project, settings, setProject, refresh, close }: Shared) {
  const [url, setUrl] = useState(project.supabase?.url ?? '');
  const [key, setKey] = useState('');
  const [token, setToken] = useState('');
  const [editing, setEditing] = useState(!project.supabase);
  const [copied, setCopied] = useState('');
  const { busy, act, message } = useAction();
  const base = `/projects/${project.id}`;
  const step = (path: string, markOnly = false) => act(path, async () => {
    if (!markOnly && token) { await api('PUT', '/settings', { supabaseToken: token }); setToken(''); refresh(); }
    setProject(await api('POST', `${base}/sql`, { path, markOnly }));
  });
  const copy = (path: string) => act('copy', async () => { const { files } = await api('GET', `${base}/files`); await navigator.clipboard.writeText(files[path]); setCopied(path); });
  const waiting = project.migrations.filter((m) => !m.applied);
  return (
    <Dialog title="Data and logins" close={close}>
      {editing ? (
        <form onSubmit={async (e) => { e.preventDefault(); if (await act('connect', async () => setProject(await api('PUT', `${base}/data`, { url, key })))) setEditing(false); }}>
          <p>Without this, an app saves data only in the browser it runs in. Connect a Supabase project to give it accounts and data shared between people.</p>
          <label>Project URL<input value={url} onChange={(e) => setUrl(e.target.value)} placeholder="https://abcdefghijkl.supabase.co" required /></label>
          <label>Publishable key<input value={key} onChange={(e) => setKey(e.target.value)} placeholder="sb_publishable_…" autoComplete="off" required /></label>
          <p className="hint">Both are in your <Out href="https://supabase.com/dashboard">Supabase project</Out> under Settings, API Keys. Never use the secret key here.</p>
          {message}
          <footer><button className="btn primary" disabled={!!busy}>{busy ? 'Connecting…' : 'Connect'}</button></footer>
        </form>
      ) : (
        <>
          <p>Connected to <strong>{project.supabase!.ref}</strong>. <button className="link" onClick={() => setEditing(true)}>Change</button></p>
          <h3>Database steps</h3>
          {!project.migrations.length && <p className="hint">None yet. Ask for logins or shared data in the chat, and the steps your database needs will appear here.</p>}
          {waiting.length > 0 && !settings.hasSupabaseToken && (
            <label>Supabase access token, to run steps from here
              <input type="password" autoComplete="off" value={token} onChange={(e) => setToken(e.target.value)} />
              <span className="hint">Create one under <Out href="https://supabase.com/dashboard/account/tokens">Access Tokens</Out>. Or copy each step, run it in Supabase’s SQL editor, then mark it done.</span>
            </label>
          )}
          {message}
          <ol className="steps">
            {project.migrations.map((m) => (
              <li key={m.path}><strong>{m.path.split('/').pop()}</strong>
                {m.applied ? <span className="now">Done</span> : (
                  <span className="step-actions">
                    <button className="btn primary" disabled={!!busy || waiting[0].path !== m.path || !(settings.hasSupabaseToken || token)} onClick={() => step(m.path)}>{busy === m.path ? 'Running…' : 'Run'}</button>
                    <button className="btn" onClick={() => copy(m.path)}>{copied === m.path ? 'Copied' : 'Copy'}</button>
                    <button className="link" onClick={() => step(m.path, true)}>Mark done</button>
                  </span>
                )}</li>
            ))}
          </ol>
          {waiting.length > 0 && <p className="hint">Run changes your real database. Steps run in order, and a step that fails changes nothing.</p>}
        </>
      )}
    </Dialog>
  );
}
