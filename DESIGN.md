<!-- design-tokens:generated:start -->

### Token and class sources

- `config/styles.css`
- `snippets/theme-styles.liquid`

### Custom properties

- `--color-surface` — settings-backed
- `--color-surface-secondary` — settings-backed
- `--color-on-surface` — settings-backed
- `--color-on-surface-secondary`
- `--color-border`
- `--color-accent` — settings-backed
- `--color-interactive` — settings-backed
- `--color-interactive-text` — settings-backed
- `--color-button-primary` — settings-backed
- `--color-button-primary-text` — settings-backed
- `--color-button-secondary`
- `--color-button-secondary-text`
- `--color-button-outline-border` — settings-backed
- `--color-button-outline-text` — settings-backed
- `--color-sale`
- `--color-compare`
- `--color-success`
- `--color-warning`
- `--color-warning-text`
- `--color-critical`
- `--color-info`
- `--color-overlay`
- `--color-overlay-strong`
- `--color-overlay-subtle`
- `--radius-sm`
- `--radius`
- `--radius-lg`
- `--radius-button` — settings-backed
- `--radius-card` — settings-backed
- `--radius-input` — settings-backed
- `--font-body` — settings-backed
- `--font-heading` — settings-backed
- `--ease-ui`
- `--ease-drawer`
- `--default-transition-timing-function`
- `--spacing-page`
- `--spacing-margin`
- `--spacing-touch-target`
- `--spacing-dialog-max-height`
- `--spacing-hero`
- `--spacing-drawer-width`
- `--spacing-notification-width`
- `--shadow`
- `--shadow-lg`
- `--shadow-xl`
- `--aspect-landscape`
- `--color-paper` — settings-backed
- `--color-ink` — settings-backed
- `--color-chalk` — settings-backed
- `--color-blush` — settings-backed
- `--color-powder` — settings-backed
- `--color-concrete` — settings-backed
- `--color-graphite` — settings-backed
- `--color-stone` — settings-backed
- `--color-mulberry` — settings-backed
- `--color-sand` — settings-backed
- `--color-oxide` — settings-backed
- `--color-plate`
- `--font-mono` — settings-backed
- `--ease-expo`
- `--ease-line`
- `--ease-inout`
- `--ease-swell`
- `--safe-area-inset-top`
- `--safe-area-inset-right`
- `--safe-area-inset-bottom`
- `--safe-area-inset-left`
- `--safe-area-inset-inline`
- `--safe-area-inset-inline-start`
- `--safe-area-inset-inline-end`

### Component classes (`@layer components`)

- `placeholder-texture`
- `swatch-sm`
- `swatch-md`
- `swatch-lg`
- `button-primary`
- `button-secondary`
- `button-outline`
- `button-ghost`
- `button-surface`
- `quantity-selector-outlined`
- `quantity-selector-filled`
- `richtext`
- `overlay-panel`
- `remove-icon-top`
- `remove-icon-bottom`
- `stagger-fade-in`
- `nav-has-dropdown`
- `nav-dropdown`
- `nav-disclosure`
- `nav-disclosure-icon`
- `nav-dropdown-inner`
- `nav-dropdown-group`
- `nav-dropdown-item`
- `nav-dropdown-row`
- `nav-dropdown-disclosure`
- `nav-dropdown-submenu`
- `nav-submenu-inner`
- `type-label`
- `type-cta`
- `type-price`
- `type-display`
- `type-h2`
- `type-h3`
- `type-numeral`
- `gk-underline`
- `gk-arrow`
- `gk-strip`
- `gk-header`
- `gk-header-bar`
- `gk-sig`
- `gk-cell`
- `gk-cell-s`
- `gk-cell-link`
- `gk-bag-box`
- `gk-card-img`
- `gk-card-alt`
- `gk-placeholder`
- `gk-marquee`
- `gk-marquee-view`
- `gk-marquee-track`
- `gk-marquee-group`
- `gk-marquee-toggle`
- `gk-drawer`
- `gk-seg`
- `gk-qty`
- `gk-seal`
- `gk-seal-ring`
- `gk-seal-mark`
- `gk-fold`
- `gk-fold-half`
- `gk-fold-fashion`
- `gk-fold-brushes`
- `gk-fold-seam`
- `gk-fold-sign`
- `gk-fold-sign-a`
- `gk-fold-sign-b`
- `gk-fold-body`
- `gk-fold-num`
- `gk-fold-img`
- `gk-fold-text`
- `gk-ring`
- `gk-ring-stage`
- `gk-ring-scene`
- `gk-look`
- `gk-look-fig`
- `gk-look-floor`
- `gk-ring-words`
- `gk-ring-word`
- `gk-look-cards`
- `gk-look-card`
- `gk-ring-num`
- `gk-ring-btn`
- `gk-ring-thumb`
- `gk-index-link`
- `gk-prose`
- `gk-prose-ruled`
- `gk-sticky-bar`
- `gk-stagger`
- `gk-in`

