// Prüft das Anfrageformular mit Fotos. Aufruf: node werkzeug/formular.mjs <Zielordner>, Vorschau muss auf Port 8880 laufen
import { createRequire } from 'node:module';
import assert from 'node:assert';
import { readFileSync } from 'node:fs';
const { chromium } = createRequire('C:/Users/TK/Desktop/Kunden/MM-Cleaner/node_modules/')('playwright-core');
const ziel = process.argv[2], b = await chromium.launch({ executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe' });
const axe = readFileSync('C:/Users/TK/Desktop/Kunden/MM-Cleaner/node_modules/axe-core/axe.min.js', 'utf8');
const bild = n => new URL(`../bilder/felge-${n}.webp`, import.meta.url).pathname.slice(1);
await Promise.all([[1440, 900], [390, 724]].map(async ([w, h]) => {
  const p = await b.newPage({ viewport: { width: w, height: h }, isMobile: w < 500, hasTouch: w < 500 }), fehler = [];
  p.on('pageerror', e => fehler.push(e.message));
  let weg = 0; p.on('requestfailed', r => { weg += r.url().includes(':8880') && r.failure().errorText.includes('REFUSED'); });
  for (let i = 0; i < 4; i++) { weg = 0; await p.goto('http://127.0.0.1:8880/'); await p.locator('.lader').waitFor({ state: 'hidden' }); await p.waitForTimeout(1200); if (!weg) break; }
  assert.equal(weg, 0, 'Vorschau-Server überlastet');
  await p.addScriptTag({ content: axe });
  const gewaehlt = () => p.textContent('.arbeiten:not(.zeit) summary b'), foto = async n => { await p.waitForTimeout(500); assert.deepEqual(await p.evaluate(async () => (await axe.run('form')).violations.map(v => v.id + ' ' + v.nodes[0].target)), [], 'axe in Bild ' + n); await p.screenshot({ path: `${ziel}/f-${w}-${n}.png` }); };
  await p.locator('.kontakt').evaluate(e => scrollTo({ top: e.offsetTop - 60, behavior: 'instant' })); await p.waitForTimeout(1200);
  if (w < 500) { await foto(0); await p.locator('form').evaluate(e => scrollTo({ top: e.getBoundingClientRect().top + scrollY - 80, behavior: 'instant' })); }
  await foto(1);
  // Kompakt: am Handy passt die ganze Karte unter die Kopfleiste
  const hoehe = await p.locator('form').evaluate(e => e.offsetHeight); console.log(w, 'Formularhöhe', hoehe); assert(hoehe <= (w < 500 ? 660 : 480), 'Formular zu lang: ' + hoehe);
  // Leer absenden: drei Fehler, der erste bekommt den Fokus
  await p.click('form > .knopf'); assert((await p.textContent('#e-leistung')).startsWith('Bitte')); assert.deepEqual(await p.$$eval('[aria-invalid=true]', l => l.map(e => getComputedStyle(e).borderColor)), ['rgb(217, 10, 20)', 'rgb(217, 10, 20)']);
  assert.equal(await p.evaluate(() => document.activeElement.tagName), 'SUMMARY'); await foto(4);
  // Mehrere Arbeiten ankreuzen, die Karte bleibt gleich hoch, die Liste ragt nicht aus dem Bild
  const vorher = await p.locator('form').evaluate(e => e.offsetHeight); await p.click('.arbeiten:not(.zeit) summary');
  for (const l of ['Innenraum', 'Lack']) await p.click(`.arbeiten-liste label:has([value="${l}"])`);
  assert.equal(await p.textContent('#e-leistung'), ''); assert.equal(await gewaehlt(), 'Innenraum reinigen, Lack polieren'); await foto(6);
  const k = await p.locator('.arbeiten:not(.zeit) .arbeiten-liste').boundingBox(); assert(k.x >= 0 && k.x + k.width <= w, 'Liste ragt hinaus'); assert(await p.locator('form').evaluate(e => e.offsetHeight) <= vorher);
  await p.click('.arbeiten-liste .knopf'); assert(!await p.locator('.arbeiten:not(.zeit) .arbeiten-liste').isVisible(), 'Fertig schließt nicht');
  // Tastatur: Enter öffnet, Leertaste kreuzt an, Escape schließt. Klick daneben schließt auch
  await p.focus('.arbeiten:not(.zeit) summary'); await p.keyboard.press('Enter'); await p.keyboard.press('Tab'); await p.keyboard.press('Space'); assert((await gewaehlt()).startsWith('Außen waschen')); await p.keyboard.press('Space');
  await p.keyboard.press('Escape'); assert(!await p.locator('.arbeiten:not(.zeit) .arbeiten-liste').isVisible()); assert.equal(await p.evaluate(() => document.activeElement.tagName), 'SUMMARY');
  await p.click('.arbeiten:not(.zeit) summary'); await p.click('form h3'); assert(!await p.locator('.arbeiten:not(.zeit) .arbeiten-liste').isVisible(), 'Klick daneben schließt nicht');
  const wahl = p.locator('.datei input'), anzahl = () => p.evaluate(() => [document.querySelectorAll('.fotos li').length, document.querySelector('.datei input').files.length]);
  await wahl.setInputFiles([bild('bronze'), bild('chrom')]); await wahl.setInputFiles([{ name: 'felge.webp', mimeType: 'image/webp', buffer: readFileSync(bild('schwarz')) }, { name: 'brief.txt', mimeType: 'text/plain', buffer: Buffer.from('x') }]);
  assert.deepEqual(await anzahl(), [3, 3]); assert((await p.textContent('#e-fotos')).includes('Nicht alles'));
  await p.click('[aria-label="Foto 1 entfernen"]'); assert.deepEqual(await anzahl(), [2, 2]); assert.equal(await p.textContent('#e-fotos'), '');
  assert(await p.$$eval('.fotos img', l => Promise.all(l.map(i => i.decode())).then(() => l.every(i => i.naturalWidth > 0))), 'Vorschaubilder');
  await foto(2);
  await wahl.setInputFiles(['bronze', 'chrom', 'schwarz', 'candy-rot', 'candy-blau'].map(bild)); assert.deepEqual(await anzahl(), [6, 6]);
  // Zeitpunkt: Antippen wählt und schließt, auch bei der schon gewählten Antwort. Pfeiltasten lassen offen, Enter schließt ohne abzusenden
  const zeit = () => p.textContent('.zeit summary b'), offen = () => p.locator('.zeit .arbeiten-liste').isVisible();
  await p.click('.zeit summary'); await foto(7); const zl = await p.locator('.zeit .arbeiten-liste').boundingBox(); assert(zl.x >= 0 && zl.x + zl.width <= w, 'Zeitliste ragt hinaus');
  await p.click('.zeit label:has([value="Später"])'); assert.equal(await zeit(), 'Später'); assert(!await offen(), 'Antippen schließt nicht');
  await p.click('.zeit summary'); await p.click('.zeit [value="Später"]'); assert(!await offen(), 'Gewählte Antwort schließt nicht');
  await p.focus('.zeit summary'); await p.keyboard.press('Enter'); await p.keyboard.press('Tab'); await p.keyboard.press('ArrowUp'); assert.equal(await zeit(), 'In den nächsten 2 Wochen'); assert(await offen(), 'Pfeiltaste schließt zu früh');
  await p.keyboard.press('Enter'); assert(!await offen()); assert.equal(await p.locator('.danke').count(), 0, 'Enter schickt ab');
  await p.click('.zeit summary'); await p.click('.arbeiten:not(.zeit) summary'); assert(!await offen(), 'Zwei Listen offen'); await p.keyboard.press('Escape');
  await p.fill('[name=name]', 'Test'); await p.fill('[name=kontakt]', '0621 123456'); assert.equal(await p.locator('[aria-invalid=true]').count(), 0); await foto(3);
  assert.deepEqual(await p.evaluate(() => { const d = new FormData(document.querySelector('form')); return [d.getAll('leistung').join(), d.get('wann'), d.getAll('fotos').length]; }), ['Innenraum,Lack', 'In den nächsten 2 Wochen', 6]);
  await p.click('form > .knopf'); assert((await p.textContent('.danke')).startsWith('Danke')); await foto(5);
  assert(await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth), 'Überlauf');
  await p.evaluate(() => document.querySelector('[data-anfrage]').click()); // darf nach dem Absenden nichts kaputt machen
  assert.deepEqual(fehler, []); console.log(w, 'Formular ok');
}));
await b.close();
