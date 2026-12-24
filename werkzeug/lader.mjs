// Prüft die Ladeanimation, auch wenn Film oder Skript ausfallen. Aufruf: node werkzeug/lader.mjs <Zielordner>, Vorschau muss auf Port 8880 laufen
import { createRequire } from 'node:module';
import assert from 'node:assert';
const { chromium } = createRequire('C:/Users/TK/Desktop/Kunden/MM-Cleaner/node_modules/')('playwright-core');
const ziel = process.argv[2], b = await chromium.launch({ executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe' });
const fall = async (name, { sperre, von = 0, bis, bilder, ...o }) => {
  const c = await b.newContext({ viewport: { width: 412, height: 800 }, ...o }), p = await c.newPage(), fehler = [];
  p.on('pageerror', e => fehler.push(e.message));
  if (sperre) await p.route(sperre, r => r.abort());
  const start = Date.now(); await p.goto('http://127.0.0.1:8880/', { waitUntil: 'commit' });
  for (const ms of bilder ?? []) { await p.waitForTimeout(Math.max(0, ms - (Date.now() - start))); await p.screenshot({ path: `${ziel}/l-${name}-${ms}.png` }); }
  await p.locator('h1').waitFor({ state: 'attached' });
  await p.locator('.lader').waitFor({ state: 'hidden', timeout: 12000 });
  const dauer = Date.now() - start; await p.waitForTimeout(1300);
  assert(dauer >= von && dauer <= bis, `${name}: ${dauer} ms`);
  assert.equal(await p.locator('h1 strong').evaluate(e => getComputedStyle(e).opacity), '1', name + ': Überschrift fehlt');
  if (!String(sperre).includes('css')) assert(await p.evaluate(() => !!document.elementFromPoint(innerWidth / 2, innerHeight / 2).closest('.start')), name + ': Seite verdeckt');
  if (name === 'handy') { await p.click('.burger'); await p.click('#mobil > div > a[href="#kontakt"]', { timeout: 3000 }); await p.waitForTimeout(1500); assert(await p.evaluate(() => scrollY > 2000), 'Menü reagiert nicht'); }
  assert.deepEqual(fehler, []); console.log(name, dauer, 'ms ok'); await c.close();
};
await fall('handy', { von: 2500, bis: 7500, bilder: [500, 1000, 1500, 2100], deviceScaleFactor: 2 });
await fall('desktop', { von: 2500, bis: 7500, viewport: { width: 1440, height: 900 } });
// nacheinander, unter Last lehnt der Vorschau-Server Dateien ab
await fall('ohne Film', { sperre: '**/*.mp4', von: 2500, bis: 7500 });
await fall('ohne seite.js', { sperre: '**/seite.js*', von: 5500, bis: 8000 });
await fall('ohne seite.js und CSS', { sperre: /seite\.js|stil\.css/, von: 5500, bis: 8000 });
await fall('wenig Bewegung', { reducedMotion: 'reduce', bis: 2500 });
const c = await b.newContext({ javaScriptEnabled: false }), p = await c.newPage();
await p.goto('http://127.0.0.1:8880/'); assert(!await p.locator('.lader').isVisible(), 'ohne JavaScript'); console.log('ohne JavaScript ok');
await b.close();
