#!/usr/bin/env node
// Final logo kit, step 5: brand sheet PDF (A4 landscape pages) and PNG (the same pages stacked, deviceScaleFactor 2).
//   node render_sheet.js
const path = require('path');
const { chromium } = require('playwright');
const DIR = path.resolve(__dirname, '..', 'brand-sheet');
const URL = 'file://' + path.join(DIR, 'brand-sheet.html');

(async () => {
  const browser = await chromium.launch();
  // PDF: print media, one A4 landscape page per <section class="page">
  const pdfPage = await browser.newPage();
  await pdfPage.goto(URL, { waitUntil: 'load' });
  await pdfPage.evaluate(() => document.fonts.ready);
  await pdfPage.pdf({ path: path.join(DIR, 'brand-sheet.pdf'), format: 'A4', landscape: true, printBackground: true,
    preferCSSPageSize: true, margin: { top: 0, right: 0, bottom: 0, left: 0 } });
  await pdfPage.close();
  // PNG: screen media, pages stacked, 2x
  const page = await browser.newPage({ viewport: { width: 1155, height: 900 }, deviceScaleFactor: 2 });
  await page.goto(URL, { waitUntil: 'load' });
  await page.evaluate(() => document.fonts.ready);
  const fonts = await page.evaluate(() => [...document.fonts].filter((f) => f.status === 'loaded').map((f) => f.family));
  if (!fonts.some((f) => f.includes('GK Serif')) || !fonts.some((f) => f.includes('GK Sans'))) throw new Error('fonts not loaded: ' + fonts);
  const n = await page.locator('section.page').count();
  const over = await page.evaluate(() => [...document.querySelectorAll('section.page')].map((p, i) => {
    const r = p.getBoundingClientRect(); const bad = [];
    p.querySelectorAll('*').forEach((el) => { const b = el.getBoundingClientRect();
      if (b.width && (b.bottom > r.bottom - 40 && !el.closest('.pf') && !el.closest('.cover-side') && !el.closest('.cover-logo'))) bad.push(el.tagName + '.' + el.className); });
    return bad.length ? `page ${i + 1}: ${bad.slice(0, 4).join(', ')}` : null; }).filter(Boolean));
  if (over.length) console.warn('content reaching the footer zone:\n  ' + over.join('\n  '));
  await page.screenshot({ path: path.join(DIR, 'brand-sheet.png'), fullPage: true });
  await browser.close();
  console.log(`brand sheet: ${n} pages -> brand-sheet.pdf, brand-sheet.png`);
})();
