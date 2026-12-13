/**
 * GK motion for Fabric: the George Keramidas motion engine (Ατζέντης style),
 * ported from the earlier GK theme's <s-reveal>.
 *
 * snippets/gk-motion.liquid adds gk-motion to <html> only when motion is allowed:
 * the theme setting is on, JS runs, reduced motion is off, the browser is not
 * automated, the theme editor is closed and the URL has no ?motion=0 (?motion=1
 * forces it). Every hidden "before" state lives in assets/gk-motion.css under
 * html.gk-motion, so without this module the page is complete and static. If
 * this module has not added gk-ready within 3 s, the gate removes gk-motion.
 *
 * This module tags Fabric's own markup at load, so every section stays
 * merchant-editable in the theme editor:
 *   big media (≥ 45% of the viewport wide)  data-reveal="plate" (bottom-up wipe, image settles)
 *   product and collection cards            data-reveal="card"  (fade up, staggered per batch)
 *   h1 / h2 headings                        data-reveal="words" (masked rise, word by word)
 *   text blocks and buttons                 data-reveal="up"
 *   [data-reveal] already in markup is respected; [data-gk-skip] opts a subtree out.
 * Desktop only: the first section's media drifts a little (parallax, 12px). The magnetic
 * button effect was removed for the boutique redesign. A 2px bar tracks reading progress.
 * A preloader ([data-gk-preloader]) parts after 0.9 s, or on any click or key.
 */

const root = document.documentElement;
const motionOn = () => root.classList.contains('gk-motion');
const desktopQuery = '(hover: hover) and (pointer: fine) and (min-width: 990px)';

const SKIP = '[data-gk-skip], dialog, .slideshow, slideshow-component, .product-information, .header, header';
const CARDS = 'product-card, .collection-card, .resource-card';
const HEADINGS = 'h1, h2';
const TEXTS = '.text-block, .logo-block, a.button, a.button-secondary, a.button-unstyled, .button-unstyled';

class GKMotion {
  #ac = new AbortController();
  #io = null;
  #watch = () => {};
  #introDone = false;

  constructor() {
    try {
      if (motionOn()) this.#tag(document.getElementById('MainContent'));
    } finally {
      root.classList.add('gk-ready');
    }
    this.#progress();
    if (motionOn()) {
      this.#intro();
      this.#desktop();
    } else {
      root.classList.remove('gk-intro');
      this.#done();
    }
  }

