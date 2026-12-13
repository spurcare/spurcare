# Redesign theme export

This folder is a text export of the redesigned working theme. It holds only the files
that differ from the original Fabric theme the redesign started from. Files are copied
byte for byte from Shopify. Nothing on Shopify was changed.

- Theme: `gid://shopify/OnlineStoreTheme/206029488463` ("Fabric", Fabric 4.5.0, unpublished)
- Exported: 2026-12-13
- 36 text files: 16 new, 20 changed Fabric files
- 6 binary font files are listed below but not exported
- No Fabric files were removed

## How "changed" was decided

The live theme (`gid://shopify/OnlineStoreTheme/206002487631`) is not Fabric. It is
a separate custom theme ("New Theme"). It shares 84 file paths with the working theme,
and none of those 84 files are identical. Comparing against it would mark nearly
everything as changed, so it was not used as the baseline.

The baseline is the original Fabric install instead. Shopify's file timestamps show
which files were created or edited after the theme was installed
(2026-12-12 19:48 UTC). That list was checked against Shopify's public source for
Horizon 4.5.0, which Fabric is built on. The assets, snippets and layout files match
Horizon exactly, except for the files listed here, and the file paths match too.

## New files (16)

- assets/gk-motion.css
- assets/gk-motion.js
- assets/gk-theme.css
- assets/gk-ui.js
- blocks/gk-trust-badges.liquid
- sections/gk-category-duo.liquid
- sections/gk-complete-look.liquid
- sections/gk-product-picks.liquid
- sections/gk-trust.liquid
- snippets/gk-fonts.liquid
- snippets/gk-free-shipping.liquid
- snippets/gk-motion-body.liquid
- snippets/gk-motion.liquid
- snippets/gk-tokens.liquid
- snippets/gk-ui.liquid
- templates/product.gk-restore.json

## Changed Fabric files (20)

- AGENTS.md
- config/settings_data.json
- config/settings_schema.json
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
- templates/product.json
- templates/search.json

## Binary files not exported (6)

All are new web fonts. Sizes are in bytes.

- assets/gk-manrope-var-greek.woff2 (9,268)
- assets/gk-manrope-var-latin.woff2 (24,532)
- assets/gk-noto-serif-display-400-greek.woff2 (9,732)
- assets/gk-noto-serif-display-400-latin.woff2 (14,348)
- assets/gk-noto-serif-display-400i-greek.woff2 (10,496)
- assets/gk-noto-serif-display-400i-latin.woff2 (16,028)

## Removed files

None. Every Fabric file is still in the working theme.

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

- `config/settings_data.json` is saved pretty-printed (9,262 bytes), the way the theme
  file tools show it. Shopify stores the same data in compact form (7,794 bytes).
  Re-compacting this copy gives exactly Shopify's stored checksum, so the content is
  identical.
- `templates/product.gk-restore.json` was not visible in the theme file tools, so it
  was read through the Shopify Admin API. It starts with Shopify's 9-line
  "auto-generated" comment header. Everything after that header matches Shopify's
  stored checksum exactly.
- Privacy check: no email addresses, API keys or tokens were found in the exported
  files, so nothing was redacted.
- Every exported file was checked by MD5 against the copy on Shopify.
