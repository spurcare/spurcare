# George Keramidas: design system (v3, "Aegean & Bougainvillea")

Fashion and make-up brushes from Athens. Feeling: happy, sunny, confident. The site is light and colourful; there is no black and no dark section.
Base theme: **Fabric** (Shopify Horizon family, free). Its color schemes, fonts and blocks carry these values.

## Color: the 3-colour rule

Two colours build the atmosphere, the third makes the details stand out (the rule from the client's reference video; the colours themselves were chosen for this brand, not taken from the video).

| Token | Value | Role |
| --- | --- | --- |
| `ivory` | `#FFF7EE` | Base, ~60%. Page and section backgrounds ("Marble Ivory", Athenian whitewash). |
| `cobalt` | `#2340B8` | ~30%. All text, the logo, primary buttons, announcement bar, Fashion tile, borders, icons ("Aegean Cobalt"). Replaces black. |
| `pink` | `#FF5C9D` | Accent, ~10%. The logo sparkle, heading underlines, small dots and stars, sale/new markers as shapes, focus ring ("Bougainvillea", lipstick pink). |

Tints, derived from the three (not new colours):

| Token | Value | Role |
| --- | --- | --- |
| `white` | `#FFFFFF` | Cards, product image plates, inputs, drawers. |
| `blush` | `#FFE3EE` | Brushes world sections, hero art panel, badges with cobalt text (pink on ivory). |
| `cobalt-85` | `#445BC0` | Secondary text, captions, placeholders. |
| `cobalt-15` | `#DEDCE6` | Hairline borders, dividers. |
| `cobalt-deep` | `#1D3497` | Hover state of cobalt buttons. |

Rules:
- Pink is never used for text, and nothing small is written on pink (2.9:1 at best). Pink is a shape, a line or a large fill behind big type only.
- Cobalt on ivory 7.9:1, on white 8.4:1, on blush 7.0:1; ivory on cobalt 7.9:1; cobalt-85 on ivory 5.7:1 and on blush 5.0:1. All pass AA for body text.
- Fashion world: ivory surfaces, cobalt tiles. Brushes world: blush surfaces. Same cobalt type and pink accent in both.
- Success `#1F7A4D` (5.0:1 on ivory), error `#C42B3B` (5.3:1). Warnings: blush fill with cobalt text.

Shopify color schemes (Fabric): scheme 1 ivory/cobalt (default), scheme 2 white/cobalt (cards, drawers), scheme 3 blush/cobalt (Brushes, hero art), scheme 4 cobalt/ivory (announcement bar, Fashion tile, footer band). Primary button: cobalt fill, ivory text. Secondary button: cobalt outline.

## Typography

- Every font on the site must cover Greek (the client is Greek; Bricolage Grotesque, DM Sans and Fraunces do not).
- Headings: a heavy, slightly condensed grotesque that echoes the logo. Weight 800, tracking -2%, line height 0.95. Pick from Shopify's font library when applying (candidates with Greek: Roboto Flex at a narrow width, Fira Sans Condensed, Commissioner).
- Body and UI: Inter (has Greek), 400 and 600, 16px minimum, line height 1.5, lines 60–75 characters.
- Labels: body font, 700, uppercase, tracking 8%, 12–13px. No monospace.

Scale (desktop / mobile): 72/44 display, 48/34 h2, 32/26 h3, 22/20 h4, 18 lead, 16 body, 13 label, 12 small.

## Spacing

8px base: 4, 8, 12, 16, 24, 32, 48, 64, 96, 128. Section padding 96px desktop, 64px mobile. Content width 1360px, text width 680px. Page margin 48px desktop, 20px mobile.

## Shape and depth

- Radius: 12px inputs and small cards, 20px large cards, tiles and images, full pill for buttons and badges.
- No drop shadows, except one soft shadow on drawers and popovers: `0 12px 40px rgb(35 64 184 / 0.14)`.
- Borders 1px `cobalt-15`; 2px cobalt for focused or selected states and framed blocks.

## Components

- Buttons: pill, 48px tall, 24px side padding, 700 weight. Primary = cobalt fill + ivory text; hover = cobalt-deep. Secondary = 2px cobalt outline; hover = blush fill. Quiet = underlined cobalt link. Focus = 3px pink ring with 2px offset. Disabled = cobalt-15 fill, cobalt-85 text.
- Links: cobalt, underline on hover, 2px offset.
- Inputs: white, 12px radius, 1px cobalt-15 border, 2px cobalt border on focus.
- Heading highlight: one phrase per page may get a pink underline bar behind its lower part (as in "Two worlds.").
- Product card: white plate, 20px radius, title in body font 600 16px, a "New" or "Best seller" pill (blush fill, cobalt text) top-right, quick add as a secondary pill. Prices hidden for the demo.
- Header: ivory, logo centred, Fashion / Brushes left, search and bag right, cobalt announcement bar above with a pink sparkle between messages.
- Category tiles: Fashion = cobalt tile with ivory text, Brushes = blush tile with cobalt text.
- Footer: cobalt with ivory text, newsletter input in white, a large logo in ivory with the pink sparkle.

## Imagery and icons

- Photos bright and daylight: whitewashed walls, blue doors and sea, bougainvillea, models smiling or in motion; make-up brushes on ivory or blush. Avoid concrete greys and night shots.
- Icons: the theme's line icons at 1.5px stroke, cobalt. No emoji. The four-point sparkle is the brand ornament.

## Logo

To be designed in Canva (the client's request). Brief: "george keramidas", fashion and make-up brushes from Athens, happy and confident, in cobalt `#2340B8` on ivory `#FFF7EE` with one pink `#FF5C9D` detail; must work in one line for the header, stacked for the hero and footer, and as a small square icon for the favicon. Rejected so far: the GK seam monogram (v1, too dark), and the Bricolage "sparkle i" wordmark (option C).

## Alternatives shown to the client

- "Raspberry & Lemon": blush `#FFEFEA`, raspberry `#B0124E`, lemon `#FFD84A`.
- "Aqua Splash & Coral": aqua mist `#F1FAFA`, deep lagoon `#0C4A57`, coral `#FF6F61`, with Pantone's 2027 Colour of the Year, Aqua Splash (about `#85CED1`).

## Files here

- `palettes.png`: the three palettes and logo C as shown to the client.
- `palettes.html`: the source of that image. It loads Bricolage Grotesque, DM Sans and Inter from a `fonts/` folder next to it (Google Fonts, OFL); download them to re-render.
