# Giorgos Keramidas logo kit

Final logo: concept **«Πινελιά 2 · Ελεύθερη πινελιά»** (p2-eleftheri), **Latin version**. The free letters G and K are
joined by one brush stroke that starts inside the G, passes behind the stem of the K and becomes its leg. The same brush
leg appears on the K of the wordmark.

Everything here is derived from the approved drawing
(`design/logo-v2/concepts-r2/p2-eleftheri/build.py`). Nothing was redrawn. The build checks the colour files against the
approved SVGs and they are identical, path for path and viewBox for viewBox.

## Folders

| Folder | What it holds |
|---|---|
| `svg/` | 4 lock-ups × 4 colourways (16 files), plus the 3 small-size tiles. Plain `<path fill d>` files only, upper-case hex, `role="img"`, `aria-label="Giorgos Keramidas"`. |
| `png/` | Every SVG at 512, 1024 and 2048 px wide. Transparent background, height taken from the viewBox. |
| `favicon/` | `favicon.ico` (16 + 32 + 48), `favicon-16/32/48.png`, `favicon.svg` (switches to the dark tile in a dark browser theme), `apple-touch-icon.png` (180), `icon-192.png`, `icon-512.png`, `icon-maskable-512.png`, `site.webmanifest`. |
| `social/` | `og-image-1200x630.png`, `avatar-1080.png` (ivory), `avatar-dark-1080.png` (espresso). |
| `brand-sheet/` | `brand-sheet.html` / `.pdf` (8 A4 landscape pages) / `.png`: the client guide, in Greek. `fonts/` holds the two site fonts it uses (OFL). |
| `build/` | The scripts that make all of the above, and `fonts/` with Ysabeau Office (OFL), which the wordmark is built from. |

## File names

`giorgos-keramidas-<lock-up>-<colourway>.svg` and `…-<width>.png`

| Lock-up | Is | Ratio |
|---|---|---|
| `horizontal` | GIORGOS small above KERAMIDAS. The primary logo. | 6.13 : 1 |
| `horizontal-compact` | KERAMIDAS only. | 9.79 : 1 |
| `stacked` | The GK monogram above the wordmark. Here the wordmark's K leg is espresso, so the lock-up has one berry stroke. | 1.99 : 1 |
| `monogram` | The free GK mark. The file is a square (the source frame) with the 1.43 : 1 mark centred in it. The mark is 91 % of the file's width. | 1 : 1 file |

| Colourway | Letters | Stroke | Use on |
|---|---|---|---|
| `-colour` | espresso `#2B2220` | berry `#7A2E44` | ivory, white, light backgrounds |
| `-colour-on-dark` | ivory `#FAF6F1` | dusty rose `#D9A9A0` | espresso and dark backgrounds |
| `-mono-dark` | `#2B2220` | same | one-ink print, stamps, foil and blind embossing |
| `-mono-white` | `#FFFFFF` | same | dark backgrounds, calm dark areas of photos |

**One-colour construction.** In the monogram (on its own and inside `stacked`), the stroke stops short of the K's stem
and continues after it. This 3.2-unit knock-out gap is part of the approved drawing, so in one colour the stroke still
reads as passing behind the stem and never merges with the K. The mono files are the union of the same shapes, and the
gap is kept. In the wordmark, the K's brush leg butts against the arm and stem. In the mono files it is merged with the
K into one outline.

Tiles (16–48 px only): `monogram-tile` is an espresso tile with the letters cut out and a dusty-rose stroke, for light
tabs and pages. `monogram-tile-dark` is an ivory tile with a berry stroke, for dark tabs. `monogram-tile-mono` is one
colour. The cut-out letters show whatever is behind them.

## Which file where

| Place | File | Size |
|---|---|---|
| Site header, desktop | `svg/giorgos-keramidas-horizontal-colour.svg` | about 40 px tall (≈ 245 px wide) |
| Site header, mobile | `svg/giorgos-keramidas-horizontal-compact-colour.svg` | about 20 px tall (≈ 196 px wide) |
| Footer on espresso | `svg/giorgos-keramidas-horizontal-colour-on-dark.svg` (or `stacked-colour-on-dark`) | 40 px tall or more |
| Emails, invoices | `png/giorgos-keramidas-horizontal-colour-1024.png`, shown at 240–300 px wide | |
| Favicon | `favicon/favicon.ico`, `favicon/favicon.svg` | |
| Home-screen / app icon | `favicon/apple-touch-icon.png`, `icon-192.png`, `icon-512.png`, `icon-maskable-512.png` via `site.webmanifest` | |
| Social profile picture | `social/avatar-1080.png` (or `avatar-dark-1080.png`) | |
| Link preview (Open Graph) | `social/og-image-1200x630.png` | |
| Print, one ink, foil | `svg/…-mono-dark.svg` | |

Head tags, with the files at the site root:

```html
<link rel="icon" href="/favicon.ico" sizes="32x32">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="manifest" href="/site.webmanifest">
<meta property="og:image" content="https://…/og-image-1200x630.png">
```

On Shopify (the redesigned Fabric theme, see `design/redesign/DESIGN.md`, section Logo), the icons are wired like this:

