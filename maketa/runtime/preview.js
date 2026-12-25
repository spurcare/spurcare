// Runs inside a preview, before the app: reports crashes to Maketa and handles "click to change".
(() => {
  if (window.parent === window) return;
  const tell = (type, data) => window.parent.postMessage({ maketa: type, ...data }, '*');
  let reported = 0;
  const fail = (message, stack) => {
    if (reported++ < 3) tell('error', { message: String(message).slice(0, 600), stack: String(stack ?? '').split('\n').slice(0, 5).join('\n').slice(0, 800) });
  };
  const empty = () => { const r = document.getElementById('root'); return !r || (!r.childElementCount && !r.textContent.trim()); };

  addEventListener('error', (e) => {
    if (e.message && !/ResizeObserver loop/.test(e.message)) setTimeout(() => fail(e.message, e.error?.stack), 50);
  });
  addEventListener('unhandledrejection', (e) => {
    const m = e.reason?.message ?? e.reason;
    // Network trouble is not a bug in the app's code.
    if (!/fetch|network|abort/i.test(String(m))) fail(m, e.reason?.stack);
  });
  addEventListener('load', () => setTimeout(() => {
    if (!empty()) tell('ready', {});
    else if (!reported) setTimeout(() => (empty() ? fail('The page is blank: nothing was drawn.') : tell('ready', {})), 2500);
  }, 150));
  const route = () => tell('route', { hash: location.hash });
  addEventListener('hashchange', route);
  const push = history.pushState;
  history.pushState = function (...a) { push.apply(this, a); route(); };
  addEventListener('popstate', route);

  // --- picking an element ---
  let on = false;
  let box, tag;
  const target = (e) => (e.target instanceof Element ? e.target.closest('[data-mk]') : null);
  const hide = () => { if (box) box.style.display = 'none'; };
  const move = (e) => {
    const el = target(e);
    if (!el) return hide();
    if (!box) {
      box = document.createElement('div');
      box.style.cssText = 'position:fixed;z-index:2147483647;pointer-events:none;border:2px solid #e2482d;background:rgb(226 72 45/.1);';
      tag = document.createElement('div');
      tag.style.cssText = 'position:absolute;left:-2px;font:600 12px/1 system-ui,sans-serif;color:#fff;background:#c2371f;padding:4px 6px;white-space:nowrap';
      box.append(tag);
      document.documentElement.append(box);
    }
    const r = el.getBoundingClientRect();
    Object.assign(box.style, { display: 'block', left: `${r.left}px`, top: `${r.top}px`, width: `${r.width}px`, height: `${r.height}px` });
    tag.textContent = el.tagName.toLowerCase();
    tag.style.top = r.top > 24 ? '-22px' : '0';
  };
  const stop = (e) => { e.preventDefault(); e.stopImmediatePropagation(); };
  const pick = (e) => {
    stop(e);
    const el = target(e);
    if (!el) return;
    tell('picked', { loc: el.dataset.mk, tag: el.tagName.toLowerCase(), text: (el.innerText || el.getAttribute('aria-label') || '').trim().replace(/\s+/g, ' ').slice(0, 80) });
  };
  const key = (e) => { if (e.key === 'Escape') { stop(e); tell('pick-cancel', {}); } };
  const set = (v) => {
    if (v === on) return;
    on = v;
    const f = on ? addEventListener : removeEventListener;
    f('pointermove', move, true); f('click', pick, true); f('keydown', key, true);
    for (const t of ['pointerdown', 'mousedown', 'pointerup', 'mouseup', 'submit']) f(t, stop, true);
    document.documentElement.style.cursor = on ? 'crosshair' : '';
    if (!on) hide();
  };
  addEventListener('message', (e) => { if (e.source === window.parent && e.data?.maketa === 'pick') set(Boolean(e.data.on)); });
})();