<!-- design-tokens:generated:end -->

# DESIGN.md for Shopify “Base Theme”

This document is the design contract for this shop. AI agents read this file before design work and keep it current as the brand evolves. Agents are the audience. Optimize edits for machine reading, not human prose.

Two layers with different owners:

- **Generated tokens (marked section above):** A names-only index of what this theme adds on top of Tailwind — contributing source files, custom properties (settings-backed ones annotated), and component classes. Values are deliberately omitted; read them in the source files or Theme Settings. The index never repeats Tailwind’s built-in vocabulary; when a Tailwind-default name appears (`--radius-lg`, `--shadow-xl`), the theme re-declares it and owns its value — never assume the stock Tailwind value for an indexed name. The index must be kept in sync when tokens or classes are added, removed, or renamed, either manually by the Canvas Agent or programmatically via `pnpm run design:generate`.
- **Body:** Brand direction, rationale, Do/Don’t rules, component recipes, meaning and sensibilities. Agents write and grow this layer with the merchant.

## Current design position

> Set with the merchant for George Keramidas ("THE CONCRETE ISSUE"), a fashion label and a makeup-brush line under one signature, Athens. Supersedes the Base substrate.

- Three worlds instead of one palette: neutral (Paper), fashion (Ink) and brushes (Blush), switched by `data-world` (see "GK system").
- Bodoni Moda headings, Host Grotesk body and UI, Geist Mono labels.
- Radius 0 everywhere, no shadows, 1px rules in the world's foreground colour.
- Calm, editorial motion with long expo ease-outs; a preloader, masked headline rises, plate wipes and marquee bands. All of it gated (see "Motion").

## Brand direction

> Once direction is set, this section is protected. Propose changes to the merchant before rewriting it.

- **Brand image:** One signature, two worlds: clothes cut like architecture and brushes made for precision, signed by hand in Athens.
- **Direction:** Austere and architectural, like raw concrete and a fashion editorial. Large serif headings in sentence case, an italic second line, mono labels and thin ruled cells carry the hierarchy; colour comes only from the two worlds (Ink for fashion, Blush for brushes) on a Paper ground. The handwritten signature (snippets/signature.liquid) is the logo and the one ornament. It avoids rounded corners, shadows, gradients, stickers, emoji and playful wobble.
- **Feelings → consequences:**
  - Precision → 1px rules, ruled header cells, tabular numerals, sharp corners.
  - Weight → Ink surfaces, Bodoni at display size (clamp 44 to 120px), giant light numerals 01 / 02.
  - Craft → the signature as the logo, the preloader "signing", italic Bodoni accents.
  - Calm → generous margins (20 / 32 / 48px), 4:5 image plates, slow expo motion with no bounce.
  - Duality → every page belongs to a world; the switch, the cart nudge and the Fold play Ink against Blush.

### Palette (theme settings; never hardcode hex in markup)

Paper #E4E2DC (neutral bg) · Ink #141414 (text on Paper/Blush, fashion bg, footer) · Chalk #F2F0EB (text, rules, buttons on Ink) · Blush #E5C3C6 (brushes bg) · Powder #F1E1E2 (brush plates) · Concrete #C9C6BF (fashion plates) · Graphite #5C5A55 (muted on Paper) · Stone #9A978F (muted on Ink) · Mulberry #5A4B4D (muted on Blush) · Sand #B8A88A (brand line on Ink only) · Oxide #9E2B25 (errors / sale on Paper and Blush; on Ink use Blush).
Contrast: Stone and Sand only on Ink; Mulberry only on Blush; Blush never as text on Paper.

### Type roles

