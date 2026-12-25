import { useState } from 'react';
import { Ellipsis, Settings2 } from 'lucide-react';
import { ago, api, previewUrl, type Summary } from './api';
import type { AppState } from './main';
import { Composer } from './Composer';
import { ConfirmDialog, RenameDialog } from './dialogs';

const IDEAS: [string, string][] = [
  ['A barber’s booking page', 'A website for a small neighbourhood barbershop: services with prices, opening hours, how to find us, and a page where people pick a service, a day and a free time to request a booking.'],
  ['A workout log', 'An app to log my gym workouts. I pick exercises, enter sets, reps and weight, see my last session for each exercise while I train, and get a chart of my progress.'],
  ['A wedding invitation', 'A one-page wedding invitation with our names, the date with a countdown, the plan for the day, directions, and a form where guests say if they are coming and what they eat.'],
  ['A stock list for a shop', 'A tool to track stock in a small shop: products with photo, price and quantity, quick plus and minus buttons, a warning when something runs low, search, and a list of what to reorder.'],
];

export function Home({ state, openSettings, refresh }: { state: AppState; openSettings: () => void; refresh: () => void }) {
  const [text, setText] = useState('');
  const [error, setError] = useState('');
  async function create(text: string, images: string[]) {
    if (!state.settings.hasKey) { openSettings(); return false; }
    try {
      const { id } = await api<{ id: string }>('POST', '/projects', { text, images });
      location.hash = `#/${id}`;
      return true;
    } catch (e) { setError((e as Error).message); return false; }
  }
  return (
    <main className="mat home">
      <header className="home-top">
        <span className="wordmark"><img src="/assets/icon.svg" alt="" width="28" height="28" /> Maketa</span>
        <button className="btn on-mat" onClick={openSettings}><Settings2 size={17} /> Settings</button>
      </header>
      <section className="home-start">
        <h1>What are we making?</h1>
        <Composer
          big autoFocus label="Describe your idea" sendLabel="Build it" value={text} onChange={setText} onSend={create}
          placeholder="Describe a website or app: what it’s for, who uses it, and what they should be able to do."
        />
        {error && <p className="notice bad" role="alert">{error}</p>}
        {!state.settings.hasKey && <p className="notice">To start building, <button className="link" onClick={openSettings}>add your OpenRouter key</button>.</p>}
        <div className="ideas">
          <span>Or start from:</span>
          {IDEAS.map(([name, full]) => <button key={name} onClick={() => setText(full)}>{name}</button>)}
        </div>
      </section>
      {state.projects.length > 0 && (
        <section className="home-projects" aria-labelledby="yours">
          <h2 id="yours">Your projects</h2>
          <ul>{state.projects.map((p) => <Card key={p.id} project={p} port={state.previewPort} refresh={refresh} />)}</ul>
        </section>
      )}
    </main>
  );
}

function Card({ project: p, port, refresh }: { project: Summary; port: number; refresh: () => void }) {
  const [menu, setMenu] = useState(false);
  const [dialog, setDialog] = useState<'rename' | 'delete' | null>(null);
  return (
    <li className="card" onKeyDown={(e) => e.key === 'Escape' && setMenu(false)} onBlur={(e) => { if (!e.currentTarget.contains(e.relatedTarget)) setMenu(false); }}>
      <a href={`#/${p.id}`}>
        <span className="thumb">
          {p.current > 0
            ? <iframe src={previewUrl(p.id, port)} title="" tabIndex={-1} aria-hidden="true" loading="lazy" sandbox="allow-scripts allow-same-origin" {...{ inert: true }} />
            : <em>Not built yet</em>}
        </span>
        <strong>{p.name}</strong>
        <small>{p.published ? 'Published, ' : ''}changed {ago(p.updatedAt)}</small>
      </a>
      <button className="card-more" aria-label={`Options for ${p.name}`} aria-expanded={menu} onClick={() => setMenu(!menu)}><Ellipsis size={18} /></button>
      {menu && (
        <div className="menu">
          <button onClick={() => { setMenu(false); setDialog('rename'); }}>Rename</button>
          <button onClick={() => { setMenu(false); setDialog('delete'); }}>Delete</button>
        </div>
      )}
      {dialog === 'rename' && <RenameDialog project={p} close={() => setDialog(null)} done={refresh} />}
      {dialog === 'delete' && (
        <ConfirmDialog
          title={`Delete ${p.name}?`} action="Delete project" close={() => setDialog(null)}
          body={`This removes its files, chat and saved versions from this computer. It can’t be undone.${p.published ? ' The published site stays online until you remove it in Netlify.' : ''}`}
          run={async () => { await api('DELETE', `/projects/${p.id}`); refresh(); }}
        />
      )}
    </li>
  );
}
