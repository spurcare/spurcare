# George Keramidas: design system (boutique redesign)

Theme: Fabric 4.5.0. The values below live in **one place**:

- `snippets/gk-tokens.liquid`: CSS variables.
- Theme settings: the base colours and the `gk_*` toggles.

Pages use the variable names (`var(--gk-…)`), never raw hex values.

Direction: a quiet, premium boutique. Ivory and espresso carry the page. Dusty rose and taupe set the mood of each world. Berry is reserved for the actions that matter and for the brush stroke in the logo. There is no gradient text, no glassmorphism and no emoji icons.

## Colour

| Token | Value | Role | Contrast |
|---|---|---|---|
| `--gk-ivory` | #FAF6F1 | Page background (settings → background) | n/a |
| `--gk-espresso` | #2B2220 | Text, announcement bar, toast | 14.4:1 on ivory |
| `--gk-taupe` | #D8CEC4 | Borders, fashion decor | Decor only |
| `--gk-rose` | #D9A9A0 | Brushes decor, icons on espresso, logo stroke on dark | **Never text** (1.9:1) |
| `--gk-gold` | #C6A76E | Thin lines, outlines; sparingly | Never text (2.1:1) |
| `--gk-gold-ink` | #7D5F28 | Small gold labels (eyebrows) | 5.5 on ivory, 5.0 on tints |
| `--gk-berry` | #7A2E44 | Primary CTA (Add to cart, Join) and the logo stroke **only** | White on berry 9.1:1 |
| `--gk-berry-hover` | #5F2235 | CTA hover | 11.9:1 |
| `--gk-terracotta` | #A9533A | Sale (if real sales exist) | 4.9:1 on ivory |
| `--gk-muted` | #6B5D57 | Secondary text | 5.9 on ivory, 5.4 on tints |
| `--gk-control` | #8C7D73 | Form field borders | 3.7:1 (WCAG 1.4.11) |
| `--gk-rose-tint` | #F6EAE6 | Brushes surfaces, newsletter, trust badges | Espresso 14:1 |
| `--gk-greige-tint` | #F1ECE6 | Fashion surfaces | Espresso 13.2:1 |
| `--gk-line` | #E6DED5 | Decorative hairlines | n/a |
| `--gk-focus` | espresso | Focus outline | 14.4:1 |

The contrast figures are computed by `contrast.py` in this folder.

### Category moods

The `body` gets `gk-mood--warm` (brushes) or `gk-mood--neutral` (fashion). This switches the following, so brushes feel warmer and fashion neutral:

- `--gk-mood-surface`: rose-tint or greige-tint
- `--gk-mood-accent`

## Typography

- **Headings:** "GK Serif" = Noto Serif Display 400 (and italic). Self-hosted woff2 files, Latin and Greek subsets: `snippets/gk-fonts.liquid`. Fallback: Georgia.
- **Body:** Manrope from the Shopify font library for Latin, plus self-hosted "GK Sans" (Manrope) for Greek. Fallback: system-ui.
- **Labels:** 0.75rem, weight 600, tracking 0.14em, uppercase (`.gk-eyebrow`, in gold-ink).
- **Buttons:** weight 600, tracking 0.1em, uppercase.
- **Text sizes:** body 16px, small text 13–14px. h1/h2 use `text-wrap: balance`, and card titles are clamped to 2 lines.

## Spacing, width, shape

- **Spacing:** 8pt scale `--gk-space-1…9`, 4 → 96px. Section rhythm is `--gk-section-y` = clamp(48px, 7vw, 112px).
- **Width:** content up to 1360px (`.gk-wrap`) with side padding of clamp(16px, 4vw, 40px).
- **Radii:**
  - sm 6px: inputs
  - md 12px: cards, badges
  - lg 18px: large cards, modals
  - pill: toast
- **Shadows:**
  - `--gk-shadow-sm`: hairline lift
  - `--gk-shadow-md`: modal, toast
  - `--gk-shadow-cta`: on CTA hover only

## Motion

- **Easing and timing:** `--gk-ease` cubic-bezier(0.16, 1, 0.3, 1). Durations are 160 / 320 / 650 ms.
- **Reveals:** fade/slide-up with a 60ms stagger. Hover zoom on images is 1.04. Buttons scale to 0.98 when pressed.
- **Add to cart:** the cart icon bounces (620ms). Drawers slide in 320ms.
- **Reduced motion:** with `prefers-reduced-motion: reduce`, every animation and transition drops to ~0. There is no bounce, no zoom, and no slide on modals.

## Components

- **Announcement bar:** espresso background with ivory text. It rotates 3 real facts: shipping €50, returns 14 days, ships from Athens.
- **Header:** the GK logo (see Logo), transparent only on the home page.
- **Product card:**
  - 4:5 image, radius 12, second image on hover.
  - Quick add in a berry circle. For products with options, this opens Fabric's quick-add modal, which works as a quick view.
  - Title on 2 lines. The price is hidden while `gk_hide_prices` is on.
