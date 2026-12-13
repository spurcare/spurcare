#!/usr/bin/env node
// Unlabelled cold-read sheet: numbered monograms, large and at a real 32 / 16 px, on light and dark.
//
//   node coldread.js <conceptsDir> <out.png> <labels.json> key1 key2 ...
//
// Rows are shuffled with a fixed permutation so the two scripts of one concept are not next
// to each other; labels.json maps each row number to "<key>/<latin|greek>" (keep it away
// from the reader).
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');

const [dir, out, labelsOut, ...keys] = process.argv.slice(2);
const inverse = (svg) => svg.replace(/#2B2220/gi, '#FAF6F1').replace(/#7A2E44/gi, '#D9A9A0');
const uri = (svg) => 'data:image/svg+xml;base64,' + Buffer.from(svg).toString('base64');
const read = (k, f) => {
  const p = path.join(dir, k, f);
  return fs.existsSync(p) ? fs.readFileSync(p, 'utf8') : null;
};

async function raster(browser, svg, px, bg) {
  const page = await browser.newPage({ viewport: { width: 64, height: 64 }, deviceScaleFactor: 1 });
  await page.setContent(`<body style="margin:0;background:${bg}"><img id="m" src="${uri(svg)}" style="display:block;width:${px}px;height:${px}px"></body>`, { waitUntil: 'load' });
  const buf = await page.locator('#m').screenshot();
  await page.close();
  return 'data:image/png;base64,' + buf.toString('base64');
}

(async () => {
  const marks = [];
  for (const k of keys) for (const sc of ['latin', 'greek']) {
    const big = read(k, `monogram-${sc}.svg`);
    if (big) marks.push({ label: `${k}/${sc}`, big, small: read(k, `monogram-${sc}-small.svg`) || big });
  }
  // fixed shuffle: stride through the list so neighbours come from different concepts
  const n = marks.length, order = [];
  const stride = [5, 7, 11, 13].find((s) => n % s !== 0 && s < n) || 1;
  for (let i = 0; i < n; i++) order.push(marks[(i * stride + 3) % n]);
  const browser = await chromium.launch();
  let rows = '';
  const labels = {};
  for (let i = 0; i < order.length; i++) {
    const m = order[i];
    labels[String(i + 1)] = m.label;
    const s = {
      l32: await raster(browser, m.small, 32, '#FFFFFF'), l16: await raster(browser, m.small, 16, '#FFFFFF'),
      d32: await raster(browser, inverse(m.small), 32, '#2B2220'), d16: await raster(browser, inverse(m.small), 16, '#2B2220'),
    };
    rows += `<div class="row"><b>${i + 1}</b>
      <img src="${uri(m.big)}" style="width:150px;height:150px">
      <img class="px" src="${s.l32}" style="width:128px;height:128px"><img class="px" src="${s.l16}" style="width:96px;height:96px">
      <span class="dk"><img class="px" src="${s.d32}" style="width:128px;height:128px"><img class="px" src="${s.d16}" style="width:96px;height:96px"></span></div>`;
  }
  const html = `<!doctype html><html><head><meta charset="utf-8"><style>
    body{margin:0;background:#FAF6F1;font:600 28px system-ui;color:#2B2220}
    .row{display:flex;align-items:center;gap:28px;padding:14px 28px;border-bottom:1px solid #E6DED6}
    .row b{width:48px}.px{image-rendering:pixelated;display:block}
    .dk{display:flex;gap:20px;align-items:center;background:#2B2220;padding:12px}</style></head><body>${rows}</body></html>`;
  const page = await browser.newPage({ viewport: { width: 900, height: 600 }, deviceScaleFactor: 1 });
  await page.setContent(html, { waitUntil: 'load' });
  await page.screenshot({ path: out, fullPage: true });
  await browser.close();
  fs.writeFileSync(labelsOut, JSON.stringify(labels, null, 1));
  console.log(out, Object.keys(labels).length, 'marks');
})().catch((e) => { console.error(e); process.exit(1); });
