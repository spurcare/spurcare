import { useEffect, useRef, useState } from 'react';
import { Copy } from 'lucide-react';
import { api } from './api';

export function CodeView({ id, live, stamp }: { id: string; live: { path: string; code: string } | null; stamp: string }) {
  const [files, setFiles] = useState<Record<string, string>>({});
  const [others, setOthers] = useState<string[]>([]);
  const [open, setOpen] = useState('src/App.tsx');
  const [error, setError] = useState('');
  const [copied, setCopied] = useState(false);
  const code = useRef<HTMLDivElement>(null);
  useEffect(() => {
    api<{ files: Record<string, string>; all: string[] }>('GET', `/projects/${id}/files`)
      .then((r) => { setFiles(r.files); setOthers(r.all.filter((f) => !(f in r.files))); setError(''); }, (e) => setError(e.message));
  }, [id, stamp, live?.path]);
  useEffect(() => { if (live && code.current) code.current.scrollTop = code.current.scrollHeight; }, [live]);

  const shown = live?.path ?? (open in files ? open : Object.keys(files)[0]);
  const text = live ? live.code : files[shown] ?? '';
  const names = [...new Set([...Object.keys(files), ...others, ...(live ? [live.path] : [])])].sort();
  const folderOf = (f: string) => f.split('/').slice(0, -1).join('/');
  const folders = [...new Set(names.map(folderOf))].sort().map((d) => [d, names.filter((f) => folderOf(f) === d)] as const);
  return (
    <div className="code">
      <nav aria-label="Files">
        {folders.map(([folder, list]) => (
          <section key={folder} aria-label={folder || 'Project'}>
            {folder && <h3>{folder}</h3>}
            {list.map((f) => (others.includes(f)
              ? <span key={f}>{f.split('/').pop()}</span>
              : <button key={f} aria-current={f === shown} onClick={() => setOpen(f)} disabled={!!live}>{f.split('/').pop()}</button>))}
          </section>
        ))}
      </nav>
      <div className="code-main">
        <header><strong>{shown}</strong>
          <button className="tool" onClick={async () => { await navigator.clipboard.writeText(text); setCopied(true); setTimeout(() => setCopied(false), 1500); }}><Copy size={16} /> {copied ? 'Copied' : 'Copy'}</button></header>
        {error && <p className="notice bad" role="alert">{error}</p>}
        <div className="code-body" ref={code} tabIndex={0} aria-label={`Contents of ${shown}`}>
          <pre aria-hidden="true" className="nums">{text.split('\n').map((_, i) => i + 1).join('\n')}</pre><pre>{text}</pre>
        </div>
      </div>
    </div>
  );
}
