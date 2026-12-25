import { useEffect, useRef, useState, type ReactNode } from 'react';
import { ArrowUp, ImagePlus, Square, X } from 'lucide-react';
import { readImage } from './api';

type Props = {
  label: string; placeholder: string; value: string; onChange: (v: string) => void;
  onSend: (text: string, images: string[]) => Promise<boolean>; busy?: boolean; onStop?: () => void;
  big?: boolean; tools?: ReactNode; chip?: ReactNode; sendLabel: string; autoFocus?: boolean;
};

export function Composer({ label, placeholder, value, onChange, onSend, busy, onStop, big, tools, chip, sendLabel, autoFocus }: Props) {
  const [images, setImages] = useState<string[]>([]);
  const [error, setError] = useState('');
  const [sending, setSending] = useState(false);
  const area = useRef<HTMLTextAreaElement>(null);
  const picker = useRef<HTMLInputElement>(null);

  useEffect(() => {
    const el = area.current!;
    el.style.height = 'auto';
    el.style.height = `${Math.min(el.scrollHeight, big ? 320 : 220)}px`;
  }, [value, big]);

  async function add(files: Iterable<File>) {
    setError('');
    try {
      const next = await Promise.all([...files].filter((f) => f.type.startsWith('image/')).map(readImage));
      setImages((old) => { if (old.length + next.length > 4) setError('Attach up to 4 pictures at a time.'); return [...old, ...next].slice(0, 4); });
    } catch (e) { setError((e as Error).message); }
  }
  async function send() {
    if (!value.trim() || busy || sending) return;
    setSending(true);
    if (await onSend(value.trim(), images)) { onChange(''); setImages([]); }
    setSending(false);
  }

  return (
    <form
      className={`composer ${big ? 'big' : ''}`}
      onSubmit={(e) => { e.preventDefault(); send(); }}
      onDragOver={(e) => e.preventDefault()}
      onDrop={(e) => { e.preventDefault(); add(e.dataTransfer.files); }}
    >
      {chip}
      <textarea
        ref={area} rows={big ? 3 : 2} aria-label={label} placeholder={placeholder} value={value} autoFocus={autoFocus}
        onChange={(e) => onChange(e.target.value)}
        onPaste={(e) => { if (e.clipboardData.files.length) { e.preventDefault(); add(e.clipboardData.files); } }}
        onKeyDown={(e) => { if (e.key === 'Enter' && !e.shiftKey && !e.nativeEvent.isComposing) { e.preventDefault(); send(); } }}
      />
      {images.length > 0 && (
        <ul className="attached">
          {images.map((src, i) => (
            <li key={i}><img src={src} alt={`Attached picture ${i + 1}`} />
              <button type="button" aria-label={`Remove picture ${i + 1}`} onClick={() => setImages(images.filter((_, n) => n !== i))}><X size={14} /></button></li>
          ))}
        </ul>
      )}
      {error && <p className="field-error" role="alert">{error}</p>}
      <div className="composer-bar">
        <input ref={picker} type="file" accept="image/png,image/jpeg,image/webp,image/gif" multiple hidden onChange={(e) => { add(e.target.files!); e.target.value = ''; }} />
        <button type="button" className="tool" onClick={() => picker.current!.click()}><ImagePlus size={18} /> Picture</button>
        {tools}
        {busy
          ? <button type="button" className="btn stop" onClick={onStop}><Square size={14} fill="currentColor" /> Stop</button>
          : <button className="btn primary" disabled={!value.trim() || sending}>{sendLabel} <ArrowUp size={17} /></button>}
      </div>
    </form>
  );
}