- `favicon.ico` and `favicon.svg` are theme assets (`assets/gk-favicon.ico`, `assets/gk-favicon.svg`), linked from
  `snippets/gk-head-icons.liquid` with the two tags above. There are no PNG `rel="icon"` links: Chromium prefers an
  icon whose declared size matches exactly, so a 16 or 32 px PNG would win over the SVG and its dark-mode tile.
- `apple-touch-icon.png`, `icon-192.png`, `icon-512.png` and `icon-maskable-512.png` are in Content > Files
  (as `gk2-*.png`). The apple-touch link uses the 180 px file; never point it at a 32 px image.
- `site.webmanifest` is `assets/gk-site.webmanifest`, with the icon `src` values changed to the Files CDN URLs.
- The theme's Favicon setting holds `favicon-32.png` (`gk2-favicon-32.png`). The theme outputs it at 32 × 32, so it
  is not resampled; only the gift card template still uses it.

On any other host, put the files in the site root (or `assets/`) and use the tags above. If a host refuses the
`.webmanifest` extension, rename the file to `manifest.json`; the content stays the same. The icon `src` paths in the
manifest are relative to the manifest, so keep the files in the same folder.

The favicon PNGs and the ICO are the tile with its letters filled ivory (`#FAF6F1`). Otherwise the drawing is the same.
A raster favicon cannot follow the browser theme, and cut-out letters would disappear on a dark tab. `favicon.svg`
keeps the cut-out letters and switches to the dark tile itself.

## Clear space

- **Horizontal, compact, stacked:** X = the cap height of KERAMIDAS on every side. X is 54 % of the horizontal's height
  (≈ 22 px at a 40 px header), 97 % of the compact's height (≈ 19 px at 20 px), and 8.9 % of the stacked width.
- **Monogram:** a quarter of the mark's width on every side. That is 25 % of the GK width, or 22.7 % of the square
  file's width. The file's own frame is not the clear space.

## Minimum sizes (width)

| Lock-up | Screen | Print |
|---|---|---|
| Horizontal | 160 px | 40 mm |
| Horizontal compact | 100 px | 25 mm |
| Stacked | 160 px | 40 mm |
| Monogram (the GK mark itself; the square file is 10 % wider) | 48 px | 12 mm |
| Below 48 px | the tile (`…-monogram-tile*`), 16–48 px | |

The horizontal and stacked minimums went up from 120 px / 30 mm to 160 px / 40 mm after checking real renders. At
120 px GIORGOS is about 4 px tall and turns to grey. At 160 px it is about 5.4 px and reads. For foil or blind
embossing, use the monogram at 20 mm or more and ask the printer for a proof. The 3.2-unit gap is 0.43 mm at 20 mm.

## Colours

| | HEX | RGB | CMYK (approx., ISO Coated v2) | Contrast |
|---|---|---|---|---|
| Espresso | `#2B2220` | 43 34 32 | 69 69 64 74 | 14.4:1 on ivory |
| Berry | `#7A2E44` | 122 46 68 | 29 83 40 46 | 8.5:1 on ivory; 1.7:1 on espresso (never on dark) |
| Ivory | `#FAF6F1` | 250 246 241 | 2 3 6 0 | 14.4:1 on espresso |
| Dusty rose | `#D9A9A0` | 217 169 160 | 13 38 31 4 | 7.5:1 on espresso; 1.9:1 on ivory (never on ivory) |
| White | `#FFFFFF` | 255 255 255 | paper | 15.5:1 on espresso |

The contrast figures use WCAG relative luminance. The CMYK values come from an sRGB → ISO Coated v2 (ECI)
relative-colorimetric conversion with black-point compensation. They are approximate, so ask the printer for a proof.
No Pantone references are given.

Fonts: Ysabeau Office is used only inside the logo, and it is already outlined. The site uses Noto Serif Display for
headings and Manrope for text. All three are under the SIL Open Font License.

## Regenerate

```sh
cd build && ./build.sh
```

| Step | What it does |
|---|---|
| `make_svgs.py` | Imports the approved `build.py` and `logo-v2/tools/gk.py`, rebuilds the geometry, fails if it differs from the approved SVGs, writes `svg/` and `favicon/favicon.svg`. |
| `render.js` | Chromium via Playwright: PNG exports, favicons at deviceScaleFactor 1, icons, social images. |
| `make_icons.py` | ICO from the exact PNG renders, manifest, opaque icons saved as RGB. |
| `brand_sheet.py`, `render_sheet.js` | The Greek brand sheet → PDF (A4 landscape) and PNG (deviceScaleFactor 2). |
| `verify.py` | SVG rules and fills, PNG sizes, transparency and colours, ICO frames, manifest, icon and social placement, PDF pages. |
| `contact.js` | A QA contact sheet in the scratch folder. It is not a deliverable. |

Requirements:

- Python 3 with fontTools, uharfbuzz, skia-pathops, Pillow and pypdf.
- Node with Playwright (Chromium).
- The wordmark font is read from `build/fonts`, which `GK_FONTS` overrides.
- Intermediate files go to `build/.scratch/` (git-ignored); `$LOGO_SCRATCH` overrides it.
- The approved drawing is read from `../logo-v2/` relative to this folder, so the kit rebuilds in any checkout.
- CMYK: `brand_sheet.py` recomputes it when the ISO Coated v2 ICC profile is installed
  (`/usr/share/color/icc/ISOcoated_v2_eci.icc`) and checks it against the stored values; without the profile it uses the stored values.
