#!/usr/bin/env node
// QA contact sheet (not a deliverable): node contact.js [out.png]
// Every SVG on ivory, white, espresso and a checkerboard; each lock-up at 512 px and at real header size;
// favicons at real 16/32/48 px and x8 nearest-neighbour; app icons (+ maskable safe circle); social thumbnails.
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');

const ROOT = path.resolve(__dirname, '..');
const SCRATCH = process.env.LOGO_SCRATCH || path.join(__dirname, '.scratch');
const OUT = process.argv[2] || path.join(SCRATCH, 'contact-1.png');
const N = 'giorgos-keramidas';
const b64 = (p, mime) => `data:${mime};base64,` + fs.readFileSync(p).toString('base64');
const svgUri = (f) => b64(path.join(ROOT, 'svg', f), 'image/svg+xml');
const png = (...p) => b64(path.join(ROOT, ...p), 'image/png');
const CHECK = 'background-color:#fff;background-image:linear-gradient(45deg,#cfcfcf 25%,transparent 25%,transparent 75%,#cfcfcf 75%),linear-gradient(45deg,#cfcfcf 25%,transparent 25%,transparent 75%,#cfcfcf 75%);background-size:16px 16px;background-position:0 0,8px 8px';
const BGS = [['ivory', 'background:#FAF6F1'], ['white', 'background:#FFFFFF'], ['espresso', 'background:#2B2220'], ['checker', CHECK]];

async function faviconSvgShot(browser, scheme) {
  const page = await browser.newPage({ viewport: { width: 200, height: 80 }, deviceScaleFactor: 1, colorScheme: scheme });
  const bg = scheme === 'dark' ? '#35363A' : '#FFFFFF';
  const uri = b64(path.join(ROOT, 'favicon', 'favicon.svg'), 'image/svg+xml');
  await page.setContent(`<body style="margin:0;background:${bg}"><div id="m" style="display:flex;gap:12px;padding:8px;align-items:flex-end">` +
    [16, 32, 48].map((s) => `<img src="${uri}" style="width:${s}px;height:${s}px;display:block">`).join('') + '</div></body>');
  const buf = await page.locator('#m').screenshot();
  await page.close();
  return 'data:image/png;base64,' + buf.toString('base64');
}

