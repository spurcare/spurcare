/**
 * GK Boutique UI layer.
 * - Add to cart: toast + cart icon bounce, then (once per session) the "Complete the look" modal.
 * - Welcome pop-up: after N seconds or on exit intent, shown once (localStorage).
 * - Only one pop-up at a time, and never over Fabric's own drawers or modals.
 *   Native <dialog>.showModal() gives the focus trap and inert page;
 *   Esc, the close buttons and a click on the backdrop all close it.
 * The cart drawer still opens only when the shopper asks for it (auto-open stays off).
 */
import { StandardEvents } from '@shopify/events';

const configEl = document.querySelector('[data-gk-ui-config]');
let config = {};
try {
  config = JSON.parse(configEl?.textContent || '{}');
} catch (e) {
  config = {};
}
const root = (config.root || '/').replace(/\/$/, '');
const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)');

const safeStorage = (kind) => ({
  get(key) {
    try {
      return window[kind].getItem(key);
    } catch (e) {
      return null;
    }
  },
  set(key, value) {
    try {
      window[kind].setItem(key, value);
    } catch (e) {
      /* storage blocked: fail quietly */
    }
  },
});
const local = safeStorage('localStorage');
const session = safeStorage('sessionStorage');

/* ---------- live region ---------- */
const live = document.querySelector('[data-gk-live]');
function announce(text) {
  if (!live) return;
  live.textContent = '';
  window.setTimeout(() => {
    live.textContent = text;
  }, 60);
}

/* ---------- one pop-up at a time ---------- */
// Fabric overlays: modal dialogs (quick add, search, mobile drawers), theme drawers that open
// non-modally on desktop (cart, filters), and the <details> mobile menu.
const OTHER_OVERLAYS = [
  'theme-drawer[open]',
  'details.menu-drawer-container[open]',
  'header-drawer > details[open]',
  'dialog[open]:not(.gk-modal)',
].join(', ');

const Popups = {
  /** @type {HTMLDialogElement | null} */
  current: null,
  /** @type {Element | null} */
  returnFocus: null,

  busy() {
    if (this.current?.open) return true;
    if (document.querySelector(OTHER_OVERLAYS)) return true;
    try {
      return Boolean(document.querySelector('dialog:modal'));
    } catch (e) {
      return false;
    }
  },

  /** @param {HTMLDialogElement | null} dialog */
  open(dialog) {
    if (!dialog || typeof dialog.showModal !== 'function' || this.busy()) return false;
    this.returnFocus = document.activeElement;
    this.current = dialog;
    dialog.removeAttribute('data-closing');
    dialog.showModal();
    document.documentElement.classList.add('gk-modal-open');
    return true;
  },

  /**
   * @param {HTMLDialogElement | null} dialog
   * @param {() => void} [afterClose]
   */
  close(dialog, afterClose) {
    if (!dialog || !dialog.open) {
      if (afterClose) afterClose();
      return;
    }
    if (dialog.hasAttribute('data-closing')) return;
    const finish = () => {
      dialog.removeAttribute('data-closing');
      if (dialog.open) dialog.close();
      if (afterClose) afterClose();
    };
    if (reduceMotion.matches) {
      finish();
      return;
    }
    dialog.setAttribute('data-closing', '');
    window.setTimeout(finish, 220);
  },
};

document.querySelectorAll('dialog.gk-modal').forEach((dialog) => {
  dialog.addEventListener('click', (event) => {
    if (event.target === dialog) {
      Popups.close(dialog);
      return;
    }
    const closer = event.target instanceof Element ? event.target.closest('[data-gk-close]') : null;
    if (closer && dialog.contains(closer)) Popups.close(dialog);
  });
  // Handle Esc on the dialog itself so a drawer's document-level key handler never takes it.
  dialog.addEventListener('keydown', (event) => {
    if (event.key !== 'Escape') return;
    event.preventDefault();
    event.stopPropagation();
    Popups.close(dialog);
  });
  dialog.addEventListener('cancel', (event) => {
    event.preventDefault();
    Popups.close(dialog);
  });
  dialog.addEventListener('close', () => {
    document.documentElement.classList.remove('gk-modal-open');
    if (Popups.current === dialog) Popups.current = null;
    const target = Popups.returnFocus;
    Popups.returnFocus = null;
    if (target instanceof HTMLElement && target.isConnected && !Popups.busy()) {
      target.focus({ preventScroll: true });
    }
  });
});

