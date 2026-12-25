import { useCallback, useEffect, useState } from 'react';
import { createRoot } from 'react-dom/client';
import '@fontsource-variable/commissioner';
import '@fontsource-variable/jetbrains-mono';
import './styles.css';
import { api, type Settings, type Summary } from './api';
import { Home } from './Home';
import { Workspace } from './Workspace';
import { SettingsDialog } from './dialogs';

export type AppState = { projects: Summary[]; settings: Settings; previewPort: number };

function App() {
  const [hash, setHash] = useState(location.hash);
  const [state, setState] = useState<AppState | null>(null);
  const [failed, setFailed] = useState('');
  const [settingsOpen, setSettingsOpen] = useState(false);
  const refresh = useCallback(() => api<AppState>('GET', '/state').then((s) => { setState(s); setFailed(''); }, (e) => setFailed(e.message)), []);

  useEffect(() => {
    const f = () => setHash(location.hash);
    addEventListener('hashchange', f);
    return () => removeEventListener('hashchange', f);
  }, []);
  const id = /^#\/(p[a-z0-9]{9})$/.exec(hash)?.[1];
  useEffect(() => { refresh(); }, [refresh, id]);

  if (!state) return <main className="mat blank">{failed && <p role="alert">{failed} <button className="btn" onClick={refresh}>Try again</button></p>}</main>;
  return (
    <>
      {id
        ? <Workspace key={id} id={id} state={state} openSettings={() => setSettingsOpen(true)} refresh={refresh} />
        : <Home state={state} openSettings={() => setSettingsOpen(true)} refresh={refresh} />}
      {settingsOpen && <SettingsDialog settings={state.settings} close={() => setSettingsOpen(false)} saved={(settings) => setState((s) => s && { ...s, settings })} />}
    </>
  );
}

createRoot(document.getElementById('root')!).render(<App />);