- **Category cards (`gk-category-duo`):** two large 4:5 cards on a tint matching the mood, with an underlined CTA.
- **Our picks (`gk-product-picks`):** products tagged `featured`. On the product page the same section shows "You may also like" from the same collection. There are no stars and no reviews.
- **Complete the look (`gk-complete-look`):** an image plus 4 product rows.
- **Trust strip (`gk-trust`) and trust badges (`gk-trust-badges`):** real facts only (shipping, returns, Shopify checkout, Athens).
- **Cart drawer:** a free-shipping bar (`gk-free-shipping`). With prices hidden it shows a percentage, never an amount. The drawer opens **only** when the cart icon is clicked.
- **Toast:** espresso pill, "Added to your bag" with a "View bag" button. It stays 4.5s and pauses on hover or focus.
- **Pop-ups (`gk-ui`):** native `<dialog>` with showModal, which gives a focus trap and an inert page. Esc, the ✕ button and a click outside all close it. Never two at once. On mobile it becomes a bottom sheet.
  - **Welcome:** after `gk_welcome_delay` seconds (8) or on exit intent, **once** (localStorage `gk:welcome:v1`). Skipped in the editor, on /cart and for subscribed customers. It shows a discount **only** if `gk_welcome_code` is set.
  - **Complete the look:** after the first add to cart of each session (sessionStorage `gk:look:shown`). It shows 3 real products from the other category that are not in the cart.
- **Forms:** white inputs, `--gk-control` border, minimum height 48px, berry button.
- **Focus:** `:focus-visible` with an espresso outline everywhere.

## Logo

The approved logo is «Πινελιά 2 · Ελεύθερη πινελιά» in its Latin form: GIORGOS above KERAMIDAS, with a brush stroke on the K. The source files and export rules are in `design/logo-final/` (see its README). Never redraw, re-space or stretch it. Use only the exported variants.

- **Colourways:**
  - Light backgrounds: espresso letters + berry stroke.
  - Dark backgrounds: ivory letters + dusty rose stroke.
  - Never rose on ivory (1.9:1) and never berry on dark (1.7:1).
  - The stroke is the only use of berry besides the primary CTAs.
- **Header:**
  - Inline SVG: `snippets/gk-logo-svg.liquid`, with its CSS in `assets/gk-logo.css`.
  - Desktop: the horizontal lock-up, 40px tall (Logo height setting).
  - Phones: the compact lock-up (KERAMIDAS alone) at 18px (Logo height on mobile).
  - Clear space: X = 54% of the lock-up height on every side (22px at 40px). From 750px the header's top row has 1.25rem padding (about 84px tall), so the logo has 22px above and below. The padding is on the row, not the logo, so the row keeps its height when the logo appears in the sticky header on the home page. The Compact header height is not changed.
  - Accessible name: "Giorgos Keramidas - Home" (locale key `accessibility.home_logo_alt`), the name the logo shows, not the shop name (George Keramidas).
  - The letters follow the header text colour. The stroke uses `--gk-logo-stroke`.
  - In the transparent header the stroke turns rose only when the transparent text colour is light.
  - At the top of the home page the logo stays hidden (existing header setting). It appears when the header sticks.
- **Password page:** the logo block draws the horizontal lock-up, 64px tall on desktop and 40px tall on phones (about 245px wide, 72px clear on each side at 390px).
- **Preloader:** the stacked lock-up (`gk2-logo-stacked.png`), up to 320px wide.
- **Settings:**
  - Logo: `gk2-logo-horizontal.png`. Inverse logo: `gk2-logo-horizontal-on-dark.png`. These are used by search engines, the gift card, and everywhere when `gk_logo_kit` is off.
  - Favicon: `gk2-favicon-32.png`. The theme outputs it at 32 × 32, so it is not resampled. It is used by the gift card.
- **Icons:**
  - `assets/gk-favicon.svg`, which switches tile colours in dark mode.
  - `assets/gk-favicon.ico` (16 + 32 + 48, the kit's ICO) for browsers without SVG icons. Its link says `sizes="32x32"`.
  - No PNG `rel="icon"` links. Chromium prefers an icon whose declared size matches exactly, so 16 or 32 px PNG links would win over the SVG and the dark-mode tile would never show (theme commit 19cd275b).
  - The apple-touch icon at 180 (`gk2-apple-touch-icon.png`).
  - The icon links come after `meta-tags` in both layouts, so they do not push `<meta charset>` further down the head.
  - `assets/gk-site.webmanifest` with 192, 512 and maskable 512 icons.
  - `theme-color` is the page background, #FAF6F1.
  - All `gk2-*.png` files are in Content > Files.
- **Share image:** `gk2-og-image.png` (1200×630) on pages without their own image. Products, articles and collections with an image keep theirs.
- **Footer:** no logo. The footer shows the shop name as a text heading, and no logo was added.

## Imagery

- Free stock photos (Pexels) for the demo; the client will replace them with their own.
- **Products:** 2 photos each (the second is for hover). Products sit on a neutral background, brushes on a rose background.
- **Icons:** one thin-line set (stroke 1.4), inline SVG, `aria-hidden`.
- **Loading:** all new images are lazy, except the hero.

## Settings (Theme settings → GK)

| Setting | Effect |
|---|---|
| `gk_hide_prices` | Hides prices |
| `gk_free_shipping_bar`, `gk_free_shipping_threshold` | Free-shipping bar on/off and threshold (50) |
| `gk_toast` | Toast on/off |
| `gk_complete_look` | "Complete the look" pop-up on/off |
| `gk_welcome`, `gk_welcome_delay`, `gk_welcome_exit` | Welcome pop-up, delay, exit intent |
| `gk_welcome_code`, `gk_welcome_offer` | Discount code and offer text. **Empty = no discount.** |
| `gk_motion`, `gk_preloader`, `gk_progress`, `gk_moods` | Animations, preloader, progress bar, category moods |
| `gk_logo_kit` | GK logo as SVG in the header and on the password page, stacked logo in the preloader. Off: the Logo image settings |

## Language

The store is in English (en.default.json). Every GK text is a key under `gk.*`, and the Greek translations are already in `locales/el.json`. Turning on Greek is a single switch in Settings → Languages; the code does not change.