- Headings: Bodoni Moda 400, sentence case. `type-display` (H1, clamp 44–120px, lh .95), `type-h2` (clamp 32–72px), `type-h3`, `type-numeral` (giant 01 / 02, aria-hidden).
- Body: Host Grotesk 16px / 1.6. `type-cta`: 600, 15px, uppercase, .06em (buttons, cells). `type-price`: 500, tabular-nums.
- `type-label`: Geist Mono 12px uppercase, NON-interactive labels only (category, world, counters).

## Styling system

> Architecture facts, not brand choices. These hold on every surface that edits this theme.

Tailwind CSS v4 is first-class here — in the theme and in the Canvas editor architecture that compiles it:

- Shared styling is Tailwind utility classes written directly in Liquid markup. `config/styles.css` is the single global authored stylesheet (`@import "tailwindcss" source(none)` plus explicit `@source` scans of `assets/*.js`, `blocks/`, `snippets/`, `templates/`, and `layout/`). CSS that utilities cannot express stays with its owning block in an inline `{% style %}` tag; the tag renders with the block, so those rules ship only on pages that render it, which is why the block must render at most once per page. `{% stylesheet %}` is never used.
- The full default Tailwind vocabulary — utilities, responsive prefixes, state variants, arbitrary properties — is available and is the default styling tool. Reach for standard Tailwind classes first; this file deliberately does not enumerate them.
- Use Tailwind's canonical candidate forms and shorthands. `tailwindcss canonicalize` can explain improvements, but its sorted output is not a formatting target. Preserve existing class order and Liquid interpolation boundaries when applying its recommendations.
- A Tailwind JIT compile runs on change: when theme source (`.liquid`, `assets/*.js`, `config/styles.css`) changes in the Canvas editor, Canvas/Sidekick recompiles the stylesheet, so any statically visible class in scanned sources ships in production CSS without manual registration.
- `@theme` tokens extend that vocabulary with token-derived utilities (`bg-surface`, `text-on-surface`, `rounded-button`, `ease-ui`). Prefer these over arbitrary values whenever a token exists.

## Token API

The design system has two token surfaces with different change mechanisms:

- **Public (settings-backed):** every custom property annotated “settings-backed” in the generated index. Theme Settings (`config/settings_schema.json`) drive these through the runtime bridge (`snippets/theme-styles.liquid`); the bridge renders after the compiled stylesheet, so the bridge value always wins. Change these through Theme Settings so the merchant sees and owns the choice; a competing value written in CSS is overridden at runtime.
- **Private (build-time):** every unannotated custom property in the index (spacing, shadows, easing, overlays, semantic colors, fixed radii). Change their initial values in `config/styles.css`.

Compiler and editing-surface constraints:

- `config/styles.css` is the global authored source of truth. Canvas/Sidekick compiles it after theme-source changes and persists generated `assets/styles.min.css`, which the storefront loads. Edit the source; never edit the generated asset. Block-owned selectors stay co-located in their block's single `{% style %}` tag so unrelated pages never load them.
- Change public tokens through Theme Settings and private tokens in `config/styles.css`. New `@theme` tokens and statically discoverable utility classes become available when Canvas/Sidekick recompiles the source.
- Classic Edit Code does not itself invoke the compiler. A source edit made only through that surface can leave the generated asset stale; use a compiler-backed workflow rather than editing `assets/styles.min.css`.

Promoting a private token to a setting (making it public):

1. Add the setting to `config/settings_schema.json` (respect the theme-settings cap in `AGENTS.md`).
2. Emit the property from the `:root` block in `snippets/theme-styles.liquid`, converting the setting value as needed.
3. Keep the schema default and the CSS initial value identical; in the theme repository, `spec:audit` fails when they diverge.
4. Update the generated token index — the property gains the settings-backed annotation.

## Hard constraints

> These hold regardless of brand direction. `AGENTS.md` carries the full rules.

