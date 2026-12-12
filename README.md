# George Keramidas — Shopify theme

**ONE SIGNATURE. TWO WORLDS.** — Fashion and Brushes, Athens.

Το θέμα (theme) του e-shop George Keramidas για Shopify: ρούχα (Fashion) και πινέλα μακιγιάζ (Brushes), με animations και το λογότυπο GK.
Αυτό το repository είναι αντίγραφο του κώδικα του θέματος όπως είναι στο Shopify.

## What is here

| Path | What it is |
| --- | --- |
| `layout/`, `templates/`, `blocks/`, `snippets/` | Liquid for every page: home, collections, product, cart, search, story, contact, 404, password |
| `config/styles.css` | Design tokens and all custom CSS (Tailwind v4). `assets/styles.min.css` is generated from it by Shopify |
| `config/settings_schema.json`, `config/settings_data.json` | Theme settings (palette, fonts, `show_prices`, free-shipping threshold, world collections) |
| `assets/` | Web components and motion: `s-reveal.js` (slide-ins and preloader), `s-looks-ring.js` (rotating looks), `s-marquee.js`, cart, forms |
| `locales/` | Storefront copy (`en.default.json`) and setting labels |
| `brand/` | Logo files: GK lockups, monogram, favicons, presentation sheet |
| `DESIGN.md` | Design system: worlds, colours, type, motion rules, components |
| `AGENTS.md` | Conventions of the base theme this is built on |

## Worlds

Any wrapper can set `data-world="neutral|fashion|brushes"`; colours inside it follow that world (Ink for Fashion, Blush for Brushes). Products and collections pick their world from the `fashion` / `brushes` tags.

## Demo settings

- Prices are hidden while the products are examples: turn **Show prices** on in the theme settings once real prices are set. Checkout always shows prices.
- Product photos, the cover and story images, and the favicon PNGs live in the store's **Content → Files** and product media, not in this repository.

## Working on it

With [Shopify CLI](https://shopify.dev/docs/storefronts/themes/tools/cli):

```bash
shopify theme dev --store YOUR-STORE
```

```bash
shopify theme push --store YOUR-STORE --unpublished
```