/* ---------- cart helpers ---------- */
function openCart() {
  /** @type {(HTMLElement & { open?: () => void }) | null} */
  const drawer = document.querySelector('theme-drawer#cart-drawer');
  if (drawer && typeof drawer.open === 'function') {
    drawer.open();
  } else {
    window.location.href = `${root}/cart`;
  }
}

function bounceCart() {
  if (reduceMotion.matches) return;
  document.querySelectorAll('cart-icon').forEach((icon) => {
    icon.classList.remove('gk-bounce');
    void icon.getBoundingClientRect();
    icon.classList.add('gk-bounce');
  });
}

// The bubble inside <cart-icon> has its own short animation; only our keyframes end the bounce.
document.addEventListener('animationend', (event) => {
  const icon = event.target;
  if (icon instanceof Element && icon.localName === 'cart-icon' && event.animationName === 'gk-bounce') {
    icon.classList.remove('gk-bounce');
  }
});

let cartOpening = false;
document.addEventListener('click', (event) => {
  const opener = event.target instanceof Element ? event.target.closest('[data-gk-open-cart]') : null;
  if (!opener || cartOpening) return;
  cartOpening = true;
  hideToast();
  const done = () => {
    openCart();
    window.setTimeout(() => {
      cartOpening = false;
    }, 400);
  };
  const dialog = opener.closest('dialog');
  if (dialog && dialog.open) {
    Popups.close(dialog, () => window.setTimeout(done, 30));
  } else {
    done();
  }
});

/* ---------- toast ---------- */
const toast = document.querySelector('[data-gk-toast]');
let toastTimer = 0;

function hideToast() {
  if (!toast) return;
  window.clearTimeout(toastTimer);
  toast.dataset.state = 'hidden';
}

function scheduleHide(delay = 4500) {
  window.clearTimeout(toastTimer);
  toastTimer = window.setTimeout(hideToast, delay);
}

function showToast() {
  if (!toast) return;
  toast.dataset.state = 'visible';
  scheduleHide();
}

if (toast) {
  toast.addEventListener('mouseenter', () => window.clearTimeout(toastTimer));
  toast.addEventListener('mouseleave', () => scheduleHide(2500));
  toast.addEventListener('focusin', () => window.clearTimeout(toastTimer));
  toast.addEventListener('focusout', () => scheduleHide(2500));
}

/* ---------- complete the look ---------- */
const lookDialog = /** @type {HTMLDialogElement | null} */ (document.querySelector('[data-gk-look]'));
const LOOK_KEY = 'gk:look:shown';
let lookPending = false;

const variantIdOf = (value) => String(value ?? '').split('/').pop();

function waitForQuiet(timeout = 4000) {
  return new Promise((resolve) => {
    const started = performance.now();
    const check = () => {
      if (!Popups.busy()) return resolve(true);
      if (performance.now() - started > timeout) return resolve(false);
      window.setTimeout(check, 250);
    };
    check();
  });
}