1. **Use the theme’s real token names only.** The generated tokens section is the entire theme-token vocabulary; standard Tailwind utilities are fair game where no token applies. Never invent parallel token names, and never write raw palette values where a token exists.
2. **Change brand-wide values through the token API** (see above) — Theme Settings for public tokens, CSS token values for private ones, honoring the live-shop constraints — never by scattering arbitrary values through markup.
3. **Utility candidates must be statically visible.** Tailwind compiles with `source(none)`; use complete class names in scanned markup, schema values, literal mappings, or embedded LiquidDoc examples. Standalone Markdown is outside the scan. Select whole classes rather than assembling fragments; documented external presets use explicit layered base CSS instead of duplicate safelists.
4. **Canonicalize candidates, not class-list formatting.** Prefer canonical utilities over redundant, deprecated, or unnecessarily arbitrary equivalents. Keep the source order stable and apply only semantic canonicalizer recommendations, especially around Liquid output and control-flow tags.
5. **Contrast is non-negotiable:** 4.5:1 for body text, 3:1 for large text, and 3:1 for visual cues required to identify controls or states; adjust lightness until it passes while keeping the hue. The initial “Base Theme” may contain exceptions; whether debt or intentional, do not repeat or worsen them.
6. **Motion uses the easing tokens** and is gated behind `motion-safe:`; never bare `ease`.
7. **Commerce contracts stay intact:** Shopify money filters for prices, translation keys for user-facing strings, quantity rules, and checkout submitter names.

## Do / Don’t

> Base rules plus the GK rules. Follow both.

### Do

