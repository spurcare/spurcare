import { useEffect, useLayoutEffect, useRef, useState } from 'react';
import { ExternalLink, Monitor, RotateCw, Smartphone, Tablet } from 'lucide-react';
import { previewUrl, type Pick, type RunState } from './api';

export type Crash = { message: string; stack: string };
const SIZES = { phone: 390, tablet: 820, desktop: 1280 } as const;
type Size = keyof typeof SIZES;

type Props = {
  id: string; port: number; built: boolean; nonce: number; run: RunState | null; picking: boolean; crash: Crash | null;
  onPick: (p: Pick) => void; onPickCancel: () => void; onCrash: (c: Crash) => void; fix: (c: Crash) => void; dismiss: () => void;
};

export function Preview({ id, port, built, nonce, run, picking, crash, onPick, onPickCancel, onCrash, fix, dismiss }: Props) {
  const [size, setSize] = useState<Size>(() => (innerWidth <= 820 ? 'phone' : 'desktop'));
  const [reload, setReload] = useState(0);
  const [route, setRoute] = useState('');
  const [room, setRoom] = useState({ w: 0, h: 0 });
  const mat = useRef<HTMLDivElement>(null);
  const frame = useRef<HTMLIFrameElement>(null);
  const base = previewUrl(id, port);
  const hash = useRef('');

  useLayoutEffect(() => {
    if (!mat.current) return;
    const o = new ResizeObserver(([e]) => setRoom({ w: e.contentRect.width, h: e.contentRect.height }));
    o.observe(mat.current);
    return () => o.disconnect();
  }, [built]);

  useEffect(() => {
    const f = (e: MessageEvent) => {
      if (!frame.current || e.source !== frame.current.contentWindow || typeof e.data !== 'object') return;
      const d = e.data;
      if (d.maketa === 'error') onCrash({ message: String(d.message), stack: String(d.stack) });
      else if (d.maketa === 'picked') onPick({ loc: String(d.loc), tag: String(d.tag), text: String(d.text) });
      else if (d.maketa === 'pick-cancel') onPickCancel();
      else if (d.maketa === 'route') { hash.current = String(d.hash); setRoute(hash.current); }
    };
    addEventListener('message', f);
    return () => removeEventListener('message', f);
  }, [onCrash, onPick, onPickCancel]);

  const tellPick = () => frame.current?.contentWindow?.postMessage({ maketa: 'pick', on: picking }, '*');
  useEffect(tellPick, [picking]);
  useEffect(() => {
    if (!picking) return;
    const f = (e: KeyboardEvent) => e.key === 'Escape' && onPickCancel();
    addEventListener('keydown', f);
    return () => removeEventListener('keydown', f);
  }, [picking, onPickCancel]);

  if (!built) return <div className="mat drawing"><Drawing run={run} /></div>;

  const width = size === 'desktop' ? Math.max(SIZES.desktop, Math.round(room.w)) : SIZES[size];
  const scale = room.w ? Math.min(1, room.w / width) : 1;
  return (
    <div className="mat preview">
      <div className="preview-bar">
        <div className="seg" role="group" aria-label="Preview size">
          <button aria-pressed={size === 'phone'} aria-label="Phone" title="Phone" onClick={() => setSize('phone')}><Smartphone size={17} /></button>
          <button aria-pressed={size === 'tablet'} aria-label="Tablet" title="Tablet" onClick={() => setSize('tablet')}><Tablet size={17} /></button>
          <button aria-pressed={size === 'desktop'} aria-label="Desktop" title="Desktop" onClick={() => setSize('desktop')}><Monitor size={17} /></button>
        </div>
        <span className="route">{route.replace(/^#/, '') || '/'}</span>
        {run && <span className="updating">Shows your last version until this is done</span>}
        <button className="icon-btn" aria-label="Reload preview" title="Reload" onClick={() => { dismiss(); setReload((n) => n + 1); }}><RotateCw size={17} /></button>
        <a className="icon-btn" href={base + route} target="_blank" rel="noreferrer" aria-label="Open in a new tab" title="Open in a new tab"><ExternalLink size={17} /></a>
      </div>
      <div className="mat-room" ref={mat}>
        {room.w > 0 && (
          <div className="sheet" style={{ width: width * scale, height: '100%' }}>
            <Ruler width={width} scale={scale} />
            <div className="sheet-body">
              <iframe
                key={`${nonce}-${reload}`} ref={frame} title="Preview of your project" src={base + hash.current} onLoad={tellPick}
                sandbox="allow-scripts allow-same-origin allow-forms allow-modals allow-popups allow-popups-to-escape-sandbox allow-downloads"
                style={{ width, height: Math.max(0, room.h - 22) / scale, transform: `scale(${scale})` }}
              />
            </div>
          </div>
        )}
      </div>
      {crash && (
        <div className="crash" role="alert">
          <p><strong>The app stopped with an error.</strong> {crash.message.slice(0, 180)}</p>
          <button className="btn primary" disabled={!!run} onClick={() => fix(crash)}>Fix it</button>
          <button className="btn" onClick={dismiss}>Dismiss</button>
        </div>
      )}
    </div>
  );
}

/** The mat's ruler: the real width of the previewed screen, in pixels. */
function Ruler({ width, scale }: { width: number; scale: number }) {
  const step = scale < 0.45 ? 200 : 100;
  return (
    <svg className="ruler" width="100%" height="22" role="img" aria-label={`Preview is ${width} pixels wide`}>
      {Array.from({ length: Math.floor(width / 20) + 1 }, (_, i) => i * 20).map((x) => (
        <line key={x} x1={x * scale} x2={x * scale} y1={x % 100 === 0 ? 10 : 17} y2="22" />
      ))}
      {Array.from({ length: Math.floor((width - 90) / step) }, (_, i) => (i + 1) * step).map((x) => <text key={x} x={x * scale + 4} y="14">{x}</text>)}
      <text x={width * scale - 3} y="14" textAnchor="end" className="end">{width} px</text>
    </svg>
  );
}

function Drawing({ run }: { run: RunState | null }) {
  const box = useRef<HTMLPreElement>(null);
  useEffect(() => { if (box.current) box.current.scrollTop = box.current.scrollHeight; }, [run]);
  if (!run) return <p className="drawing-idle">Your project will appear here once the first version is built.</p>;
  const planning = run.phase === 'thinking' || run.phase === 'fixing';
  return (
    <div className="drawing-sheet">
      <p>{run.phase === 'building' ? 'Putting it together' : run.phase === 'waiting' ? 'The model is busy, trying again' : planning || !run.live ? 'Planning' : run.live.path}</p>
      <pre ref={box} aria-hidden="true" className={planning ? 'notes' : ''}>{planning ? run.notes : run.live?.code.slice(-4000)}</pre>
    </div>
  );
}
