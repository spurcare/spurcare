#!/usr/bin/env node
// Proof renderer for logo concepts (Playwright + the pre-installed Chromium).
//
//   node proof.js <conceptDir>                 -> <conceptDir>/proof.png (+ proof-small.png)
//   node proof.js --html page.html --out x.png [--w 1400] [--dsf 1]
//   node proof.js --svg mark.svg --out x.png [--size 512] [--bg '#FAF6F1']
//
// A concept dir holds primary-latin.svg, primary-greek.svg, monogram-latin.svg,
// monogram-greek.svg (any may be missing). Colours must be the palette hexes, so the
// dark-background version can be made by swapping them.
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');

const INVERSE = [
  [/#2B2220/gi, '#FAF6F1'],
  [/#7A2E44/gi, '#D9A9A0'],
];
const inverse = (svg) => INVERSE.reduce((s, [a, b]) => s.replace(a, b), svg);
const uri = (svg) => 'data:image/svg+xml;base64,' + Buffer.from(svg).toString('base64');
const arg = (name, def) => {
  const i = process.argv.indexOf(name);
  return i > -1 ? process.argv[i + 1] : def;
};

async function shot(browser, html, out, width = 1400, dsf = 1) {
  const page = await browser.newPage({ viewport: { width, height: 800 }, deviceScaleFactor: dsf });
  await page.setContent(html, { waitUntil: 'load' });
  await page.screenshot({ path: out, fullPage: true });
  await page.close();
}

async function rasterSmall(browser, svg, px, bg) {
  // Real-size render at deviceScaleFactor 1: what a 16/32 px favicon actually shows.
  const page = await browser.newPage({ viewport: { width: 64, height: 64 }, deviceScaleFactor: 1 });
  await page.setContent(
    `<body style="margin:0;background:${bg}"><img id="m" src="${uri(svg)}" style="display:block;width:${px}px;height:${px}px"></body>`,
    { waitUntil: 'load' }
  );
  const buf = await page.locator('#m').screenshot();
  await page.close();
  return 'data:image/png;base64,' + buf.toString('base64');
}

function headerMock(svg, width, logoH, label) {
  const icon = (d) =>
    `<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="#2B2220" stroke-width="1.6" stroke-linecap="round">${d}</svg>`;
  const left = icon('<path d="M4 7h16M4 12h16M4 17h16"/>') + icon('<circle cx="11" cy="11" r="6"/><path d="M20 20l-4.5-4.5"/>');
  const right = icon('<circle cx="12" cy="8" r="4"/><path d="M4 21c1.5-4 4.5-6 8-6s6.5 2 8 6"/>') + icon('<path d="M5 8h14l-1.2 12H6.2z"/><path d="M9 8V6a3 3 0 0 1 6 0v2"/>');
  return `<figure style="margin:0"><figcaption>${label}</figcaption>
  <div style="width:${width}px;background:#2B2220;color:#FAF6F1;font:500 11px/30px system-ui;letter-spacing:.12em;text-align:center;text-transform:uppercase">Free shipping in Greece from €50</div>
  <div style="width:${width}px;height:${Math.max(64, logoH + 36)}px;background:#FAF6F1;display:grid;grid-template-columns:1fr auto 1fr;align-items:center;padding:0 18px;box-sizing:border-box;border-bottom:1px solid #E6DED6">
    <div style="display:flex;gap:16px">${left}</div>
    <img src="${uri(svg)}" style="height:${logoH}px;max-width:${width - 200}px;object-fit:contain">
    <div style="display:flex;gap:16px;justify-content:flex-end">${right}</div>
  </div></figure>`;
}

async function conceptProof(dir) {
  const read = (f) => (fs.existsSync(path.join(dir, f)) ? fs.readFileSync(path.join(dir, f), 'utf8') : null);
  const meta = read('concept.json') ? JSON.parse(read('concept.json')) : {};
  const P = { latin: read('primary-latin.svg'), greek: read('primary-greek.svg') };
  const M = { latin: read('monogram-latin.svg'), greek: read('monogram-greek.svg') };
  const Msmall = { latin: read('monogram-latin-small.svg') || M.latin, greek: read('monogram-greek-small.svg') || M.greek };
  // optional designer-made dark-background small marks, used instead of the automatic swap
  const Mdark = { latin: read('monogram-latin-small-dark.svg'), greek: read('monogram-greek-small-dark.svg') };
  const browser = await chromium.launch();
  const small = {};
  for (const k of ['latin', 'greek']) {
    if (!Msmall[k]) continue;
    small[k] = {
      f16: await rasterSmall(browser, Msmall[k], 16, '#FFFFFF'),
      f32: await rasterSmall(browser, Msmall[k], 32, '#FFFFFF'),
      t16: await rasterSmall(browser, Mdark[k] || inverse(Msmall[k]), 16, '#2B2220'),
      t32: await rasterSmall(browser, Mdark[k] || inverse(Msmall[k]), 32, '#2B2220'),
    };
  }
  const css = `body{margin:0;background:#EFE9E2;font:13px/1.4 system-ui;color:#2B2220}
  section{padding:24px 32px;display:flex;flex-wrap:wrap;gap:28px;align-items:flex-start}
  figcaption{font:600 11px/1 system-ui;letter-spacing:.08em;text-transform:uppercase;color:#6b5d57;margin:0 0 8px}
  .iv{background:#FAF6F1}.dk{background:#2B2220}.dk figcaption{color:#cbbfb6}
  .px{image-rendering:pixelated;display:block}`;
  let h = `<!doctype html><html><head><meta charset="utf-8"><style>${css}</style></head><body>`;
  h += `<section style="display:block;padding-bottom:0"><b style="font-size:18px">${meta.name || path.basename(dir)}</b> <span>${meta.idea_el || ''}</span></section>`;
  h += `<section class="iv">`;
  for (const k of ['latin', 'greek']) if (P[k]) h += `<figure style="margin:0"><figcaption>primary ${k} · 120px tall</figcaption><img src="${uri(P[k])}" style="height:120px;max-width:1300px"></figure>`;
  h += `</section><section class="iv">`;
  for (const k of ['latin', 'greek']) if (P[k]) h += `<figure style="margin:0"><figcaption>primary ${k} · 36px</figcaption><img src="${uri(P[k])}" style="height:36px"></figure><figure style="margin:0"><figcaption>${k} · 20px</figcaption><img src="${uri(P[k])}" style="height:20px"></figure>`;
  h += `</section><section>`;
  for (const k of ['latin', 'greek']) if (P[k]) h += headerMock(P[k], 1336, 38, `header desktop ${k}`) + headerMock(P[k], 390, 26, `header mobile ${k}`);
  h += `</section><section class="dk">`;
  for (const k of ['latin', 'greek']) if (P[k]) h += `<figure style="margin:0"><figcaption>on espresso ${k}</figcaption><img src="${uri(inverse(P[k]))}" style="height:80px;max-width:1300px"></figure>`;
  h += `</section><section class="iv">`;
  for (const k of ['latin', 'greek']) {
    if (!M[k]) continue;
    h += `<figure style="margin:0"><figcaption>monogram ${k} 240</figcaption><img src="${uri(M[k])}" style="width:240px;height:240px"></figure>`;
    h += `<figure style="margin:0" class="dk"><figcaption>inverse</figcaption><div style="background:#2B2220;padding:20px"><img src="${uri(inverse(M[k]))}" style="width:200px;height:200px;display:block"></div></figure>`;
    h += `<figure style="margin:0"><figcaption>avatar</figcaption><div style="display:flex;gap:12px"><div style="width:160px;height:160px;border-radius:50%;background:#FAF6F1;border:1px solid #E6DED6;display:grid;place-items:center"><img src="${uri(M[k])}" style="width:58%;height:58%"></div><div style="width:160px;height:160px;border-radius:50%;background:#2B2220;display:grid;place-items:center"><img src="${uri(inverse(M[k]))}" style="width:58%;height:58%"></div></div></figure>`;
    if (small[k]) {
      const s = small[k];
      h += `<figure style="margin:0"><figcaption>${k} real 16 / 32 px, magnified ×6, and actual size</figcaption><div style="display:flex;gap:14px;align-items:flex-end">
      <img class="px" src="${s.f16}" style="width:96px;height:96px"><img class="px" src="${s.f32}" style="width:192px;height:192px">
      <img class="px" src="${s.t16}" style="width:96px;height:96px"><img class="px" src="${s.t32}" style="width:192px;height:192px">
      <span style="display:flex;gap:8px;align-items:center;background:#fff;padding:8px"><img src="${s.f16}"><img src="${s.f32}"><img src="${s.t16}"><img src="${s.t32}"></span></div></figure>`;
    }
  }
  h += `</section></body></html>`;
  const out = path.join(dir, 'proof.png');
  fs.writeFileSync(path.join(dir, 'proof.html'), h);
  await shot(browser, h, out, 1400, 1);
  await browser.close();
  console.log(out);
}

(async () => {
  if (process.argv.includes('--html')) {
    const browser = await chromium.launch();
    await shot(browser, fs.readFileSync(arg('--html'), 'utf8'), arg('--out', 'out.png'), +arg('--w', 1400), +arg('--dsf', 1));
    await browser.close();
    console.log(arg('--out', 'out.png'));
  } else if (process.argv.includes('--svg')) {
    const browser = await chromium.launch();
    const size = +arg('--size', 512);
    const html = `<body style="margin:0;background:${arg('--bg', '#FAF6F1')}"><img src="${uri(fs.readFileSync(arg('--svg'), 'utf8'))}" style="display:block;width:${size}px;height:auto;margin:24px"></body>`;
    await shot(browser, html, arg('--out', 'out.png'), size + 48, 1);
    await browser.close();
    console.log(arg('--out', 'out.png'));
  } else {
    await conceptProof(path.resolve(process.argv[2]));
  }
})().catch((e) => {
  console.error(e);
  process.exit(1);
});