- Put `data-world="neutral|fashion|brushes"` on a region and use semantic utilities (`bg-surface`, `text-on-surface`, `text-on-surface-secondary`, `border-border`, `bg-plate`); the world remaps them.
- Use the primitive utilities (`bg-ink`, `text-sand`, `bg-powder`…) only where the brief fixes a colour regardless of world (plates, the footer's Sand line).
- Draw structure with 1px rules in the foreground colour (`border-border`) and ruled cells; keep radius 0.
- Use the shared pieces: `{% block 'product-card' %}`, `{% render 'world-switch' %}`, `{% render 'breadcrumb' %}`, `{% render 'marquee' %}`, `{% render 'signature' %}`.
- Respect `settings.show_prices` wherever a price renders, and `settings.free_shipping_threshold` wherever the threshold shows.
- Hide entrance states only through the motion API (`data-reveal…`), never with your own opacity:0 outside `html.gk-motion`.
- Keep targets ≥ 44px, inputs 16px, focus rings in the world's foreground (`outline-accent`).

### Don’t

- Don’t hardcode black, white or hex colours in markup; don’t use Blush as text on Paper or Stone / Sand off Ink.
- Don’t add shadows, rounded corners, gradients or decorative icons; don’t set headings in all caps.
- Don’t use Geist Mono for links or buttons.
- Don’t animate layout properties, bounce, rotate or overshoot; don’t hide essential information behind hover (hover effects only inside `(hover: hover)`).
- Card imagery zooms only by the shared 1.035 hover in the product card; don’t add other image hover transforms.
- Don’t add a second preloader, marquee engine or IntersectionObserver: extend assets/s-reveal.js.

## Component recipes

> How tokens combine for this shop’s components. Update a recipe when a component is restyled; add one when a new pattern is installed.

### Standalone text link

Use the public `link` block for ordinary standalone navigation. Keep links underlined with on-surface text, a secondary on-surface hover color, the accent focus outline, a 44px minimum block-axis target, and `active:scale-[0.97]` press feedback. Do not substitute it for command/form buttons, card overlays, menu links, or platform-owned links.

### Gift-card artwork

The standalone gift-card page is the sanctioned exception to the brandless substrate's no-ornament rule. Its single code-owned Plain material may use a token-derived gradient face, edge and glint highlights, a restrained card shadow, and a static dimensional tilt pose, with pointer-following motion and a hover lift only for fine pointers when motion is allowed. Keep identity, value, message, and metadata fully readable without motion. Do not reuse this decorative treatment on product or resource cards.

### Password invitation

Use one split-screen launch composition: editorial media and caption beside a restrained brand/message panel, with password entry as the primary action and opening updates as the quieter secondary action. Resolve media from the existing image block so a merchant-selected image wins over Brand cover art and the first-product fallback; when no image resolves, remove the media panel rather than leaving a vacant split. Keep both real Shopify forms in separate native dialogs, preserve a no-JavaScript password path, and never introduce alternate password designs or controls that select between them.

## GK system (worlds, shared pieces, motion)

### Worlds

- `[data-world]` rules live in `config/styles.css` (`@layer base`). Each world sets surface, surface-secondary, on-surface, on-surface-secondary, border (= foreground), plate, accent (focus), interactive, every button-* token, sale and compare, and paints its own background and text colour.
- `layout/theme.liquid` sets `<body data-world>` from `snippets/world-of.liquid` (product tags, collection all_tags, else neutral). The shipping strip and footer are fashion, the cart drawer neutral, the mobile sheet fashion with a brushes block.
- `snippets/world-of.liquid` prints the world: `{%- capture w -%}{% render 'world-of', of_product: product %}{%- endcapture -%}{%- assign w = w | strip -%}`.

### Shared pieces

- Product card: `{% block 'product-card', card_product: product, index: forloop.index0 %}{% endblock %}`; blank product → placeholder card (`world:` picks the plate). Params: sizes, eager, heading_tag, plate_class, class, attributes.
- Signature: `{% render 'signature', class: 'h-11 w-auto' %}` (role img, shop name) or `decorative: true` (aria-hidden).
- World switch: `{% render 'world-switch', current: page_world %}`. Breadcrumb: `{% render 'breadcrumb', product: product %}` / `collection:` / `page:`.
- Marquee: `{% render 'marquee', id: 'home-marquee' %}` (+ `class: 'text-sand'`, `items: 'A|B|C'`).
- Seal: `{% render 'gk-seal', id: 'cover-seal', class: 'bg-blush text-ink' %}`. Look ring and category index: see "Home" below.

### Motion

- Gate: inline script first in `<head>` adds `html.gk-motion` (and `gk-intro` for the preloader) only with JS, no reduced motion, no webdriver, not the editor, no `?motion=0`; `?motion=1` forces it. A 3 s safety net removes it unless `window.GK_MOTION_READY`.
- Engine: `assets/s-reveal.js` (`<s-reveal>` at the end of the layout). Attributes: `data-reveal="up|fade|plate|card|line|rule"`, `data-reveal-group="<variant>"` (children inherit, `--i` stagger, 70ms, capped at 6), `style="--d: .35s"` extra delay, `data-parallax`, `data-magnetic`, `data-gk-header`, `data-gk-progress`, `data-bag-cell` / `data-bag-count`.
- Event: `gk:intro-done` on document (also `html.gk-intro-done`, `window.GK_INTRO_DONE`) when the preloader parts, or at DOMContentLoaded.
- Styles: the unlayered "MOTION ENGINE STYLES" part of `config/styles.css`; every hidden state is under `html.gk-motion`. Easings `--ease-expo`, `--ease-line`, `--ease-inout`, `--ease-swell` (utilities `ease-expo`…).
- Button fill: `.gk-fill` (+ `.gk-fill-invert` on outline / transparent buttons) slides a fill up on desktop hover; `.gk-arrow` nudges 4px; `.gk-underline` draws an underline.

### Home (templates/index.liquid, part 2)

- Order: Cover → The Fold → marquee → Wardrobe ring → Fashion feature → Kit ring (`class: 'gk-shift'`) → Brushes feature → Index. Each region is a `container` with its own `data-world` (or a bespoke `looks-ring` block that owns its section); every one renders with an empty catalogue (placeholder cards, placeholder silhouettes, the `gk-cover.jpg` / `gk-story.jpg` files).
- Cover: Ink, 12 columns on desktop (copy 5, image 7 bleeding to the edge), the only `<h1>` of the page. The image is the LCP: its sizes `(min-width: 1024px) 58vw, 100vw` and file are mirrored by `snippets/lcp-preload.liquid`; change both together. Seal: `{% render 'gk-seal', id: 'cover-seal', class: 'bg-blush text-ink …' %}` (unique `id` per page).
- The Fold: `.gk-fold` grid; one signature drawn twice (`gk-fold-sign-a` Chalk over Ink, `gk-fold-sign-b` Ink over Blush, each clipped to its half) inside one `data-reveal="sign"`; the seam is `data-reveal="seam"`. Delays are the `--fold-d-*` custom properties (short on mobile, the §6 sequence from 1024px).
- Look ring: `{% block 'looks-ring', world: 'fashion'|'brushes', collection: …, auto_rotate: true, class: '' %}` with the header copy as the body (give the heading `id="looks-<world>-heading"`). It uses `gk-look-<handle>.png` cut-outs from Settings > Files, else the product image multiplied on the field. `.gk-ring` remaps the semantic tokens to `--look-bg` / `--look-fg`, so text, borders, buttons and focus inside follow the front look. JS: `assets/s-looks-ring.js` (commands `--prev`, `--next`, `--go` + `data-index`, `--pause`).
- Category index: `{% block 'menu-index' %}{% endblock %}` (setting `menu`, default main-menu): child links of each top link, then top links without children; counts use `data-count`.
- Mobile feature rows scroll horizontally (`snap-x`, cards `w-[78vw]`) and become grid items on desktop with `lg:contents`.
- Utilities win over component classes: on text / heading / overline / link blocks override their typography with important utilities (`font-mono!`, `text-[…]!`, `leading-none!`, `no-underline!`).

### Motion added in part 2

- Reveal variants: `data-reveal="left"` / `"right"` (slide from the inline start / end, 24px mobile, 64px from 768px, mirrored in RTL), `"sign"` (clip wipe left to right, 1.4 s), `"seam"` (1px line draws: scaleX on mobile, scaleY from 1024px).
- Counts: `<span data-count="12">12</span>` inside or on a revealed element counts up from 0 over 0.9 s (`s-reveal.js`, after the element's own delay).
- Per-letter overline: `<span class="gk-letters" aria-hidden="true">` with one `<span style="--l: n">` per character, plus an `sr-only` copy; plays at `html.gk-intro-done`.
- Two-worlds shift (§7): put `gk-shift` on a `looks-ring` that follows an Ink section; a CSS view timeline fades an Ink layer under its content and raises the `[data-shift-copy]` header only once the new colour has settled. Browsers without view timelines get the hard cut.
- Seal: `.gk-seal-ring` turns once every 24 s under `html.gk-motion`.

### Pages (part 3)

- Collection (`templates/collection.liquid`): world from `world-of`, `world-switch`, breadcrumb, `type-numeral` 01/02, H1, italic standfirst (`collection.description`, plain text, 40 words), mono count ("Soon" when the collection is empty). The category chips come from the main-menu children of the world's top collection link ("All" first, the current one `is-current`), with fallbacks when the menu has none. `{% render 'filters', …, chips: captured_nav, sticky: true %}` draws one ruled toolbar (chips | count | FILTER | SORT) that sticks under the header (`top-[60px] lg:top-14`). The `<form>` is `class="contents"` and the `collection-grid` partial sits outside it (cards carry their own quick-add forms) but inside `s-live-form`, which still owns it. Grid: `ul.gk-grid`, 2 columns, 3 from 1024px, 24 per page.
- Product (`templates/product.liquid`): mobile world switch, gallery `lg:col-span-7` (stacked on desktop, snap swipe with a `[data-gallery-index]` "01 / 03" counter on mobile), info `lg:col-span-5` sticky at `--sticky-top` (set by `s-reveal.js` from `[data-sticky-info]`'s height). Title block: one bordered box with ruled rows (CATEGORY | WORLD, one row per option with `option_type: 'chips'`, quantity, the 56px ADD TO BAG — price button, SIGNED). Multi-variant products open with no variant chosen (`selection_made: false`, empty `input[name=id]`, button reads "Select a size" and is disabled; a `<noscript>` select keeps the no-JS path). Then delivery line, `details.gk-acc` accordion, the "From the other world" band (a second container with the other world's `data-world`, 2 cards), recommendations, and the mobile add bar `.gk-sticky-bar` (shown when `[data-sticky-anchor]` has scrolled past and the footer is not in view: `html[data-gk-sticky]`). Size guide: `<dialog id="size-guide">` (EU table in `product.size_guide_table_html`), only when an option is named size.
- Variant chips (`blocks/variant-picker.liquid`, `option_type: 'chips'`, schema style "Chips"): 48px square radios; sold-out values are `disabled aria-disabled="true"`, muted, with a diagonal line and an sr-only "(Sold out)". `selection_made: false` leaves every value unchecked.
- Recommendations: `<s-recommendations data-url="{{ routes.product_recommendations_url }}?product_id=…&limit=4&intent=related">` wraps `{% partial 'product-recommendations' %}`; `assets/s-recommendations.js` fetches that partial and applies it, unless `[data-recommendations-ready]` is already there. The region stays empty when nothing comes back.
- Cart page and drawer: always neutral. Page: serif "Bag" + count, `.gk-ship-page` 10-segment bar with €0 / threshold ticks (`settings.free_shipping_threshold`; only with `settings.show_prices`), lines (`cart-line-item`, text Remove), one-world nudge in the other world's colours, sticky summary with a 56px Ink CHECKOUT, empty state with two world cells.
- Story (`page.story`), page, contact: neutral, `max-w-[64ch]`. Body copy is `.gk-prose` (serif h2 on a rule, italic pull-quote blockquote, ruled tables); `.gk-prose-ruled` adds a closing rule (and drops the rule above a leading h2). Story: `gk-story.jpg` fallback in a `data-parallax` plate, signature sign-off. Contact: ruled label | field rows, 48px fields with 16px text.
- 404: H1 "This page was never signed." and two link blocks (Fashion Ink, Brushes Blush) with 01/02 numerals.
- Search: big ruled query field, the same toolbar, product results as product cards (4 columns on desktop), other result types as ruled rows, world cells when there is no query or no result. List-collections: cards on the world plate (Concrete / Powder / Paper), mono world + count ("Soon" when 0).
- Footer: last row is the full-width `gk-logo` lockup in `data-reveal="sign"` with `{% render 'gk-seal', id: 'footer-seal', … }` beside it.
- Password: lockup, square Ink buttons, square dialogs, signature. Its layout has no motion gate, so do not put `data-reveal` there.
- `snippets/lcp-preload.liquid`: each template sets `lcp_sizes` and `lcp_widths` to its first image's exact `sizes` and `widths`; change both sides together.

### Motion added in part 3

- Keyed reveals: `.gk-in` (rise and fade) and `.gk-in-rule` (rule draws, scaleX from the inline start) wait for their nearest `[data-reveal]` ancestor to become `.is-in`, delayed by `--d0` (default .25s) + `--r` × 110ms. Use them inside partials: content that a partial swaps must not carry `data-reveal` itself (the MutationObserver would animate it again).
- Title block rules draw (`gk-in-rule`) and its rows rise in order; the gallery comes from the left and the info from the right (`data-reveal="left|right"`).
- Grids: `ul.gk-grid > li[data-reveal="left|right"]` alternates by row with `--i` = column; below 1024px they rise instead; card images settle from scale 1.04.
- Free-shipping segments fill one by one on the cart page (`.gk-ship-page .gk-seg`). Accordion bodies rise when opened (`.gk-acc[open] > .gk-acc-body`).
- Header progress (`data-gk-progress`) is on for product and story; the story image is `data-parallax`.

### Review fixes (after parts 1-3)

- Header mark: `blocks/logo.liquid` renders the handwritten signature by default (`h-8` on phones, `h-11` from 1024px), as the brief asks ("one signature"). Its `mark` setting (Signature / GK lockup) can switch the header to the lockup (desktop) and monogram (phones); the lockup's home is the footer's last row and the seal. A logo image still overrides both.
- Breadcrumb: one line in the 14px body face; earlier crumbs keep their width and the current page truncates. Callers pass no type class.
- Product card: the quick-add form is `mt-auto` and `li > .gk-card` fills its grid cell, so ADD TO BAG buttons share the row's bottom edge. Its accessible name is the visible "Add to bag" plus an sr-only ", {title}" (WCAG 2.5.3), never an aria-label. Same in the look-ring card.
- Display prices use `money_without_trailing_zeros` (cards, look ring, product price, ADD TO BAG — price, sticky bar); cart lines and subtotal keep `money`.
- Home: every region aligns to `px-margin` (no `max-w-page` on the home page); regions with left/right slide-ins carry `overflow-x-clip`.
- Static marquee (motion off): one centred line, the first phrase pair below 1024px and the whole round without its closing dash above.
- The marquee pause ("Pause the moving text") also pauses the seal's turning text. Under reduced motion the look-ring colour change takes 0.15s.
- Free shipping: the threshold divides through `at_least: 1`, so a threshold of 0 reads as unlocked instead of a Liquid error.
- Filter toolbar: the first cell starts at the page margin; on search the count cell fills the bar, so FILTER / SORT end at the edge.
- Desktop header: the last nav cell has no closing rule (open ground up to the logo cell).
- The /collections list follows the main menu: Fashion and its children, then Brushes and its children.

## Maintaining this file

- **Update** the generated token index when custom properties or `@layer components` classes are added, removed, or renamed; value-only changes never touch it. In the theme repository, `pnpm run design:generate` syncs the marked section; without that tooling, mirror the name changes manually.
- **Grow** the authored layer when global styles change or merchant preferences emerge. Record new dislikes as Don’t rules immediately.
- **Guard:** An out-of-date `DESIGN.md` is worse than none. If the generated tokens section and the theme source disagree, the source is right — update before designing.