async function showCompleteLook(lines) {
  if (!lookDialog || !config.look || lookPending || session.get(LOOK_KEY)) return;
  lookPending = true;
  try {
    const added = new Set(lines.map((line) => variantIdOf(line?.merchandiseId ?? line?.id)).filter(Boolean));
    let inCart = new Set();
    try {
      const response = await fetch(`${root}/cart.js`, { headers: { Accept: 'application/json' } });
      if (response.ok) {
        const cart = await response.json();
        inCart = new Set((cart.items || []).map((item) => String(item.variant_id)));
      }
    } catch (e) {
      /* network issue: still show, using only the added lines */
    }

    const items = [...lookDialog.querySelectorAll('[data-gk-look-item]')];
    const holds = (el, set) => (el.dataset.variants || '').split(',').some((id) => id && set.has(id));
    const colsOf = (el) => (el.dataset.collections || '').split(' ').filter(Boolean);
    const addedItem = items.find((el) => holds(el, added));
    const addedCols = new Set(addedItem ? colsOf(addedItem) : []);

    const pool = items.filter((el) => !holds(el, added) && !holds(el, inCart));
    const otherCategory = (el) => !colsOf(el).some((c) => addedCols.has(c));
    const featured = (el) => el.dataset.featured === 'true';
    const ranked = [
      ...pool.filter((el) => otherCategory(el) && featured(el)),
      ...pool.filter((el) => otherCategory(el) && !featured(el)),
      ...pool.filter((el) => !otherCategory(el) && featured(el)),
      ...pool.filter((el) => !otherCategory(el) && !featured(el)),
    ];
    const picks = ranked.slice(0, 3);
    if (!picks.length) return;

    const quiet = await waitForQuiet();
    if (!quiet || session.get(LOOK_KEY)) return;

    items.forEach((el) => {
      el.hidden = !picks.includes(el);
    });
    hideToast();
    if (Popups.open(lookDialog)) session.set(LOOK_KEY, '1');
  } finally {
    lookPending = false;
  }
}

/* ---------- add to cart ---------- */
document.addEventListener(StandardEvents.cartLinesUpdate, (event) => {
  const action = event.action ?? event.detail?.action;
  if (action !== 'add') return;
  const lines = event.lines ?? event.detail?.lines ?? [];
  const promise = event.promise ?? event.detail?.promise;
  if (!promise || typeof promise.then !== 'function') return;

  promise
    .then((result) => {
      if (result?.detail?.didError) return;
      announce(config.addedText || 'Added to your bag');
      if (config.toast) {
        showToast();
        bounceCart();
      }
      if (config.look) window.setTimeout(() => showCompleteLook(lines), 1200);
    })
    .catch(() => {});
});

/* ---------- welcome pop-up ---------- */
const welcome = /** @type {HTMLDialogElement | null} */ (document.querySelector('[data-gk-welcome]'));
const WELCOME_KEY = 'gk:welcome:v1';

if (welcome) {
  const formView = welcome.querySelector('[data-gk-welcome-view="form"]');
  const successView = welcome.querySelector('[data-gk-welcome-view="success"]');
  const errorText = welcome.querySelector('[data-gk-welcome-error]');
  // Shopify returns to the page with the posted form's id as the hash. Only then is the
  // success or error state about this form (the footer signup is a customer form too).
  const postedHere = window.location.hash === '#GkWelcomeForm';

  if (postedHere && (successView || errorText)) {
    if (successView) {
      if (formView) formView.hidden = true;
      successView.hidden = false;
      welcome.setAttribute('aria-labelledby', 'GkWelcomeThanks');
    } else if (errorText) {
      errorText.hidden = false;
      const input = welcome.querySelector('input[type="email"]');
      input?.setAttribute('aria-invalid', 'true');
      input?.setAttribute('aria-describedby', errorText.id);
    }
    local.set(WELCOME_KEY, '1');
    window.setTimeout(() => Popups.open(welcome), 300);
  } else if (!welcome.hasAttribute('data-subscribed') && !local.get(WELCOME_KEY)) {
    let shown = false;
    let tries = 0;
    const onExit = (event) => {
      if (event.clientY <= 0 && !event.relatedTarget) trigger();
    };
    const trigger = () => {
      if (shown) return;
      if (Popups.busy()) {
        tries += 1;
        if (tries <= 3) window.setTimeout(trigger, 4000);
        return;
      }
      if (Popups.open(welcome)) {
        shown = true;
        local.set(WELCOME_KEY, '1');
        document.removeEventListener('mouseout', onExit);
      }
    };
    const delay = Math.max(3, Number(welcome.dataset.delay) || 8) * 1000;
    window.setTimeout(trigger, delay);
    if (welcome.dataset.exit === 'true' && window.matchMedia('(pointer: fine)').matches) {
      document.addEventListener('mouseout', onExit);
    }
  }
}
