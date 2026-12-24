// Prüft die Mauseffekte. Allein laufen lassen, die Zeitmessung stimmt unter Last nicht. Aufruf: node werkzeug/effekte.mjs <Zielordner>, Vorschau muss auf Port 8880 laufen
import { createRequire } from 'node:module';
import assert from 'node:assert';
const { chromium } = createRequire('C:/Users/TK/Desktop/Kunden/MM-Cleaner/node_modules/')('playwright-core');
const ziel = process.argv[2], url = 'http://127.0.0.1:8880/';
const b = await chromium.launch({ executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe' });
const p = await b.newPage({ viewport: { width: 1440, height: 900 } });
const fehler = []; p.on('pageerror', e => fehler.push(e.message));
await p.goto(url); await p.waitForTimeout(1500);
const stil = (s, k) => p.locator(s).first().evaluate((e, k) => getComputedStyle(e)[k], k);
const mitte = async s => { const r = await p.locator(s).first().boundingBox(); return [r.x + r.width / 2, r.y + r.height / 2, r]; };
const y = () => p.evaluate(() => scrollY);
// Knopf: bleibt beim Überfahren stehen, normaler Mauszeiger, keine Linie im Menü
const [mx, my, r] = await mitte('.start .knopf'), rot = await stil('.start .knopf', 'backgroundColor');
await p.mouse.move(mx + r.width / 2 - 20, my, { steps: 5 }); await p.waitForTimeout(400);
assert.deepEqual((await mitte('.start .knopf')).slice(0, 2), [mx, my], 'Knopf wandert'); assert.notEqual(await stil('.start .knopf', 'backgroundColor'), rot);
assert.equal(await stil('.start .knopf', 'cursor'), 'pointer'); await p.screenshot({ path: `${ziel}/e-knopf.png` });
await p.hover('.menue > li:nth-child(4) > a'); await p.waitForTimeout(300);
assert.equal(await p.evaluate(() => getComputedStyle(document.querySelector('.menue > li:nth-child(4) > a'), '::after').content), 'none'); await p.mouse.move(700, 500);
// WhatsApp-Symbol läuft mit und liegt überall frei
const frei = () => p.evaluate(() => { const w = document.querySelector('.whatsapp'), q = w.getBoundingClientRect(); return innerHeight - q.bottom < 40 && w.contains(document.elementFromPoint(q.x + 30, q.y + 30)); });
for (const anteil of [0, .5, 1]) { await p.evaluate(a => scrollTo({ top: a * document.body.scrollHeight, behavior: 'instant' }), anteil); await p.waitForTimeout(200); assert(await frei(), 'WhatsApp bei ' + anteil); }
await p.screenshot({ path: `${ziel}/e-fuss.png` }); await p.evaluate(() => scrollTo({ top: 0, behavior: 'instant' })); await p.waitForTimeout(200);
// Sanftes Scrollen: unterwegs, dann genau am Ziel
await p.mouse.wheel(0, 600); await p.waitForTimeout(90); const unterwegs = await y(); await p.waitForTimeout(1200);
assert(unterwegs > 0 && unterwegs < 590, 'kein sanfter Lauf: ' + unterwegs); assert.equal(Math.round(await y()), 600);
// Tastatur unterbricht das Mausrad
await p.mouse.wheel(0, 3000); await p.waitForTimeout(80); await p.keyboard.press('Home'); await p.waitForTimeout(1800); assert(await y() < 5, 'Home wird überstimmt');
// Kopfzeile: Milchglas, gleiche Höhe im Seitenfluss
const h0 = (await p.locator('.kopf').boundingBox()).height;
await p.mouse.wheel(0, 950); await p.waitForTimeout(1500);
const k = await p.evaluate(() => { const s = getComputedStyle(document.querySelector('.kopf'), '::before'); return [s.transform, s.backdropFilter]; });
assert(k[0].includes('0.79') && k[1].includes('blur'), k.join()); assert.equal((await p.locator('.kopf').boundingBox()).height, h0);
// Karte neigt sich unter 10 Grad, Kante leuchtet
await p.locator('.flaeche.b').evaluate(e => scrollTo({ top: e.getBoundingClientRect().top + scrollY - 200, behavior: 'instant' })); await p.waitForTimeout(1300);
let kr = await p.locator('.flaeche.b').boundingBox();
const neigung = () => p.locator('.flaeche.b').evaluate(e => { const s = getComputedStyle(e).transform; return s === 'none' ? 0 : Math.acos(Math.min(1, new DOMMatrix(s).m33)) * 180 / Math.PI; });
let grad = 0;
for (const [x, y0] of [[4, 4], [4, -4], [-4, -4], [-4, 4]]) { // alle Ecken: bleibt ruhig geneigt
  await p.mouse.move(700, 100); await p.waitForTimeout(500); await p.mouse.move((x > 0 ? kr.x : kr.x + kr.width) + x, (y0 > 0 ? kr.y : kr.y + kr.height) + y0); await p.waitForTimeout(700);
  grad = await neigung(); assert(grad > 3 && grad < 10, 'Neigung ' + grad); await p.waitForTimeout(150); assert(Math.abs(grad - await neigung()) < .3, 'Kachel zittert');
}
await p.screenshot({ path: `${ziel}/e-karte.png` });
await p.locator('.waehler').evaluate(e => scrollTo({ top: e.offsetTop - 60, behavior: 'instant' })); await p.waitForTimeout(1300);
// Jede Farbe reagiert auf der ganzen Zeile: Farbpunkt, Name, rechter Rand
for (const breite of [1240, 1440, 1760, 2560]) {
  await p.setViewportSize({ width: breite, height: 900 });
  await p.locator('.waehler').evaluate(e => scrollTo({ top: e.offsetTop + 40, behavior: 'instant' })); await p.waitForTimeout(150);
  for (const stelle of [15, 70, -15]) for (const i of [1, 2, 3, 4, 5, 0]) {
    const l = p.locator('.wahl label').nth(i), q = await l.boundingBox();
    await p.mouse.click(stelle > 0 ? q.x + stelle : q.x + q.width + stelle, q.y + q.height / 2);
    assert(await l.locator('input').isChecked(), `Farbe ${i} reagiert bei ${breite}px an Stelle ${stelle} nicht`);
  }
}
await p.setViewportSize({ width: 1440, height: 900 });
await p.locator('.waehler').evaluate(e => scrollTo({ top: e.offsetTop - 60, behavior: 'instant' })); await p.waitForTimeout(900);
await p.mouse.move(700, 250, { steps: 4 }); await p.waitForTimeout(500); await p.screenshot({ path: `${ziel}/e-rillen.png` });
await p.locator('.index').evaluate(e => scrollTo({ top: e.offsetTop - 60, behavior: 'instant' })); await p.waitForTimeout(1300);
await p.mouse.move(690, 420, { steps: 4 }); await p.waitForTimeout(500); await p.screenshot({ path: `${ziel}/e-index.png` });
await p.hover('.menue .hat:nth-child(1)'); await p.waitForTimeout(400);
assert.equal(await stil('.klapp', 'visibility'), 'visible'); await p.hover('.klapp li:nth-child(5) a'); assert.equal(await stil('.klapp', 'visibility'), 'visible');
await p.screenshot({ path: `${ziel}/e-menue.png` });
// Nach-oben-Knopf
await p.click('.hoch'); await p.waitForTimeout(2500); assert(await y() < 5, 'Nach oben'); assert.equal(await stil('.hoch', 'visibility'), 'hidden');
// Handy und reduzierte Bewegung: keine Mauseffekte
for (const o of [{ viewport: { width: 390, height: 724 }, isMobile: true, hasTouch: true }, { viewport: { width: 1440, height: 900 }, reducedMotion: 'reduce' }]) {
  const q = await b.newPage(o); await q.goto(url); assert.equal(await q.locator('.licht').count(), 0);
  if (o.isMobile) {
    await q.evaluate(() => scrollTo({ top: 1500, behavior: 'instant' })); await q.waitForTimeout(1500); await q.screenshot({ path: `${ziel}/e-handy.png` });
    await q.click('.burger'); await q.waitForTimeout(500); await q.screenshot({ path: `${ziel}/e-handymenue.png` });
  }
  await q.close();
}
assert.deepEqual(fehler, []); console.log('Effekte ok, Neigung', grad); await b.close();
