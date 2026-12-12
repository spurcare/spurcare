/**
 * <s-reveal> — the GK motion engine. layout/theme.liquid renders it once.
 *
 * The head gate script adds `gk-motion` to <html> only when motion is allowed
 * (JS on, no reduced motion, no webdriver, not the editor, no ?motion=0) and
 * removes it after 3 s unless this module set window.GK_MOTION_READY. Every
 * hidden "before" state lives in CSS under html.gk-motion, so without this
 * module the page is complete and static.
 *
 * Attribute API (styles in config/styles.css, GK motion section):
 *   [data-reveal="up|fade|plate|card|line|rule"]  gets .is-in once in view.
 *   [data-reveal-group="<variant>"]  children without data-reveal inherit the
 *       variant and get --i (stagger order) per batch unless --i is set inline.
 *   style="--d: .35s"  extra delay before an entrance.
 *   Part 2 variants (CSS in the GK-HOME section): left, right (slide from the
 *       inline start / end), sign (clip wipe left to right), seam (1px line draws).
 *   [data-count="12"] inside a revealed element counts up from 0 (0.9 s).
 *   [data-parallax]  its <img> drifts up to 24px (desktop, fine pointer).
 *   [data-magnetic]  follows the pointer by 0.2x, max 6px (desktop).
 *   [data-gk-header]  gets .is-compact after 40px of scroll;
 *       [data-gk-progress] inside it is the reading-progress rule.
 *   [data-bag-cell] wraps the cart-count partial; [data-bag-count] bumps.
 *   dialog.gk-drawer / dialog.gk-sheet  get .is-opening for 1.2 s on open.
 *
 * Events: document `gk:intro-done` (also html.gk-intro-done and
 * window.GK_INTRO_DONE) fires when the preloader parts, or at
 * DOMContentLoaded when there is no preloader.
 */
window.GK_MOTION_READY = true;

const root = document.documentElement;
const motionOn = () => root.classList.contains('gk-motion');

class SReveal extends HTMLElement {
  #ac;
  #io;
  #observers = [];
  #introDone = false;

