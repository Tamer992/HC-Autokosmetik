// Bilder der Fahrt an allen Haltepunkten. Aufruf: node werkzeug/ablauf.mjs <Zielordner>, mit "takt" dahinter nur die Zeitmessung (allein laufen lassen)
import { createRequire } from 'node:module';
import assert from 'node:assert';
const { chromium } = createRequire('C:/Users/TK/Desktop/Kunden/MM-Cleaner/node_modules/')('playwright-core');
const ziel = process.argv[2], b = await chromium.launch({ executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe' });
for (const [w, h] of [[1440, 900], [390, 724]]) {
  const p = await b.newPage({ viewport: { width: w, height: h }, isMobile: w < 500, hasTouch: w < 500 });
  await p.goto('http://127.0.0.1:8880/'); await p.waitForTimeout(1200);
  const zu = a => p.evaluate(a => { const e = document.querySelector('.ablauf'); scrollTo({ top: e.offsetTop + a * (e.offsetHeight - innerHeight), behavior: 'instant' }); }, a);
  await zu(0); await p.waitForTimeout(700);
  if (process.argv[3] !== 'takt') {
  for (const [n, a, titel] of [['0', .04, 'Foto schicken'], ['05', .17, null], ['1', .3, 'Einschätzung bekommen'], ['2', .57, 'Bringen oder abholen lassen'], ['3', .95, 'Ergebnis ansehen']]) {
    await zu(a); await p.waitForTimeout(800); await p.screenshot({ path: `${ziel}/a-${w}-${n}.png` });
    if (titel) assert.deepEqual(await p.locator('.ablauf li.dran h3').allTextContents(), [titel]);
  }
  await p.close(); continue; }
  await zu(0); await p.waitForTimeout(300);
  const ms = await p.evaluate(async () => { const e = document.querySelector('.ablauf'), s = e.offsetTop, l = e.offsetHeight - innerHeight, f = []; let t = performance.now(); for (let i = 0; i <= 120; i++) { scrollTo({ top: s + l * i / 120, behavior: 'instant' }); await new Promise(requestAnimationFrame); const n = performance.now(); f.push(n - t); t = n; } return [Math.max(...f.slice(3)), f.slice(3).reduce((a, c) => a + c) / (f.length - 3)].map(x => x.toFixed(1)); });
  console.log(w, 'Bildabstand höchster/Mittel ms', ms.join(' / ')); await p.close();
}
if (process.argv[3] !== 'takt') for (const [n, o] of [['quer', { viewport: { width: 844, height: 390 }, isMobile: true, hasTouch: true }], ['ruhig', { viewport: { width: 1440, height: 900 }, reducedMotion: 'reduce' }], ['klein', { viewport: { width: 360, height: 560 }, isMobile: true, hasTouch: true }], ['flach', { viewport: { width: 1280, height: 620 } }]]) {
  const p = await b.newPage(o); await p.goto('http://127.0.0.1:8880/'); await p.waitForTimeout(1000);
  await p.locator('.ablauf').evaluate(e => scrollTo({ top: e.offsetTop + 5, behavior: 'instant' })); await p.waitForTimeout(700);
  const faehrt = n === 'klein' || n === 'flach'; assert.equal(await p.locator('.fahrt').count(), +faehrt, n);
  if (!faehrt) for (const t of await p.locator('.ablauf li').all()) assert.equal(await t.evaluate(e => getComputedStyle(e).opacity), '1');
  await p.screenshot({ path: `${ziel}/a-${n}.png` }); await p.close();
}
await b.close();
