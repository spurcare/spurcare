import { useCallback, useEffect, useRef, useState } from 'react';
import { ArrowLeft, Code, Database, Eye, History, MessageSquare, Settings2, Share } from 'lucide-react';
import { api, money, type Ask, type Pick, type Project, type RunState } from './api';
import type { AppState } from './main';
import { Chat } from './Chat';
import { Preview, type Crash } from './Preview';
import { CodeView } from './CodeView';
import { DataDialog, PublishDialog, RenameDialog, VersionsDialog } from './dialogs';

const MAX_AUTO_FIXES = 2;

export function Workspace({ id, state, openSettings, refresh }: { id: string; state: AppState; openSettings: () => void; refresh: () => void }) {
  const [project, setProject] = useState<Project | null>(null);
  const [run, setRun] = useState<RunState | null>(null);
  const [error, setError] = useState('');
  const [view, setView] = useState<'preview' | 'code'>('preview');
  const [side, setSide] = useState<'chat' | 'work'>('chat');
  const [dialog, setDialog] = useState<'versions' | 'data' | 'publish' | 'rename' | null>(null);
  const [picking, setPicking] = useState(false);
  const [pick, setPick] = useState<Pick | null>(null);
  const [crash, setCrash] = useState<Crash | null>(null);
  const [nonce, setNonce] = useState(0);
  const fresh = useRef(false); // a build just finished, so a crash now comes from it

  const load = useCallback(async () => {
    try { const p = await api<Project>('GET', `/projects/${id}`); setProject(p); return p; }
    catch (e) { setError((e as Error).message); return null; }
  }, [id]);

  useEffect(() => {
    load();
    const source = new EventSource(`/api/projects/${id}/events`);
    source.onmessage = async (e) => {
      const event = JSON.parse(e.data);
      if (event.type === 'state') setRun(event.state);
      else if (event.type === 'idle') { setRun(null); load(); }
      else if (event.type === 'finished') {
        const p = await load();
        setRun(null);
        if (p?.messages.at(-1)?.version) { fresh.current = true; setCrash(null); setNonce((n) => n + 1); }
      }
    };
    return () => source.close();
  }, [id, load]);

  useEffect(() => { document.title = project ? `${project.name} · Maketa` : 'Maketa'; return () => { document.title = 'Maketa'; }; }, [project]);

  const send = useCallback(async (ask: Ask) => {
    setError('');
    try { await api('POST', `/projects/${id}/messages`, ask); setPick(null); setPicking(false); fresh.current = false; await load(); return true; }
    catch (e) { setError((e as Error).message); return false; }
  }, [id, load]);

  const fixCrash = useCallback((c: Crash) => {
    setCrash(null);
    return send({ kind: 'fix', text: `The app crashes in the preview with this error:\n${c.message}\n${c.stack}\n\nFind the cause and fix it.` });
  }, [send]);

  const onCrash = useCallback((c: Crash) => {
    if (!project || run) return;
    let fixes = 0;
    for (const m of [...project.messages].reverse()) { if (m.role !== 'user') continue; if (m.kind === 'fix') fixes++; else break; }
    if (fresh.current && fixes < MAX_AUTO_FIXES) { fresh.current = false; fixCrash(c); } else setCrash((old) => old ?? c);
  }, [project, run, fixCrash]);

  async function restore(n: number) {
    const p = await api<Project>('POST', `/projects/${id}/restore`, { version: n });
    setProject(p); setCrash(null); fresh.current = false; setNonce((x) => x + 1);
  }

  if (!project) return <main className="mat blank">{error && <p role="alert">{error} <a href="#/">Back to your projects</a></p>}</main>;
  const waitingSteps = project.migrations.filter((m) => !m.applied).length;

  return (
    <main className={`work show-${side}`}>
      <header className="bar">
        <a className="icon-btn" href="#/" aria-label="All projects"><ArrowLeft size={19} /></a>
        <button className="name" onClick={() => setDialog('rename')} title="Rename">{project.name}</button>
        <div className="seg" role="group" aria-label="Show">
          <button aria-pressed={view === 'preview'} onClick={() => { setView('preview'); setSide('work'); }}><Eye size={16} /> Preview</button>
          <button aria-pressed={view === 'code'} onClick={() => { setView('code'); setSide('work'); }}><Code size={16} /> Code</button>
        </div>
        <span className="spent" title="What this project has cost on OpenRouter so far">{money(project.cost + (run?.cost ?? 0))} spent</span>
        <button className="tool" onClick={() => setDialog('versions')} disabled={!project.versions.length}><History size={17} /> <span>Versions</span></button>
        <button className="tool" onClick={() => setDialog('data')}><Database size={17} /> <span>{project.supabase ? 'Data' : 'Connect data'}</span>{project.supabase && waitingSteps > 0 && <b className="dot">{waitingSteps}</b>}</button>
        <button className="tool" onClick={openSettings} aria-label="Settings"><Settings2 size={17} /></button>
        <button className="btn primary" disabled={!project.current} onClick={() => setDialog('publish')}><Share size={16} /> Publish</button>
      </header>
      <Chat
        project={project} run={run} error={error} pick={pick} picking={picking} hasKey={state.settings.hasKey} openSettings={openSettings}
        canPick={project.current > 0 && view === 'preview'}
        setPicking={(v) => { setPicking(v); if (v) setSide('work'); }} clearPick={() => setPick(null)}
        send={send} stop={() => api('POST', `/projects/${id}/stop`).catch((e) => setError(e.message))} restore={(n) => restore(n).catch((e) => setError(e.message))}
        openData={() => setDialog('data')} waitingSteps={project.supabase ? waitingSteps : 0}
      />
      <section className="stage" aria-label={view === 'code' ? 'Code' : 'Preview'}>
        {view === 'code'
          ? <CodeView id={id} live={run?.live ?? null} stamp={`${project.updatedAt}-${nonce}`} />
          : (
            <Preview
              id={id} port={state.previewPort} built={project.current > 0} nonce={nonce} run={run} picking={picking} crash={crash}
              onPick={(p) => { setPick(p); setPicking(false); setSide('chat'); }} onPickCancel={() => setPicking(false)}
              onCrash={onCrash} fix={fixCrash} dismiss={() => setCrash(null)}
            />
          )}
      </section>
      <nav className="tabs" aria-label="Panels">
        <button aria-pressed={side === 'chat'} onClick={() => setSide('chat')}><MessageSquare size={18} /> Chat</button>
        <button aria-pressed={side === 'work'} onClick={() => setSide('work')}><Eye size={18} /> {view === 'code' ? 'Code' : 'Preview'}</button>
      </nav>
      {dialog === 'versions' && <VersionsDialog project={project} busy={!!run} restore={restore} close={() => setDialog(null)} />}
      {dialog === 'data' && <DataDialog project={project} settings={state.settings} setProject={setProject} refresh={refresh} close={() => setDialog(null)} />}
      {dialog === 'publish' && <PublishDialog project={project} settings={state.settings} busy={!!run} setProject={setProject} refresh={refresh} close={() => setDialog(null)} />}
      {dialog === 'rename' && <RenameDialog project={project} close={() => setDialog(null)} done={load} />}
    </main>
  );
}