(async () => {
  const browser = await chromium.launch();
  const svgs = fs.readdirSync(path.join(ROOT, 'svg')).filter((f) => f.endsWith('.svg')).sort();
  const rows = svgs.map((f) => {
    const w = f.includes('monogram') ? 120 : f.includes('stacked') ? 200 : 260;
    return `<tr><td class="n">${f.replace(N + '-', '').replace('.svg', '')}</td>` +
      BGS.map(([, css]) => `<td style="${css}"><img src="${svgUri(f)}" style="width:${w}px"></td>`).join('') + '</tr>';
  }).join('');
  const lock = ['horizontal', 'horizontal-compact', 'stacked', 'monogram'];
  const at512 = lock.map((k) => `<figure><img src="${png('png', `${N}-${k}-colour-512.png`)}" style="width:512px;${CHECK}"><figcaption>${k}-colour-512.png (1:1)</figcaption></figure>`).join('');
  const header = (bg, fg, file, h, w) => `<div class="hdr" style="background:${bg};width:${w}px"><span style="color:${fg}">☰</span><img src="${svgUri(file)}" style="height:${h}px"><span style="color:${fg}">◯</span></div>`;
  const favs = [16, 32, 48].map((s) => `<img src="${png('favicon', `favicon-${s}.png`)}" style="width:${s}px;height:${s}px">`).join('');
  const favsBig = [16, 32, 48].map((s) => `<img src="${png('favicon', `favicon-${s}.png`)}" style="width:${s * 8}px;height:${s * 8}px;image-rendering:pixelated">`).join('');
  const favLight = await faviconSvgShot(browser, 'light');
  const favDark = await faviconSvgShot(browser, 'dark');
  const icon = (f, s, extra = '') => `<figure><div style="position:relative;width:${s}px;height:${s}px"><img src="${png('favicon', f)}" style="width:${s}px;height:${s}px;display:block">${extra}</div><figcaption>${f}</figcaption></figure>`;
  const safe = (s, r) => `<div style="position:absolute;left:${s / 2 - r}px;top:${s / 2 - r}px;width:${2 * r}px;height:${2 * r}px;border:2px dashed #7CFC00;border-radius:50%;box-sizing:border-box"></div>`;
  const html = `<!doctype html><html><head><meta charset="utf-8"><style>
    body{margin:16px;font:12px system-ui,sans-serif;color:#2B2220;background:#E9E3DC}
    h2{font:600 15px system-ui;margin:22px 0 8px}
    table{border-collapse:collapse} td{padding:10px 14px;border:1px solid #d6ccc2;text-align:center;vertical-align:middle}
    td.n{text-align:left;background:#fff;font:11px ui-monospace,monospace;width:250px}
    th{font-weight:600;padding:6px}
    .row{display:flex;flex-wrap:wrap;gap:18px;align-items:flex-end} figure{margin:0} figcaption{font:11px ui-monospace,monospace;margin-top:4px}
    .hdr{display:flex;align-items:center;justify-content:space-between;padding:12px 16px;box-sizing:border-box;border:1px solid #d6ccc2}
    .hdr img{display:block}
    .tab{display:inline-flex;gap:8px;align-items:center;padding:8px 14px;border-radius:8px 8px 0 0}
  </style></head><body>
  <h2>1 · Every SVG on ivory, white, espresso, checkerboard</h2>
  <table><tr><th></th>${BGS.map(([n]) => `<th>${n}</th>`).join('')}</tr>${rows}</table>
  <h2>2 · Lock-ups at 512 px (PNG export, 1:1 on checkerboard)</h2><div class="row">${at512}</div>
  <h2>3 · Real header sizes (horizontal 40 px tall, compact 20 px tall) and footer on espresso</h2>
  <div class="row">
    ${header('#FAF6F1', '#2B2220', `${N}-horizontal-colour.svg`, 40, 1000)}
    ${header('#FAF6F1', '#2B2220', `${N}-horizontal-compact-colour.svg`, 20, 390)}
    ${header('#2B2220', '#FAF6F1', `${N}-horizontal-colour-on-dark.svg`, 40, 600)}
    ${header('#2B2220', '#FAF6F1', `${N}-horizontal-compact-colour-on-dark.svg`, 20, 390)}
  </div>
  <h2>4 · Favicons: real 16 / 32 / 48 px, x8 nearest-neighbour; light and dark tabs; favicon.svg light / dark scheme</h2>
  <div class="row">
    <div style="background:#fff;padding:12px;display:flex;gap:14px;align-items:flex-end">${favs}</div>
    <div style="background:#35363A;padding:12px;display:flex;gap:14px;align-items:flex-end">${favs}</div>
    <figure><img src="${favLight}"><figcaption>favicon.svg, light</figcaption></figure>
    <figure><img src="${favDark}"><figcaption>favicon.svg, dark</figcaption></figure>
    <div class="tab" style="background:#fff"><img src="${png('favicon', 'favicon-16.png')}" width="16" height="16"><span>PNG on a light tab</span></div>
    <div class="tab" style="background:#35363A;color:#E8EAED"><img src="${png('favicon', 'favicon-16.png')}" width="16" height="16"><span>PNG on a dark tab</span></div>
  </div>
  <div class="row" style="margin-top:14px"><div style="background:#fff;padding:12px;display:flex;gap:14px;align-items:flex-end">${favsBig}</div>
    <div style="background:#35363A;padding:12px;display:flex;gap:14px;align-items:flex-end">${[16, 32].map((s) => `<img src="${png('favicon', `favicon-${s}.png`)}" style="width:${s * 8}px;height:${s * 8}px;image-rendering:pixelated">`).join('')}</div></div>
  <h2>5 · App icons (real size) and maskable with its 80 % safe circle</h2>
  <div class="row">
    ${icon('apple-touch-icon.png', 180)} ${icon('icon-192.png', 192)} ${icon('icon-512.png', 256)}
    ${icon('icon-maskable-512.png', 256)} ${icon('icon-maskable-512.png', 256, safe(256, 0.4 * 256))}
    <figure><div style="width:256px;height:256px;border-radius:50%;overflow:hidden;clip-path:circle(40% at 50% 50%)"><img src="${png('favicon', 'icon-maskable-512.png')}" style="width:256px;height:256px;display:block"></div><figcaption>maskable, cropped to the safe circle</figcaption></figure>
  </div>
  <h2>6 · Social at thumbnail size (OG + its centre square crop; avatars + circle crop)</h2>
  <div class="row">
    <figure><div style="position:relative;width:480px"><img src="${png('social', 'og-image-1200x630.png')}" style="width:480px;display:block">
      <div style="position:absolute;left:${(300 / 1200) * 480}px;top:${(15 / 630) * 252}px;width:${(600 / 1200) * 480}px;height:${(600 / 630) * 252}px;border:1px dashed #7A2E44;box-sizing:border-box"></div></div><figcaption>og-image (600 x 600 centre square dashed)</figcaption></figure>
    <figure><div style="width:240px;height:240px;overflow:hidden;position:relative"><img src="${png('social', 'og-image-1200x630.png')}" style="height:240px;position:absolute;left:${-((1200 - 630) / 2) * (240 / 630)}px;top:0"></div><figcaption>og centre square crop</figcaption></figure>
    <figure><img src="${png('social', 'avatar-1080.png')}" style="width:160px;border-radius:50%;display:block"><figcaption>avatar (circle)</figcaption></figure>
    <figure><img src="${png('social', 'avatar-dark-1080.png')}" style="width:160px;border-radius:50%;display:block"><figcaption>avatar-dark (circle)</figcaption></figure>
    <figure><img src="${png('social', 'avatar-1080.png')}" style="width:56px;border-radius:50%;display:block"><figcaption>56 px</figcaption></figure>
    <figure><img src="${png('social', 'avatar-dark-1080.png')}" style="width:40px;border-radius:50%;display:block"><figcaption>40 px</figcaption></figure>
  </div>
  </body></html>`;
  const page = await browser.newPage({ viewport: { width: 1500, height: 1000 }, deviceScaleFactor: 1 });
  await page.setContent(html, { waitUntil: 'load' });
  await page.screenshot({ path: OUT, fullPage: true });
  await browser.close();
  console.log('contact sheet ->', OUT);
})();
