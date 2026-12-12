/**
 * <s-marquee> — host of a marquee band (snippets/marquee.liquid).
 *
 * The band only moves under html.gk-motion (CSS, config/styles.css); hover and
 * focus inside it pause it. Its toggle button targets this element with
 * commandfor + command="--toggle": the host gets .is-paused and the button's
 * aria-pressed follows (WCAG 2.2.2 pause control).
 */
class SMarquee extends HTMLElement {
  #ac;

  connectedCallback() {
    this.#ac = new AbortController();
    this.addEventListener('command', (event) => {
      if (event.command !== '--toggle') return;
      const paused = !this.classList.contains('is-paused');
      this.classList.toggle('is-paused', paused);
      this.querySelector('[data-marquee-toggle]')?.setAttribute('aria-pressed', String(paused));
    }, { signal: this.#ac.signal });
  }

  disconnectedCallback() {
    this.#ac?.abort();
  }
}

if (!customElements.get('s-marquee')) customElements.define('s-marquee', SMarquee);