  get #signal() {
    return this.#ac.signal;
  }

  /* ---------- Tagging Fabric markup ---------- */

  #tag(main) {
    if (!main) return;
    const free = (el) => !el.closest(SKIP) && !el.parentElement?.closest('[data-reveal]') && !el.hasAttribute('data-reveal');
    const vw = window.innerWidth || 1440;

    // Cards first, so their inner media and text stay with the card.
    for (const card of main.querySelectorAll(CARDS)) {
      if (free(card)) card.setAttribute('data-reveal', 'card');
    }

    // Big media: the image or video's own frame wipes in.
    for (const media of main.querySelectorAll('img, video')) {
      const frame = media.parentElement;
      if (!frame || frame === main || !free(frame)) continue;
      if (media.getBoundingClientRect().width < vw * 0.45) continue;
      frame.setAttribute('data-reveal', 'plate');
    }

    // Headings: masked rise, word by word.
    for (const heading of main.querySelectorAll(HEADINGS)) {
      if (!free(heading) || !heading.textContent.trim()) continue;
      this.#split(heading);
    }

    // Everything else that carries content.
    for (const el of main.querySelectorAll(TEXTS)) {
      if (!free(el)) continue;
      if (el.querySelector('[data-reveal]')) continue;
      el.setAttribute('data-reveal', 'up');
    }

    // The first section's media drifts on desktop.
    const first = main.querySelector('.shopify-section');
    for (const frame of first?.querySelectorAll('[data-reveal="plate"]') ?? []) {
      frame.setAttribute('data-parallax', '');
    }

  }

  /* Wrap every word of a heading in a clipping span; the inner span travels. */
  #split(heading) {
    const label = heading.textContent.replace(/\s+/g, ' ').trim();
    const interactive = heading.querySelector('a, button, input, select, textarea');
    const walker = document.createTreeWalker(heading, NodeFilter.SHOW_TEXT);
    const nodes = [];
    while (walker.nextNode()) nodes.push(walker.currentNode);
    let n = 0;
    for (const node of nodes) {
      if (!node.textContent.trim()) continue;
      const fragment = document.createDocumentFragment();
      for (const part of node.textContent.split(/(\s+)/)) {
        if (!part) continue;
        if (/^\s+$/.test(part)) {
          fragment.append(part);
          continue;
        }
        const outer = document.createElement('span');
        outer.className = 'gk-w';
        const inner = document.createElement('span');
        inner.textContent = part;
        inner.style.setProperty('--w', String(n++));
        outer.append(inner);
        if (!interactive) outer.setAttribute('aria-hidden', 'true');
        fragment.append(outer);
      }
      node.replaceWith(fragment);
    }
    if (!interactive) heading.setAttribute('aria-label', label);
    heading.setAttribute('data-reveal', 'words');
  }

  /* ---------- Preloader ---------- */

  #intro() {
    const pre = document.querySelector('[data-gk-preloader]');
    if (!(pre && root.classList.contains('gk-intro'))) {
      root.classList.remove('gk-intro');
      pre?.remove();
      this.#done();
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
        /* storage blocked: the intro shows again next time */
      }
      pre.classList.add('is-out');
      this.#done();
      setTimeout(remove, 900);
    };
    setTimeout(part, Math.max(0, 900 - now));
    setTimeout(remove, Math.max(0, 3500 - now));
    for (const type of ['pointerdown', 'keydown']) {
      window.addEventListener(type, part, { once: true, passive: true, signal: this.#signal });
    }
  }

  #done() {
    if (this.#introDone) return;
    this.#introDone = true;
    root.classList.add('gk-intro-done');
    if (motionOn()) this.#reveals();
    document.dispatchEvent(new CustomEvent('gk:intro-done'));
  }

  /* ---------- Scroll reveals ---------- */

  #reveals() {
    const vh = () => (window.innerHeight > 0 ? window.innerHeight : 800);
    // A plate starts fully clipped, and IntersectionObserver counts its own clip-path,
    // so it would never intersect. Watch the nearest ancestor that has a box instead.
    const watched = new Map();
    const targetOf = (el) => {
      if (el.dataset.reveal !== 'plate') return el;
      let target = el.parentElement;
      while (target && target !== document.body && target.getClientRects().length === 0) target = target.parentElement;
      return target ?? el;
    };
    const show = (el) => {
      el.classList.add('is-in');
    };
    const reveal = (target, n) => {
      for (const el of watched.get(target) ?? []) {
        if (!el.style.getPropertyValue('--i')) el.style.setProperty('--i', String(n));
        show(el);
      }
      watched.delete(target);
      this.#io.unobserve(target);
    };
    this.#io = new IntersectionObserver(
      (entries) => {
        let n = 0;
        for (const entry of entries) {
          if (!entry.isIntersecting) continue;
          if (entry.intersectionRatio < 0.12 && entry.intersectionRect.height < vh() * 0.15) continue;
          reveal(entry.target, n++);
        }
      },
      { threshold: [0, 0.04, 0.12], rootMargin: '0px 0px -8% 0px' }
    );
    this.#watch = (el) => {
      if (el.classList.contains('is-in')) return;
      const target = targetOf(el);
      if (!watched.has(target)) watched.set(target, []);
      watched.get(target).push(el);
      this.#io.observe(target);
    };

    // What is already on screen comes in at once, in reading order.
    let n = 0;
    for (const el of document.querySelectorAll('[data-reveal]:not(.is-in)')) {
      const rect = targetOf(el).getBoundingClientRect();
      if (rect.bottom > 0 && rect.top < vh() && rect.width > 0) {
        if (!el.style.getPropertyValue('--i')) el.style.setProperty('--i', String(n++));
        show(el);
      } else {
        this.#watch(el);
      }
    }

    // Sections the editor or a partial adds later get the same treatment.
    const main = document.getElementById('MainContent');
    if (main) {
      new MutationObserver((records) => {
        for (const record of records) {
          for (const node of record.addedNodes) {
            if (!(node instanceof Element)) continue;
            this.#tag(node.closest('#MainContent') ? node : null);
            if (node.matches('[data-reveal]:not(.is-in)')) this.#watch(node);
            for (const el of node.querySelectorAll('[data-reveal]:not(.is-in)')) this.#watch(el);
          }
        }
      }).observe(main, { childList: true, subtree: true });
    }

    // Keyboard focus never waits for an entrance.
    document.addEventListener(
      'focusin',
      (event) => {
        let el = event.target instanceof Element ? event.target.closest('[data-reveal]') : null;
        while (el) {
          if (!el.classList.contains('is-in')) {
            el.style.transition = 'none';
            show(el);
          }
          el = el.parentElement?.closest('[data-reveal]');
        }
      },
      { signal: this.#signal }
    );
  }
  /* ---------- Reading progress ---------- */

  #progress() {
    const bar = document.querySelector('[data-gk-progress]');
    if (!bar || !motionOn() || CSS.supports?.('animation-timeline: scroll()')) return;
    let ticking = false;
    const update = () => {
      ticking = false;
      const max = root.scrollHeight - window.innerHeight;
      bar.style.scale = `${max > 0 ? Math.min(1, window.scrollY / max) : 0} 1`;
    };
    window.addEventListener(
      'scroll',
      () => {
        if (ticking) return;
        ticking = true;
        requestAnimationFrame(update);
      },
      { passive: true, signal: this.#signal }
    );
    update();
  }

  /* ---------- Desktop: parallax and magnetic buttons ---------- */

  #desktop() {
    if (!window.matchMedia(desktopQuery).matches) return;
    const opts = { passive: true, signal: this.#signal };

    const layers = [...document.querySelectorAll('[data-parallax]')];
    if (layers.length) {
      let ticking = false;
      const run = () => {
        ticking = false;
        const vh = window.innerHeight;
        for (const layer of layers) {
          const rect = layer.getBoundingClientRect();
          if (rect.bottom < 0 || rect.top > vh) continue;
          const progress = (rect.top + rect.height / 2 - vh / 2) / (vh / 2 + rect.height / 2);
          const media = layer.querySelector('img, video');
          if (media) media.style.translate = `0 ${(Math.max(-1, Math.min(1, progress)) * -12).toFixed(1)}px`;
        }
      };
      window.addEventListener(
        'scroll',
        () => {
          if (ticking) return;
          ticking = true;
          requestAnimationFrame(run);
        },
        opts
      );
      run();
    }

    let current = null;
    const clamp = (v) => Math.max(-6, Math.min(6, v * 0.2));
    document.addEventListener(
      'pointermove',
      (event) => {
        const el = event.target instanceof Element ? event.target.closest('[data-magnetic]') : null;
        if (current && current !== el) current.style.translate = '';
        current = el;
        if (!el) return;
        const rect = el.getBoundingClientRect();
        const x = clamp(event.clientX - (rect.left + rect.width / 2));
        const y = clamp(event.clientY - (rect.top + rect.height / 2));
        el.style.translate = `${x.toFixed(1)}px ${y.toFixed(1)}px`;
      },
      opts
    );
    document.addEventListener(
      'pointerleave',
      () => {
        if (current) current.style.translate = '';
        current = null;
      },
      opts
    );
  }
}

if (!window.GKMotion) {
  window.GKMotion = new GKMotion();
}
