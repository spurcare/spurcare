// Measure each local board's height -> heights.json, and render PNGs of the boards.
const fs = require('fs'); const path = require('path'); const { chromium } = require('playwright');
(async () => {
  const base = process.env.GK_PREVIEW_OUT || __dirname; const dir = path.join(base, 'boards'); const out = {}; const pngDir = process.argv[2];
  const b = await chromium.launch();
  for (const f of fs.readdirSync(dir).filter((f) => f.endsWith('.html'))) {
    const p = await b.newPage({ viewport: { width: 1440, height: 900 }, deviceScaleFactor: +(process.argv[3] || 1) });
    await p.goto('file://' + path.join(dir, f)); await p.waitForLoadState('networkidle').catch(() => {});
    await p.evaluate(() => document.fonts.ready);
    const h = await p.evaluate(() => document.body.firstElementChild.getBoundingClientRect().height);
    out[f.replace('.html', '')] = Math.ceil(h);
    if (pngDir) { fs.mkdirSync(pngDir, { recursive: true }); await p.screenshot({ path: path.join(pngDir, f.replace('.html', '.png')), fullPage: true }); }
    await p.close();
  }
  await b.close();
  fs.writeFileSync(path.join(base, 'heights.json'), JSON.stringify(out, null, 1)); console.log(out);
})();
