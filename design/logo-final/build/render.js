#!/usr/bin/env node
// Final logo kit, step 2: rasters with Chromium (Playwright).
//
//   node render.js
//
// - ../png/<svg name>-{512,1024,2048}.png  every file in ../svg, transparent background, height from the viewBox
// - ../favicon/favicon-{16,32,48}.png       the tile at real size, deviceScaleFactor 1
// - ../favicon/apple-touch-icon.png, icon-192.png, icon-512.png, icon-maskable-512.png
// - ../social/og-image-1200x630.png, avatar-1080.png, avatar-dark-1080.png
// The icon and social sources are the plain SVG compositions written by make_svgs.py to <scratch>/compose.
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');

const ROOT = path.resolve(__dirname, '..');
const SCRATCH = process.env.LOGO_SCRATCH || path.join(__dirname, '.scratch');
const COMPOSE = path.join(SCRATCH, 'compose');
const WIDTHS = [512, 1024, 2048];

const uri = (svg) => 'data:image/svg+xml;base64,' + Buffer.from(svg).toString('base64');
const viewBox = (svg) => svg.match(/viewBox="([^"]+)"/)[1].split(/\s+/).map(Number);

async function raster(browser, svg, w, h, out, { transparent = true, bg = 'transparent' } = {}) {
  const page = await browser.newPage({ viewport: { width: Math.max(w, 64), height: Math.max(h, 64) }, deviceScaleFactor: 1 });
  await page.setContent(
    `<!doctype html><html><body style="margin:0;background:${bg}">` +
      `<img id="m" src="${uri(svg)}" width="${w}" height="${h}" style="display:block;width:${w}px;height:${h}px"></body></html>`,
    { waitUntil: 'load' }
  );
  await page.locator('#m').screenshot({ path: out, omitBackground: transparent });
  await page.close();
}

(async () => {
  const browser = await chromium.launch();
  // 1. every deliverable SVG at three widths
  const pngDir = path.join(ROOT, 'png');
  fs.mkdirSync(pngDir, { recursive: true });
  for (const f of fs.readdirSync(pngDir)) if (f.endsWith('.png')) fs.unlinkSync(path.join(pngDir, f));
  const svgs = fs.readdirSync(path.join(ROOT, 'svg')).filter((f) => f.endsWith('.svg')).sort();
  for (const f of svgs) {
    const svg = fs.readFileSync(path.join(ROOT, 'svg', f), 'utf8');
    const [, , vw, vh] = viewBox(svg);
    for (const w of WIDTHS) {
      const h = Math.round((w * vh) / vw);
      await raster(browser, svg, w, h, path.join(pngDir, f.replace(/\.svg$/, `-${w}.png`)));
    }
  }
  // 2. favicons at real size (the tile with ivory letters, see make_svgs.py)
  const fav = path.join(ROOT, 'favicon');
  fs.mkdirSync(fav, { recursive: true });
  const tile = fs.readFileSync(path.join(COMPOSE, 'favicon-tile.svg'), 'utf8');
  for (const px of [16, 32, 48]) await raster(browser, tile, px, px, path.join(fav, `favicon-${px}.png`));
  // 3. app icons (opaque) and social images (opaque)
  const opaque = [
    ['apple-touch-icon', fav, '#2B2220'],
    ['icon-192', fav, '#2B2220'],
    ['icon-512', fav, '#2B2220'],
    ['icon-maskable-512', fav, '#2B2220'],
    ['og-image-1200x630', path.join(ROOT, 'social'), '#FAF6F1'],
    ['avatar-1080', path.join(ROOT, 'social'), '#FAF6F1'],
    ['avatar-dark-1080', path.join(ROOT, 'social'), '#2B2220'],
  ];
  for (const [name, dir, bg] of opaque) {
    fs.mkdirSync(dir, { recursive: true });
    const svg = fs.readFileSync(path.join(COMPOSE, name + '.svg'), 'utf8');
    const [, , w, h] = viewBox(svg);
    await raster(browser, svg, w, h, path.join(dir, name + '.png'), { transparent: false, bg });
  }
  await browser.close();
  console.log(`rendered ${svgs.length * WIDTHS.length} PNG exports, 3 favicons, ${opaque.length} icons/social images`);
})();
