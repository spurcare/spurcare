/**
 * <s-looks-ring> — the home look ring (blocks/looks-ring.liquid, animation-spec §17).
 *
 * The ring is CSS 3D; this element only tweens one custom property, --rot
 * (0.9 s, expo out), and on every change of the front look it updates the
 * colours (--look-bg at once, so the section background crossfades; --look-fg
 * and --look-plate half-way, so text never sits on a clashing colour), the
 * italic name, the product card (inert when hidden), the counter and the
 * thumbnails' aria-current, and announces the look politely when a person
 * caused the change.
 * Inputs: horizontal drag or swipe on the stage (touch-action: pan-y keeps
 * vertical page scrolling), the buttons (commandfor + command "--prev",
 * "--next", "--go" with data-index, "--pause"), arrow keys while focus is
 * inside, and a click on a side look. Auto-advance (4.5 s) runs only under
 * html.gk-motion with data-auto="true", while at least half of the ring is in
 * view, the tab is visible and nothing is hovered, focused or dragged; any
 * interaction stops it for good, the pause button toggles it.
 * Without html.gk-motion every change is instant.
 */
const root = document.documentElement;
const motionOn = () => root.classList.contains('gk-motion');
const EXPO = 'cubic-bezier(0.16, 1, 0.3, 1)';
const easeOut = (t) => (t >= 1 ? 1 : 1 - 2 ** (-10 * t));

class SLooksRing extends HTMLElement {
  #ac;
  #io;
  #looks = [];
  #words = [];
  #cards = [];
  #thumbs = [];
  #n = 0;
  #step = 0;
  #index = 0;
  #rot = 0;
  #target = 0;
  #raf = 0;
  #settleTimer = 0;
  #auto = 0;
  #autoOn = false;
  #inView = false;
  #hover = false;
  #drag = null;
  #dragged = false;
  #announceRaf = 0;

  connectedCallback() {
    this.#looks = [...this.querySelectorAll('[data-look]')];
    this.#n = this.#looks.length;
    if (this.#n < 2) return;
    this.#ac = new AbortController();
    const signal = this.#ac.signal;
    this.#words = [...this.querySelectorAll('[data-word]')];
    this.#cards = [...this.querySelectorAll('[data-card]')];
    this.#thumbs = [...this.querySelectorAll('[data-thumb]')];
    this.#step = 360 / this.#n;

    // The figures are pointer targets only; the thumbnails and cards are the accessible controls.
    for (const look of this.#looks) {
      look.setAttribute('tabindex', '-1');
      look.setAttribute('aria-hidden', 'true');
    }
    this.#setRot(0);
    this.classList.add('is-ready');

    this.addEventListener('command', (event) => this.#command(event), { signal });
    this.addEventListener('click', (event) => this.#click(event), { signal });
    this.addEventListener('keydown', (event) => this.#key(event), { signal });
    this.addEventListener('dragstart', (event) => event.preventDefault(), { signal });
    this.addEventListener('pointerenter', (event) => {
      if (event.pointerType === 'mouse') this.#hover = true;
    }, { signal });
    this.addEventListener('pointerleave', (event) => {
      if (event.pointerType === 'mouse') this.#hover = false;
    }, { signal });

    const stage = this.querySelector('[data-ring-stage]');
    if (stage) {
      stage.addEventListener('pointerdown', (event) => this.#down(event, stage), { signal });
      stage.addEventListener('pointermove', (event) => this.#move(event, stage), { signal });
      stage.addEventListener('pointerup', () => this.#up(), { signal });
      stage.addEventListener('pointercancel', () => this.#up(), { signal });
    }

    if (this.dataset.auto === 'true' && motionOn()) this.#startAuto();
  }

  disconnectedCallback() {
    this.#ac?.abort();
    this.#io?.disconnect();
    cancelAnimationFrame(this.#raf);
    cancelAnimationFrame(this.#announceRaf);
    clearInterval(this.#auto);
    clearTimeout(this.#settleTimer);
  }

  #command(event) {
    const command = event.command;
    if (command === '--next') this.#go(this.#index + 1, true);
    else if (command === '--prev') this.#go(this.#index - 1, true);
    else if (command === '--go') this.#go(Number(event.source?.dataset.index ?? this.#index), true);
    else if (command === '--pause') this.#setAuto(!this.#autoOn);
  }

  #click(event) {
    const look = event.target instanceof Element ? event.target.closest('[data-look]') : null;
    if (!look) return;
    if (this.#dragged) {
      event.preventDefault();
      return;
    }
    const i = this.#looks.indexOf(look);
    if (i !== this.#index) {
      event.preventDefault();
      this.#go(i, true);
    }
  }

  #key(event) {
    if (event.key !== 'ArrowRight' && event.key !== 'ArrowLeft') return;
    if (event.target instanceof Element && event.target.closest('input, select, textarea')) return;
    event.preventDefault();
    this.#go(this.#index + (event.key === 'ArrowRight' ? 1 : -1), true);
  }

  #go(to, user) {
    const n = this.#n;
    const j = ((to % n) + n) % n;
    if (user) this.#setAuto(false);
    let delta = j - this.#index;
    if (delta > n / 2) delta -= n;
    if (delta < -n / 2) delta += n;
    if (!delta) return;
    this.#target -= delta * this.#step;
    this.#show(j, delta > 0 ? 1 : -1, user);
    this.#spin(this.#target);
  }

  /* The "look change": colours, name, card, counter, thumbnails, the small turn, the announcement. */
  #show(j, dir, announce) {
    const prev = this.#index;
    if (j === prev) return;
    this.#index = j;
    const look = this.#looks[j];
    const motion = motionOn();

    this.style.setProperty('--look-bg', look.dataset.bg);
    clearTimeout(this.#settleTimer);
    const settle = () => {
      this.style.setProperty('--look-fg', look.dataset.fg);
      this.style.setProperty('--look-plate', look.dataset.bg);
    };
    if (motion) this.#settleTimer = setTimeout(settle, 400);
    else settle();

    this.#words.forEach((word, k) => {
      word.classList.toggle('is-active', k === j);
      word.classList.toggle('is-prev', k === prev);
    });
    this.#cards.forEach((card, k) => {
      card.inert = k !== j;
      if (k === prev && motion) {
        card.classList.add('is-leaving');
        setTimeout(() => card.classList.remove('is-leaving'), 260);
      }
    });
    this.#thumbs.forEach((thumb, k) => thumb.setAttribute('aria-current', String(k === j)));

    const num = this.querySelector('[data-ring-num]');
    if (num) {
      num.textContent = String(j + 1).padStart(2, '0');
      if (motion) num.animate([{ transform: 'translateY(100%)' }, { transform: 'none' }], { duration: 300, easing: EXPO });
    }

    if (motion) {
      const turn = 14 * dir;
      this.#looks[j].querySelector('.gk-look-fig')?.animate(
        [{ transform: `perspective(900px) rotateY(${turn}deg) translateY(12px)` }, { transform: 'none' }],
        { duration: 900, easing: EXPO },
      );
      this.#looks[prev]?.querySelector('.gk-look-fig')?.animate(
        [{ transform: 'none' }, { transform: `perspective(900px) rotateY(${-turn}deg)`, offset: 0.4 }, { transform: 'none' }],
        { duration: 900, easing: EXPO },
      );
    }

    if (announce) this.#announce(look.dataset.announce);
  }

  #announce(text) {
    const live = this.querySelector('[data-ring-live]');
    if (!live || !text) return;
    cancelAnimationFrame(this.#announceRaf);
    live.textContent = '';
    this.#announceRaf = requestAnimationFrame(() => {
      live.textContent = text;
    });
  }

