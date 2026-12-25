// Prüft Menü, Rundgang ums Auto und am Handy den Farbwähler. Aufruf: node werkzeug/rundgang.mjs <Zielordner>, Vorschau muss auf Port 8880 laufen
import { createRequire } from 'node:module';
import assert from 'node:assert';
const { chromium } = createRequire('C:/Users/TK/Desktop/Kunden/MM-Cleaner/node_modules/')('playwright-core');
const ziel = process.argv[2], b = await chromium.launch({ executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe' });
const namen = ['Wäsche', 'Lack', 'Versiegelung', 'Dellen und Kratzer', 'Scheiben', 'Innenraum', 'Leder'];
await Promise.all([[1440, 900], [390, 724]].map(async ([w, h]) => {
  const p = await b.newPage({ viewport: { width: w, height: h }, isMobile: w < 500, hasTouch: w < 500 }), fehler = [];
  p.on('pageerror', e => fehler.push(e.message)); let weg = 0;
  p.on('requestfailed', r => { weg += r.url().includes(':8880') && r.failure().errorText.includes('REFUSED'); });
  // der Vorschau-Server lehnt unter Last Verbindungen ab, dann fehlt Skript oder Gestaltung
  for (let i = 0; i < 4; i++) { weg = 0; await p.goto('http://127.0.0.1:8880/'); await p.locator('.lader').waitFor({ state: 'hidden' }); await p.waitForTimeout(1500); if (!weg) break; }
  assert.equal(weg, 0, 'Vorschau-Server überlastet');
  if (w > 500) { // Menü: alle Punkte bleiben weiß, egal wo die Maus steht
    for (const n of [1, 2, 3, 4, 5]) {
      await p.hover(`.menue > li:nth-child(${n}) > a`); await p.waitForTimeout(400);
      assert.deepEqual(await p.$$eval('.menue > li > a', l => [...new Set(l.map(a => getComputedStyle(a).color))]), ['rgb(255, 255, 255)']);
      if (n === 3) { const k = await p.locator('.klapp.breit').boundingBox(); assert(k.x >= 0 && k.x + k.width <= w, 'Menü ragt hinaus'); }
      if (n === 1 || n === 3) await p.screenshot({ path: `${ziel}/r-menue${n}.png` });
    }
    await p.mouse.move(5, 700);
  }
  await p.locator('.buehne').evaluate(e => scrollTo({ top: e.getBoundingClientRect().top + scrollY - (innerWidth > 500 ? 60 : 50), behavior: 'instant' })); await p.waitForTimeout(1500);
  await p.screenshot({ path: `${ziel}/r-${w}-0.png` });
  assert.deepEqual(await p.$$eval('.punkte label, .reiter label, .wahl label, .burger, summary, a', l => [...new Set(l.map(e => getComputedStyle(e).webkitTapHighlightColor))]), ['rgba(0, 0, 0, 0)'], 'Beim Tippen erscheint ein farbiges Viereck');
  if (w < 861) { // Auto (11,4 % bis 90 % des Rahmens) ganz im Bild und mittig
    const r = await p.locator('.rahmen').boundingBox(), l = r.x + r.width * .114, re = w - r.x - r.width * .9;
    assert(l > 10 && Math.abs(l - re) < 4, `Auto nicht mittig: ${l} / ${re}`); assert(r.x <= 0 && r.x + r.width >= w, 'Rand neben dem Autofoto');
  }
  for (const [i, n] of namen.entries()) {
    const luecke = p.evaluate(ms => new Promise(fertig => { // kleinste Deckung aller Nahbilder zusammen
      let min = 1; const ende = performance.now() + ms;
      const mess = () => { min = Math.min(min, 1 - [...document.querySelectorAll('.szene')].reduce((d, s) => d * (1 - getComputedStyle(s).opacity), 1)); performance.now() < ende ? requestAnimationFrame(mess) : fertig(min); };
      mess();
    }), 1700);
    await p.locator('.reiter label').nth(i + 1).click(); const min = await luecke;
    if (i) assert(min > .99, `Auto scheint durch beim Wechsel zu ${n}: ${min}`);
    assert.equal(await p.locator('.szene.an').getAttribute('data-b'), n); assert((await p.textContent('.buehne .knopf')).startsWith(n));
    assert(await p.locator('.szene.an').evaluate(e => e.naturalWidth > 0), 'Bild fehlt: ' + n);
    for (const a of await p.locator('.tafel.an a').all()) await a.click({ trial: true, timeout: 4000 }); // trifft der Klick wirklich den Link?
    const ueber = await p.evaluate(() => document.querySelector('.tafel.an .rund-liste').getBoundingClientRect().bottom - document.querySelector('.buehne .knopf').getBoundingClientRect().top);
    assert(ueber < 0, 'Text läuft in den Knopf: ' + n); await p.screenshot({ path: `${ziel}/r-${w}-${i + 1}.png` });
  }
  await p.locator('.reiter label').first().click(); await p.waitForTimeout(1200);
  if (w > 500) { // breites, flaches Fenster: der Text endet vor dem Heck
    await p.setViewportSize({ width: 1813, height: 769 }); await p.waitForTimeout(1200);
    const [text, heck] = await p.evaluate(() => { const r = document.querySelector('.rahmen').getBoundingClientRect(), g = document.createRange(); g.selectNodeContents(document.querySelector('.rund-satz')); return [g.getBoundingClientRect().right, r.x + r.width * .14]; });
    assert(text > 0 && text < heck, `Text liegt auf dem Auto: ${text} / ${heck}`); await p.setViewportSize({ width: w, height: h }); await p.waitForTimeout(600);
  }
  await p.locator('.punkte label[for=b6]').click(); assert.equal(await p.inputValue('.reiter :checked'), 'Innenraum');
  await p.click('.buehne .knopf'); await p.waitForTimeout(900);
  assert(await p.isChecked('form [value=Innenraum]'));
  if (w < 861) { // Farbwähler: Felge und Text zusammen im Bild, Höhe springt beim Wechsel nicht
    await p.locator('.rad').evaluate(e => scrollTo({ top: e.getBoundingClientRect().top + scrollY - 64, behavior: 'instant' })); await p.waitForTimeout(900);
    assert.equal(await p.locator('.hoch.an').count(), 0, 'Pfeil liegt auf dem Farbwähler');
    const hoehen = new Set();
    for (const i of [1, 2, 3, 0]) {
      await p.locator('.wahl label').nth(i).click(); await p.waitForTimeout(700);
      const m = await p.evaluate(() => ({ rad: document.querySelector('.rad').getBoundingClientRect().top, text: document.querySelector('.wahl .text').getBoundingClientRect().bottom, hoch: document.querySelector('.waehler').offsetHeight }));
      assert(m.rad >= 50 && m.text <= h, `Felge und Text nicht zusammen im Bild: ${JSON.stringify(m)}`); hoehen.add(m.hoch);
      await p.screenshot({ path: `${ziel}/f-${w}-${i}.png` });
    }
    assert.equal(hoehen.size, 1, 'Farbwähler springt: ' + [...hoehen]);
  }
  assert.deepEqual(fehler, []); console.log(w, 'Rundgang ok'); await p.close();
}));
await b.close();
