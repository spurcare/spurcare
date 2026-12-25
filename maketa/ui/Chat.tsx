import { useEffect, useRef, useState } from 'react';
import { Check, Crosshair, FilePen, Trash2, X } from 'lucide-react';
import { money, type Ask, type FileItem, type Message, type Part, type Pick, type Project, type RunState } from './api';
import { Composer } from './Composer';

const PHASE = { thinking: 'Working out how to build it', writing: 'Writing', building: 'Putting it together', fixing: 'Fixing an error it found', waiting: 'The model is busy, trying again' };

type Props = {
  project: Project; run: RunState | null; error: string; pick: Pick | null; picking: boolean; canPick: boolean; hasKey: boolean; waitingSteps: number;
  setPicking: (v: boolean) => void; clearPick: () => void; send: (a: Ask) => Promise<boolean>; stop: () => void; restore: (n: number) => void; openSettings: () => void; openData: () => void;
};

export function Chat({ project, run, error, pick, picking, canPick, hasKey, waitingSteps, setPicking, clearPick, send, stop, restore, openSettings, openData }: Props) {
  const [text, setText] = useState('');
  const list = useRef<HTMLDivElement>(null);
  const stick = useRef(true);
  useEffect(() => { if (stick.current && list.current) list.current.scrollTop = list.current.scrollHeight; }, [project, run]);
  const last = project.messages.at(-1);
  const lastAsk = [...project.messages].reverse().find((m) => m.role === 'user');
  // Maketa was closed in the middle of a request, so it never got an answer.
  const interrupted = !run && !project.running && last?.role === 'user';
  const retry = () => lastAsk && send({ text: lastAsk.text, pick: lastAsk.pick, kind: lastAsk.kind });

  return (
    <section className="chat" aria-label="Chat">
      <div className="log" ref={list} onScroll={(e) => { const t = e.currentTarget; stick.current = t.scrollHeight - t.scrollTop - t.clientHeight < 60; }}>
        {project.messages.map((m, i) => (
          <Bubble key={i} m={m} project={project} last={i === project.messages.length - 1 && !run} retry={retry} restore={restore} openSettings={openSettings} hasKey={hasKey} />
        ))}
        {run && (
          <article className="reply">
            <Parts parts={run.parts} />
            <p className="phase" role="status"><i aria-hidden="true" /> {run.phase === 'thinking' && run.parts.some((p) => p.type === 'files') ? 'Working out the next part' : PHASE[run.phase]}{run.phase === 'writing' && run.live ? ` ${short(run.live.path)}` : ''}</p>
          </article>
        )}
        {interrupted && <div className="notice">This request was interrupted. <button className="link" onClick={retry}>Try again</button></div>}
        {!run && waitingSteps > 0 && <div className="notice">Your database needs {waitingSteps === 1 ? 'one new step' : `${waitingSteps} new steps`} before the app can save data. <button className="link" onClick={openData}>Open data</button></div>}
      </div>
      <div className="chat-foot">
        {error && <p className="notice bad" role="alert">{error}</p>}
        <Composer
          label="Ask for a change" placeholder={project.current ? 'Ask for a change…' : 'Describe what you want…'} sendLabel="Send"
          value={text} onChange={setText} busy={!!run} onStop={stop}
          onSend={(t, images) => send({ text: t, images, pick })}
          chip={pick && (
            <div className="picked"><Crosshair size={15} aria-hidden="true" /> <span>{pick.text ? `“${pick.text}”` : `<${pick.tag}>`}</span>
              <button type="button" aria-label="Forget this selection" onClick={clearPick}><X size={15} /></button></div>
          )}
          tools={canPick && <button type="button" className="tool" aria-pressed={picking} disabled={!!run} onClick={() => setPicking(!picking)}><Crosshair size={18} /> {picking ? 'Click something' : 'Point'}</button>}
        />
      </div>
    </section>
  );
}

