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
  const stand = () => p.textContent('.stand'), foto = async n => { await p.waitForTimeout(500); assert.deepEqual(await p.evaluate(async () => (await axe.run('form')).violations.map(v => v.id + ' ' + v.nodes[0].target)), [], 'axe in Bild ' + n); await p.screenshot({ path: `${ziel}/f-${w}-${n}.png` }); };
  await p.locator('.kontakt').evaluate(e => scrollTo({ top: e.offsetTop - 60, behavior: 'instant' })); await p.waitForTimeout(1200);
  if (w < 500) { await foto(0); await p.locator('form').evaluate(e => scrollTo({ top: e.getBoundingClientRect().top + scrollY - 80, behavior: 'instant' })); }
  await foto(1);
  // Erst ankreuzen, mehrere Leistungen gehen zusammen
  await p.click('.stufe:not([hidden]) .weiter'); assert((await p.textContent('#e-leistung')).startsWith('Bitte')); assert.equal(await stand(), 'Schritt 1 von 4');
  for (const l of ['Innenraum', 'Lack']) await p.click(`.kacheln label:has([value="${l}"])`);
  assert.equal(await p.textContent('#e-leistung'), ''); await foto(6);
  await p.click('.stufe:not([hidden]) .weiter'); assert.equal(await stand(), 'Schritt 2 von 4');
  const wahl = p.locator('.datei input'), anzahl = () => p.evaluate(() => [document.querySelectorAll('.fotos li').length, document.querySelector('.datei input').files.length]);
  await wahl.setInputFiles([bild('bronze'), bild('chrom')]); await wahl.setInputFiles([{ name: 'felge.webp', mimeType: 'image/webp', buffer: readFileSync(bild('schwarz')) }, { name: 'brief.txt', mimeType: 'text/plain', buffer: Buffer.from('x') }]);
  assert.deepEqual(await anzahl(), [3, 3]); assert((await p.textContent('#e-fotos')).includes('Nicht alles'));
  await p.click('[aria-label="Foto 1 entfernen"]'); assert.deepEqual(await anzahl(), [2, 2]); assert.equal(await p.textContent('#e-fotos'), '');
  assert(await p.$$eval('.fotos img', l => Promise.all(l.map(i => i.decode())).then(() => l.every(i => i.naturalWidth > 0))), 'Vorschaubilder');
  await foto(2);
  await wahl.setInputFiles(['bronze', 'chrom', 'schwarz', 'candy-rot', 'candy-blau'].map(bild)); assert.deepEqual(await anzahl(), [6, 6]);
  await p.click('.stufe:not([hidden]) .weiter'); assert.equal(await stand(), 'Schritt 3 von 4');
  await p.click('.zurueck'); assert.equal((await anzahl())[0], 6); await p.click('.stufe:not([hidden]) .weiter');
  // Doppelklick darf keine Frage überspringen
  await p.locator('.stufe:not([hidden]) .kacheln label').first().dblclick({ delay: 10 }); await p.waitForTimeout(500); assert.equal(await stand(), 'Schritt 4 von 4'); await p.click('.zurueck');
  // Tastatur: Pfeil wählt nur aus, Enter geht weiter
  await p.focus('[name=wann]'); await p.keyboard.press('ArrowDown'); await p.waitForTimeout(400); assert.equal(await stand(), 'Schritt 3 von 4');
  await foto(3); await p.keyboard.press('Enter'); await p.waitForTimeout(400); assert.equal(await stand(), 'Schritt 4 von 4');
  await p.click('form .stufe:not([hidden]) .knopf'); assert.equal(await p.$$eval('[aria-invalid=true]', l => l.length), 3);
  assert.equal(await p.evaluate(() => document.activeElement.name), 'name'); await foto(4);
  await p.fill('[name=name]', 'Test'); await p.fill('[name=kontakt]', '0621 123456'); await p.fill('[name=plz]', '67069'); assert.equal(await p.locator('[aria-invalid=true]').count(), 0);
  assert.deepEqual(await p.evaluate(() => { const d = new FormData(document.querySelector('form')); return [d.getAll('leistung').join(), d.get('wann'), d.getAll('fotos').length]; }), ['Innenraum,Lack', 'In den nächsten 2 Wochen', 6]);
  await p.click('form .stufe:not([hidden]) .knopf'); assert((await p.textContent('.danke')).startsWith('Danke')); await foto(5);
  assert(await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth), 'Überlauf');
  await p.evaluate(() => document.querySelector('[data-anfrage]').click()); // darf nach dem Absenden nichts kaputt machen
  assert.deepEqual(fehler, []); console.log(w, 'Formular ok');
}));
await b.close();
