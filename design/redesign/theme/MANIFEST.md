# Redesign theme export

This folder is a text export of the redesigned working theme. It holds only the files
that differ from the original Fabric theme the redesign started from. 43 of the 45
files are byte-for-byte copies of what Shopify stores. The other two differ only in
form (see Notes). The export itself changed nothing on Shopify.

- Theme: `gid://shopify/OnlineStoreTheme/206029488463` ("Fabric", Fabric 4.5.0, unpublished)
- Exported: 2026-12-13, updated the same day after theme commit 95555873 (11 files),
  after theme commit d1108f52 (15 files, logo v2, see below) and after theme commit
  04b90597 (9 files, logo v2 QA fixes, see below)
- 45 text files: 20 new design files, 1 leftover template, 23 changed Fabric files
  and `AGENTS.md` (touched, change not shown)
- 7 binary files (6 web fonts and 1 icon) are listed below but not exported
- No removed Fabric files were found (this cannot be fully proven, see below)

## How "changed" was decided

The live theme (`gid://shopify/OnlineStoreTheme/206002487631`) is not Fabric. It is
a separate custom theme ("New Theme"). It shares 84 file paths with the working theme,
and none of those 84 files are identical. Comparing against it would mark nearly
everything as changed, so it was not used as the baseline.

The baseline is the original Fabric install instead. Shopify's file timestamps show
which files were created or edited after the theme was installed
(2026-12-12 19:48 UTC). That list was checked against Shopify's public source for
Horizon 4.5.0, which Fabric is built on. For assets, snippets and layout, every file
not listed here matches Horizon exactly. Fabric ships its own config, locale and
template files, so for those the timestamps are the only evidence.

## New files (21: 20 design files and 1 leftover)

- assets/gk-favicon.svg
- assets/gk-logo.css
- assets/gk-motion.css
- assets/gk-motion.js
- assets/gk-site.webmanifest
- assets/gk-theme.css
- assets/gk-ui.js
- blocks/gk-trust-badges.liquid
- sections/gk-category-duo.liquid
- sections/gk-complete-look.liquid
- sections/gk-product-picks.liquid
- sections/gk-trust.liquid
- snippets/gk-fonts.liquid
- snippets/gk-free-shipping.liquid
- snippets/gk-head-icons.liquid
- snippets/gk-logo-svg.liquid
- snippets/gk-motion-body.liquid
- snippets/gk-motion.liquid
- snippets/gk-tokens.liquid
- snippets/gk-ui.liquid
- templates/product.gk-restore.json (leftover temporary template, not part of the
  design; delete it in the admin)

## Changed Fabric files (23, plus AGENTS.md)

- AGENTS.md (every theme commit re-touches it; last at 23:33:10 UTC with commit
  04b90597. It contains nothing from the redesign: its content still matches the mirror,
  MD5 5fae47f2a681b46c0f76f93a92a4e2e2. There is no Horizon original to compare with)
- blocks/_header-logo.liquid
- blocks/logo.liquid
- config/settings_data.json
- config/settings_schema.json
- layout/password.liquid
- layout/theme.liquid
- locales/el.json
- locales/en.default.json
- sections/footer-group.json
- sections/header-group.json
- snippets/cart-drawer.liquid
- snippets/cart-products.liquid
- snippets/filter-remove-buttons.liquid
- snippets/meta-tags.liquid
- snippets/sorting.liquid
- templates/404.json
- templates/cart.json
- templates/collection.json
- templates/index.json
- templates/page.json
- templates/password.json
- templates/product.json
- templates/search.json

## Logo v2 (theme commit d1108f52, 2026-12-13)

The approved logo, «Πινελιά 2 · Ελεύθερη πινελιά» in its Latin form (GIORGOS above
KERAMIDAS, a berry brush stroke on the K). The drawing comes unchanged from
`design/logo-final/svg/`. The commit saved 15 files:

- New: assets/gk-favicon.svg, assets/gk-logo.css, assets/gk-site.webmanifest,
  snippets/gk-head-icons.liquid, snippets/gk-logo-svg.liquid
- Changed: assets/gk-motion.css, blocks/_header-logo.liquid, blocks/logo.liquid,
  config/settings_data.json, config/settings_schema.json, layout/password.liquid,
  layout/theme.liquid, snippets/gk-motion-body.liquid, snippets/meta-tags.liquid,
  templates/password.json

The 12 `gk2-*.png` images the theme uses (logo PNGs, favicons, app icons, share image)
are in Shopify's Content > Files, not in the theme, so they are not in this export.
Their sources are in `design/logo-final/`. The CSS is in `assets/gk-logo.css` rather
than in `{% stylesheet %}` tags, like every other GK file: the theme preview did not
pick up new `{% stylesheet %}` rules, and the explicitly loaded asset works everywhere.

## Logo v2 QA fixes (theme commit 04b90597, 2026-12-13)

Fixes from an independent QA pass. The drawing is unchanged. The commit saved 9 files:

- New: assets/gk-favicon.ico (binary, not exported, see below)
- Changed: assets/gk-logo.css (header clear space: the top row gets 1.25rem padding from
  750px), blocks/_header-logo.liquid and blocks/logo.liquid (hidden label "Giorgos
  Keramidas", the name the logo shows), config/settings_data.json (favicon ->
  gk2-favicon-32.png), layout/password.liquid and layout/theme.liquid (icon links after
  meta-tags; on the password page gk-logo.css moved after them too),
  snippets/gk-head-icons.liquid (ICO link), templates/password.json (logo 40px tall on
  phones: custom_mobile_size true, unit_mobile pixel, pixel_height_mobile 40)