/** One row per file, however many times it was edited. */
function perFile(files: FileItem[]) {
  const rows = new Map<string, FileItem>();
  for (const f of files) {
    const old = rows.get(f.path);
    const lines = f.action === 'write' ? f.lines : old?.lines ?? 0;
    rows.set(f.path, { ...f, key: f.path, lines, action: old?.action === 'write' && f.action === 'edit' ? 'write' : f.action });
  }
  return [...rows.values()];
}
const short = (p: string) => p.replace(/^src\//, '');
const paragraphs = (t: string) => t.trim().split(/\n{2,}/).map((p, i) => <p key={i}>{p.split(/(\*\*[^*]+\*\*|`[^`]+`)/).map((s, n) => (s.startsWith('**') ? <strong key={n}>{s.slice(2, -2)}</strong> : s.startsWith('`') && s.length > 2 ? <code key={n}>{s.slice(1, -1)}</code> : s))}</p>);

function Parts({ parts, done }: { parts: Part[]; done?: boolean }) {
  return parts.map((p, i) => {
    if (p.type === 'text') return <div key={i} className="says">{paragraphs(p.text)}</div>;
    if (p.type === 'note') return <p key={i} className="aside">{p.text}</p>;
    const rows = perFile(p.files);
    const list = (
      <ul className="files">
        {rows.map((f) => (
          <li key={f.key} className={f.state}>
            {f.state === 'done' ? (f.action === 'delete' ? <Trash2 size={14} /> : f.action === 'edit' ? <FilePen size={14} /> : <Check size={14} />) : f.state === 'failed' ? <X size={14} /> : <i aria-hidden="true" />}
            <span>{short(f.path)}</span>
            {f.action !== 'delete' && f.lines > 0 && <small>{f.lines} {f.lines === 1 ? 'line' : 'lines'}</small>}
          </li>
        ))}
      </ul>
    );
    return done ? <details key={i}><summary>{rows.length === 1 ? 'Changed 1 file' : `Changed ${rows.length} files`}</summary>{list}</details> : <div key={i}>{list}</div>;
  });
}

function Bubble({ m, project, last, retry, restore, openSettings, hasKey }: { m: Message; project: Project; last: boolean; retry: () => void; restore: (n: number) => void; openSettings: () => void; hasKey: boolean }) {
  if (m.role === 'user') {
    if (m.kind === 'fix') return <p className="aside">Fixing a crash in the preview: {m.text.split('\n')[1]?.slice(0, 140)}</p>;
    return (
      <article className="ask">
        {m.pick && <span className="about"><Crosshair size={13} aria-hidden="true" /> {m.pick.text || m.pick.tag}</span>}
        <p>{m.text}</p>
        {m.images && <small>{m.images.length === 1 ? '1 picture attached' : `${m.images.length} pictures attached`}</small>}
      </article>
    );
  }
  return (
    <article className="reply">
      <Parts parts={m.parts ?? []} done />
      {m.outcome === 'stopped' && <p className="aside">You stopped this.{m.version ? ' What was finished is in the preview.' : ''}</p>}
      {m.outcome === 'error' && (
        <div className="notice bad">{m.error} {last && (m.code === 'key' && !hasKey ? <button className="link" onClick={openSettings}>Open Settings</button> : <button className="link" onClick={retry}>Try again</button>)}</div>
      )}
      {m.outcome === 'broken' && last && (
        <div className="notice bad">
          These changes don’t work yet{project.current ? ', so the preview still shows your last working version' : ''}.{' '}
          <button className="link" onClick={retry}>Try again</button>
          {project.current > 0 && <> or <button className="link" onClick={() => restore(project.current)}>discard them</button></>}
        </div>
      )}
      <footer>
        {m.version && <span>Version {m.version}{m.version === project.current ? ', showing now' : ''}</span>}
        {!!m.ms && <span>{Math.max(1, Math.round(m.ms / 1000))} s</span>}
        {!!m.cost && <span>{money(m.cost)}</span>}
      </footer>
    </article>
  );
}