  #setRot(value) {
    this.#rot = value;
    this.style.setProperty('--rot', `${value.toFixed(2)}deg`);
  }

  #spin(to) {
    cancelAnimationFrame(this.#raf);
    if (!motionOn()) {
      this.#setRot(to);
      return;
    }
    const from = this.#rot;
    const start = performance.now();
    const tick = (now) => {
      const t = Math.min(1, (now - start) / 900);
      this.#setRot(from + (to - from) * easeOut(t));
      if (t < 1) this.#raf = requestAnimationFrame(tick);
    };
    this.#raf = requestAnimationFrame(tick);
  }

  /* Drag: only a mostly horizontal move turns the ring; vertical moves are left to the page. */
  #down(event, stage) {
    if (event.button !== 0 || !event.isPrimary) return;
    this.#dragged = false;
    this.#drag = {
      id: event.pointerId,
      x: event.clientX,
      y: event.clientY,
      rot: this.#rot,
      on: false,
      lastX: event.clientX,
      lastT: event.timeStamp,
      v: 0,
      per: this.#step / Math.max(200, stage.clientWidth * 0.3),
    };
  }

  #move(event, stage) {
    const d = this.#drag;
    if (!d || event.pointerId !== d.id) return;
    const dx = event.clientX - d.x;
    const dy = event.clientY - d.y;
    if (!d.on) {
      if (Math.abs(dx) < 8 && Math.abs(dy) < 8) return;
      if (Math.abs(dy) >= Math.abs(dx)) {
        this.#drag = null;
        return;
      }
      d.on = true;
      d.rot = this.#rot;
      d.x = event.clientX;
      stage.setPointerCapture?.(event.pointerId);
      cancelAnimationFrame(this.#raf);
      this.#setAuto(false);
      this.classList.add('is-dragging');
    }
    const dt = event.timeStamp - d.lastT;
    if (dt > 0) d.v = ((event.clientX - d.lastX) / dt) * d.per;
    d.lastX = event.clientX;
    d.lastT = event.timeStamp;
    this.#setRot(d.rot + (event.clientX - d.x) * d.per);
  }

  #up() {
    const d = this.#drag;
    this.#drag = null;
    if (!d || !d.on) return;
    this.#dragged = true;
    setTimeout(() => {
      this.#dragged = false;
    }, 0);
    this.classList.remove('is-dragging');
    const k = Math.round(-(this.#rot + d.v * 160) / this.#step);
    const j = ((k % this.#n) + this.#n) % this.#n;
    this.#target = -k * this.#step;
    this.#show(j, d.v < 0 ? 1 : -1, true);
    this.#spin(this.#target);
  }

  #startAuto() {
    const pause = this.querySelector('[data-ring-pause]');
    if (pause) pause.hidden = false;
    this.#autoOn = true;
    this.#io = new IntersectionObserver(([entry]) => {
      this.#inView = entry.isIntersecting && entry.intersectionRatio >= 0.5;
    }, { threshold: [0, 0.5] });
    this.#io.observe(this);
    this.#auto = setInterval(() => {
      if (!this.#autoOn || !this.#inView || document.hidden || this.#hover || this.#drag) return;
      if (this.matches(':focus-within')) return;
      this.#go(this.#index + 1, false);
    }, 4500);
  }

  #setAuto(on) {
    this.#autoOn = on;
    this.querySelector('[data-ring-pause]')?.setAttribute('aria-pressed', String(!on));
  }
}

if (!customElements.get('s-looks-ring')) customElements.define('s-looks-ring', SLooksRing);