  connectedCallback() {
    this.#ac = new AbortController();
    const opts = { signal: this.#ac.signal, passive: true };
    this.#header(opts);
    this.#bag();
    this.#drawers();
    this.#sticky(opts);
    if (motionOn()) {
      this.#intro(opts);
      this.#desktop(opts);
    } else {
      root.classList.remove('gk-intro');
      this.#whenReady(() => this.#done());
    }
  }

  disconnectedCallback() {
    this.#ac?.abort();
    this.#io?.disconnect();
    for (const observer of this.#observers) observer.disconnect();
    this.#observers = [];
  }

  #whenReady(fn) {
    if (document.readyState === 'loading') {
      document.addEventListener('DOMContentLoaded', fn, { once: true, signal: this.#ac.signal });
    } else {
      fn();
    }
  }

  #observe(target, callback, options) {
    if (!target) return;
    const observer = new MutationObserver(callback);
    observer.observe(target, options);
    this.#observers.push(observer);
  }

  /* Preloader: the layer parts at 1.5 s (or on any click/key) and is gone by 3.5 s. */
  #intro(opts) {
    const pre = document.querySelector('[data-preloader]');
    if (!(pre && root.classList.contains('gk-intro'))) {
      root.classList.remove('gk-intro');
      pre?.remove();
      this.#whenReady(() => this.#done());
      return;
    }
    const now = performance.now();
    let parted = false;
    const remove = () => {
      pre.remove();
      root.classList.remove('gk-intro');
    };
    const part = () => {
      if (parted) return;
      parted = true;
      try {
        sessionStorage.setItem('gk-signed', '1');
      } catch {
        /* storage blocked: the intro simply shows again next time */
      }
      pre.classList.add('is-out');
      this.#done();
      setTimeout(remove, 900);
    };
    setTimeout(part, Math.max(0, 1500 - now));
    setTimeout(remove, Math.max(0, 3500 - now));
    for (const type of ['pointerdown', 'keydown']) {
      window.addEventListener(type, part, { ...opts, once: true });
    }
  }

  #done() {
    if (this.#introDone) return;
    this.#introDone = true;
    root.classList.add('gk-intro-done');
    window.GK_INTRO_DONE = true;
    if (motionOn()) this.#reveals();
    document.dispatchEvent(new CustomEvent('gk:intro-done'));
  }

  /* One observer for every [data-reveal], including nodes added later (partials). */
  #reveals() {
    const vh = () => (window.innerHeight > 0 ? window.innerHeight : 800);
    const show = (el) => {
      el.classList.add('is-in');
      this.#io.unobserve(el);
      this.#countUp(el);
    };
    this.#io = new IntersectionObserver((entries) => {
      let n = 0;
      for (const entry of entries) {
        if (!entry.isIntersecting) continue;
        if (entry.intersectionRatio < 0.12 && entry.intersectionRect.height < vh() * 0.15) continue;
        const el = entry.target;
        if (el.parentElement?.hasAttribute('data-reveal-group') && !el.style.getPropertyValue('--i')) {
          el.style.setProperty('--i', String(n++));
        }
        show(el);
      }
    }, { threshold: [0, 0.04, 0.12], rootMargin: '0px 0px -8% 0px' });

    const prepare = (scope) => {
      if (typeof scope?.querySelectorAll !== 'function') return;
      const groups = [...scope.querySelectorAll('[data-reveal-group]')];
      if (scope instanceof Element && scope.matches('[data-reveal-group]')) groups.push(scope);
      if (scope instanceof Element && scope.parentElement?.matches('[data-reveal-group]')) groups.push(scope.parentElement);
      for (const group of groups) {
        for (const child of group.children) {
          if (!child.hasAttribute('data-reveal')) child.setAttribute('data-reveal', group.dataset.revealGroup ? group.dataset.revealGroup : 'up');
        }
      }
      if (scope instanceof Element && scope.matches('[data-reveal]:not(.is-in)')) this.#io.observe(scope);
      for (const el of scope.querySelectorAll('[data-reveal]:not(.is-in)')) this.#io.observe(el);
    };
    prepare(document);

    this.#observe(document.body, (records) => {
      for (const record of records) for (const node of record.addedNodes) prepare(node);
    }, { childList: true, subtree: true });

    document.addEventListener('focusin', (event) => {
      let el = event.target instanceof Element ? event.target.closest('[data-reveal]') : null;
      while (el) {
        if (!el.classList.contains('is-in')) {
          el.style.transition = 'none';
          show(el);
        }
        el = el.parentElement?.closest('[data-reveal]');
      }
    }, { signal: this.#ac.signal });
  }

  /* Counters: [data-count] inside a revealed element count up from 0 once (§14). */
  #countUp(el) {
    const nodes = el.matches('[data-count]') ? [el] : [...el.querySelectorAll('[data-count]')];
    if (!nodes.length) return;
    const delay = (parseFloat(getComputedStyle(el).transitionDelay) || 0) * 1000;
    for (const node of nodes) {
      const to = Number(node.dataset.count);
      if (!(to > 0)) continue;
      node.textContent = '0';
      setTimeout(() => {
        const t0 = performance.now();
        const tick = (now) => {
          const t = Math.min(1, (now - t0) / 900);
          node.textContent = String(Math.round(to * (1 - Math.pow(1 - t, 3))));
          if (t < 1) requestAnimationFrame(tick);
        };
        requestAnimationFrame(tick);
      }, delay);
    }
  }

  /* Product page (part 3). [data-sticky-anchor] sits after the main ADD TO BAG: once it has
     scrolled above the viewport html[data-gk-sticky] shows the mobile add bar, which hides
     again while the footer is on screen. [data-sticky-info] is the desktop info column: when
     it is taller than the viewport its sticky top turns negative, so it scrolls with the page
     until its end is in view, then holds. Both run whatever the motion gate says. */
  #sticky(opts) {
    const anchor = document.querySelector('[data-sticky-anchor]');
    if (anchor && 'IntersectionObserver' in window) {
      const footer = document.querySelector('footer');
      let past = false;
      let atFooter = false;
      const io = new IntersectionObserver((entries) => {
        for (const entry of entries) {
          if (entry.target === anchor) {
            past = !entry.isIntersecting && entry.boundingClientRect.top < 0;
          } else {
            atFooter = entry.isIntersecting;
          }
        }
        root.toggleAttribute('data-gk-sticky', past && !atFooter);
      });
      io.observe(anchor);
      if (footer) io.observe(footer);
      this.#observers.push(io);
    }
    const info = document.querySelector('[data-sticky-info]');
    if (info && 'ResizeObserver' in window) {
      const fit = () => {
        const top = Math.min(56, window.innerHeight - info.offsetHeight - 32);
        info.style.setProperty('--sticky-top', `${Math.round(top)}px`);
      };
      const ro = new ResizeObserver(fit);
      ro.observe(info);
      this.#observers.push(ro);
      window.addEventListener('resize', fit, opts);
    }
  }

  /* Header: compact after 40px; progress rule fallback where CSS scroll timelines are missing. */
  #header(opts) {
    const header = document.querySelector('[data-gk-header]');
    if (!header) return;
    const progress = header.querySelector('[data-gk-progress]');
    const cssProgress = CSS.supports?.('animation-timeline: scroll()');
    let ticking = false;
    const update = () => {
      ticking = false;
      const y = window.scrollY;
      header.classList.toggle('is-compact', y > 40);
      if (progress && !cssProgress && motionOn()) {
        const max = root.scrollHeight - window.innerHeight;
        progress.style.scale = `${max > 0 ? Math.min(1, y / max) : 0} 1`;
      }
    };
    window.addEventListener('scroll', () => {
      if (ticking) return;
      ticking = true;
      requestAnimationFrame(update);
    }, opts);
    update();
  }

  /* BAG square: bump + number flip whenever the cart-count partial changes the count. */
  #bag() {
    const cell = document.querySelector('[data-bag-cell]');
    if (!cell) return;
    let last = cell.querySelector('[data-bag-count]')?.dataset.bagCount;
    this.#observe(cell, () => {
      const box = cell.querySelector('[data-bag-count]');
      const count = box?.dataset.bagCount;
      if (!box) return;
      if (count === last) return;
      const previous = last;
      last = count;
      if (!motionOn()) return;
      if (previous == null) return;
      const old = document.createElement('span');
      old.className = 'gk-bag-old';
      old.setAttribute('aria-hidden', 'true');
      old.textContent = previous;
      box.append(old);
      box.classList.add('is-bump');
      setTimeout(() => old.remove(), 400);
    }, { childList: true, subtree: true });
  }

  /* Drawers: .is-opening drives the line stagger; the shipping line flashes when it unlocks. */
  #drawers() {
    for (const dialog of document.querySelectorAll('dialog.gk-drawer, dialog.gk-sheet')) {
      let timer;
      let unlocked = Boolean(dialog.querySelector('[data-ship-unlocked]'));
      this.#observe(dialog, (records) => {
        if (records.some((r) => r.type === 'attributes') && dialog.open) {
          dialog.classList.add('is-opening');
          clearTimeout(timer);
          timer = setTimeout(() => dialog.classList.remove('is-opening'), 1200);
        }
        const line = dialog.querySelector('[data-ship-unlocked]');
        if (line && !unlocked && motionOn()) line.classList.add('is-flash');
        unlocked = Boolean(line);
      }, { attributes: true, attributeFilter: ['open'], childList: true, subtree: true });
    }
  }

  /* Desktop only: light parallax and magnetic CTAs. */
  #desktop(opts) {
    if (!window.matchMedia('(hover: hover) and (pointer: fine) and (min-width: 990px)').matches) return;

    const layers = [...document.querySelectorAll('[data-parallax]')];
    if (layers.length) {
      let ticking = false;
      const run = () => {
        ticking = false;
        const vh = window.innerHeight;
        for (const layer of layers) {
          const rect = layer.getBoundingClientRect();
          if (rect.bottom < 0) continue;
          if (rect.top > vh) continue;
          const progress = (rect.top + rect.height / 2 - vh / 2) / (vh / 2 + rect.height / 2);
          const img = layer.querySelector('img');
          if (img) img.style.translate = `0 ${(Math.max(-1, Math.min(1, progress)) * -24).toFixed(1)}px`;
        }
      };
      window.addEventListener('scroll', () => {
        if (ticking) return;
        ticking = true;
        requestAnimationFrame(run);
      }, opts);
      run();
    }

    let current = null;
    const clamp = (v) => Math.max(-6, Math.min(6, v * 0.2));
    document.addEventListener('pointermove', (event) => {
      const el = event.target instanceof Element ? event.target.closest('[data-magnetic]') : null;
      if (current && current !== el) current.style.translate = '';
      current = el;
      if (!el) return;
      const rect = el.getBoundingClientRect();
      el.style.translate = `${clamp(event.clientX - rect.left - rect.width / 2)}px ${clamp(event.clientY - rect.top - rect.height / 2)}px`;
    }, opts);
  }
}

if (!customElements.get('s-reveal')) customElements.define('s-reveal', SReveal);