## Tab icon fix (theme commit 19cd275b, 2026-12-13)

- Changed: snippets/gk-head-icons.liquid (MD5 f9471e59f36681edc043c45f944d5160). It now
  follows the kit's head spec: the ICO (sizes=32x32), the SVG, the apple-touch icon and
  the manifest. The 16/32/48 PNG rel="icon" links are gone, because Chromium picks an
  exact-size PNG over the SVG, so the SVG's dark-mode tile never showed.

## Binary files not exported (7)

All are new. Sizes are in bytes.

- assets/gk-favicon.ico (4,058; theme commit 04b90597). It is the logo kit's
  `design/logo-final/favicon/favicon.ico`, byte for byte (MD5
  309abf1033506d92ce1cfc8a82588958, the same as Shopify's stored checksum).

Web fonts:

- assets/gk-manrope-var-greek.woff2 (9,268)
- assets/gk-manrope-var-latin.woff2 (24,532)
- assets/gk-noto-serif-display-400-greek.woff2 (9,732)
- assets/gk-noto-serif-display-400-latin.woff2 (14,348)
- assets/gk-noto-serif-display-400i-greek.woff2 (10,496)
- assets/gk-noto-serif-display-400i-latin.woff2 (16,028)

## Removed files

None found. This cannot be fully proven: Shopify's timestamps only cover files that
still exist. For assets, snippets and layout the file paths match Horizon.

For reference only: 91 files exist in the live theme but not in the working theme.
They belong to the other theme, so they were never part of Fabric and were not
removed by the redesign:

DESIGN.md, assets/cart-feedback.js, assets/icon-arrow-right.svg, assets/icon-check.svg,
assets/icon-chevron-down.svg, assets/icon-tag.svg, assets/icon-trash.svg,
assets/icon-x.svg, assets/live-region.js, assets/page-view-event-init.js,
assets/quantity-rules.js, assets/s-cart.js, assets/s-dialog.js, assets/s-gift-card.js,
assets/s-live-form.js, assets/s-localization-dropdown.js, assets/s-looks-ring.js,
assets/s-marquee.js, assets/s-mobile-nav.js, assets/s-nav-dropdown.js,
assets/s-notification.js, assets/s-predictive-search.js, assets/s-product-form.js,
assets/s-product-image-zoom.js, assets/s-quantity-selector.js,
assets/s-recommendations.js, assets/s-reveal.js, assets/s-variant-picker.js,
assets/s-video.js, assets/s-view-event.js, assets/styles.min.css,
assets/view-transition.js, blocks/basic-menu.liquid, blocks/card.liquid,
blocks/container.liquid, blocks/footer.liquid, blocks/gift-card.liquid,
blocks/header.liquid, blocks/heading.liquid, blocks/link.liquid,
blocks/looks-ring.liquid, blocks/main-menu.liquid, blocks/menu-index.liquid,
blocks/overline.liquid, blocks/pagination.liquid, blocks/predictive-search.liquid,
blocks/quantity-selector.liquid, blocks/richtext.liquid, config/styles.css,
locales/es-ES.json, locales/es-ES.schema.json, snippets/breadcrumb.liquid,
snippets/cart-discount-code.liquid, snippets/cart-discount-list.liquid,
snippets/cart-line-item.liquid, snippets/command-polyfill.liquid,
snippets/drawer.liquid, snippets/filter-group.liquid, snippets/filter-value.liquid,
snippets/filters.liquid, snippets/gk-logo.liquid, snippets/gk-monogram.liquid,
snippets/gk-seal.liquid, snippets/import-map.liquid, snippets/lcp-preload.liquid,
snippets/marquee.liquid, snippets/mobile-nav-drawer.liquid,
snippets/notification-host.liquid, snippets/placeholder-texture.liquid,
snippets/preloader.liquid, snippets/signature.liquid, snippets/skip-link.liquid,
snippets/sr-announcer.liquid, snippets/standard-actions-config.liquid,
snippets/theme-scripts.liquid, snippets/theme-styles.liquid, snippets/world-of.liquid,
snippets/world-switch.liquid, templates/404.liquid, templates/article.liquid,
templates/blog.liquid, templates/cart.liquid, templates/collection.liquid,
templates/index.liquid, templates/list-collections.liquid,
templates/page.contact.liquid, templates/page.liquid, templates/page.story.liquid,
templates/password.liquid, templates/product.liquid, templates/search.liquid

## Notes

- `config/settings_data.json` is saved pretty-printed (9,307 bytes), the way the theme
  file tools show it. Shopify stores the same data in compact form (7,833 bytes).
  Shopify's stored checksum is reproduced with `jq -cj . | sed 's#/#\\/#g'`
  (compact JSON, no trailing newline, every `/` written as `\/`), so the content is
  identical. Plain re-compacting is not enough.
- `templates/product.gk-restore.json` was not visible in the theme file tools, so it
  was read through the Shopify Admin API. This copy starts with a 9-line comment
  header that is not in Shopify's stored file. From line 10 on (`tail -n +10`) it
  matches Shopify's stored checksum exactly.
- Privacy check: no email addresses, API keys or tokens were found in the exported
  files, so nothing was redacted.
- MD5 check: 43 files match Shopify's stored MD5 as they are. The two files above
  match after the steps described. The 11 files changed in theme commit 95555873
  were checked again by MD5 against the theme after that commit. The 15 files saved
  in theme commit d1108f52 were checked against Shopify's stored MD5 after that
  commit (settings_data.json through the compact form above). The 9 files saved in
  theme commit 04b90597 were checked the same way after that commit: the 8 text files
  here match, and the ICO matches the kit file named above.
