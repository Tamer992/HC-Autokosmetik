// Prüft alle Unterseiten im Unterordner /HC-Autokosmetik/ wie bei GitHub, mit eigenem Server.
// Aufruf: node werkzeug/unterseiten.mjs <Zielordner> [Teil/Teile, z. B. 1/3 für drei gleichzeitige Läufe]
import { createRequire } from 'node:module';
import assert from 'node:assert';
import fs from 'node:fs';
import http from 'node:http';
import path from 'node:path';
const nm = 'C:/Users/TK/Desktop/Kunden/MM-Cleaner/node_modules/';
const { chromium } = createRequire(nm)('playwright-core');
const axe = fs.readFileSync(nm + 'axe-core/axe.min.js', 'utf8'), wurzel = path.resolve(import.meta.dirname, '..'), [, , ziel, teile = '1/1'] = process.argv, [teil, von] = teile.split('/').map(Number);
fs.mkdirSync(ziel, { recursive: true });
const art = { '.html': 'text/html', '.css': 'text/css', '.js': 'text/javascript', '.webp': 'image/webp', '.svg': 'image/svg+xml', '.woff2': 'font/woff2', '.mp4': 'video/mp4', '.jpg': 'image/jpeg', '.png': 'image/png' };
const datei = u => { let f = u.startsWith('/HC-Autokosmetik/') && path.join(wurzel, u.slice(17)); if (f && u.endsWith('/')) f = path.join(f, 'index.html'); return f && f.startsWith(wurzel) && fs.existsSync(f) && fs.statSync(f).isFile() ? f : null; };
const server = http.createServer((q, a) => {
  const f = datei(decodeURIComponent(q.url.split('?')[0]));
  a.writeHead(f ? 200 : 404, { 'content-type': f ? art[path.extname(f)] || 'application/octet-stream' : 'text/html' }); fs.createReadStream(f || path.join(wurzel, '404.html')).pipe(a);
}).listen(0, '127.0.0.1'); await new Promise(r => server.once('listening', r));
const basis = `http://127.0.0.1:${server.address().port}/HC-Autokosmetik/`;
const SEITEN = JSON.parse(fs.readFileSync(path.join(wurzel, 'werkzeug/seiten.json'), 'utf8')), OHNE = ['impressum/', 'datenschutz/', '404.html'];
delete SEITEN['']; // Startseite prüft pruefen.mjs

// Alle Links aller Seiten: Datei vorhanden, Anker vorhanden, jede Seite ist verlinkt
const verlinkt = new Set(), inhalte = new Map(), lies = f => { if (!inhalte.has(f)) inhalte.set(f, fs.readFileSync(f, 'utf8')); return inhalte.get(f); };
for (const s of ['', ...Object.keys(SEITEN)]) {
  const text = lies(datei('/HC-Autokosmetik/' + s || '/HC-Autokosmetik/')); assert(!text.includes('data-folgt'), s + ': Link ohne Ziel');
  for (const [, roh] of text.matchAll(/(?:href|src)="([^"]+)"/g)) {
    const u = new URL(roh.replaceAll('&amp;', '&'), basis + s); assert(roh !== '#', s + ': toter Link'); if (u.origin !== new URL(basis).origin) continue;
    const f = datei(decodeURIComponent(u.pathname)); assert(f, `${s}: ${roh} fehlt`); if (u.pathname.slice(17) !== s) verlinkt.add(u.pathname.slice(17));
    if (u.hash) assert(lies(f).includes(`id="${u.hash.slice(1)}"`), `${s}: Anker ${roh} fehlt`);
  }
}
for (const s of Object.keys(SEITEN)) assert(s === '404.html' || verlinkt.has(s), 'nicht verlinkt: ' + s);
console.log(Object.keys(SEITEN).length + ' Unterseiten, alle Links ok');

const b = await chromium.launch({ executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe' });
let schlecht = 0, gut = 0;
const pruefe = async ([s, w, h, bewegt]) => {
  const p = await b.newPage({ viewport: { width: w, height: h }, isMobile: w < 800, hasTouch: w < 800, reducedMotion: bewegt ? 'no-preference' : 'reduce' }), f = [], n = s.replaceAll('/', '_').replace(/_$/, '') + '-' + w, soll = SEITEN[s];
  p.on('console', m => m.type() === 'error' && f.push(m.text())); p.on('pageerror', e => f.push(e.message)); p.on('response', r => r.status() >= 400 && f.push(r.status() + ' ' + r.url()));
  await p.goto(basis + s, { waitUntil: 'load' }); await p.waitForTimeout(bewegt ? 2600 : 200);
  const m = await p.evaluate(() => {
    const e = document.documentElement, c = x => getComputedStyle(x), t = [...document.querySelectorAll('body *')].filter(x => [...x.childNodes].some(y => y.nodeType === 3 && y.data.trim()) && !x.matches('script, style') && x.checkVisibility()), k = document.querySelector('.auftakt .knopf');
    return { ueber: e.scrollWidth - e.clientWidth, klein: t.filter(x => parseFloat(c(x).fontSize) < 15 || !c(x).fontFamily.startsWith('Lato')).map(x => x.className + x.tagName + c(x).fontSize),
      knopf: [...new Set([...document.querySelectorAll('.knopf')].map(x => c(x).font.split(' ').slice(0, 2).join(' ')))].join(), h1: document.querySelectorAll('h1').length, gross: c(document.querySelector('h1 strong') || document.querySelector('h1')).fontSize, h2: c(document.querySelector('h2')).fontSize,
      knopfUnten: k ? Math.round(k.getBoundingClientRect().bottom) : 0, raus: t.filter(x => { const r = x.getBoundingClientRect(); return !x.closest('.strecke, .ueberblick, .weg, .sprung, .buehne, .m-mass ol') && r.width && (r.right > innerWidth + 1 || r.left < -1); }).map(x => x.tagName + ' ' + x.textContent.trim().slice(0, 30)),
      eng: innerWidth < 800 ? [...document.querySelectorAll('main a, main button, main label, main summary')].filter(x => x.checkVisibility() && !x.closest('.gebiet, small, form, .kontakt, p, dd, .punkte')).filter(x => x.getBoundingClientRect().height < 40).map(x => x.textContent.trim().slice(0, 30) + ' ' + Math.round(x.getBoundingClientRect().height)) : [],
      hochkant: [...document.querySelectorAll('.strecke')].some(x => x.scrollHeight > x.clientHeight), krumen: document.querySelectorAll('.krumen li').length, orte: document.querySelectorAll('.orte li a').length,
      noindex: document.querySelector('[name=robots]')?.content, titel: document.title.length, text: document.querySelector('[name=description]').content.length, leistung: [...document.querySelectorAll('[name=leistung]:checked')].map(x => x.value).join(), nachricht: document.querySelector('textarea')?.value };
  });
  await p.evaluate(async () => { document.documentElement.style.scrollBehavior = 'auto'; for (let y = 0; y < document.body.scrollHeight; y += 600) { scrollTo(0, y); await new Promise(r => setTimeout(r, 50)); } document.querySelector('.strecke')?.scrollTo(9999, 0); }); if (bewegt) await p.waitForTimeout(1500);
  await p.waitForFunction(() => [...document.images].every(i => i.complete || i.closest('.strecke, .bilder, details:not([open])')), null, { timeout: 9000 }).catch(() => f.push('Bild lädt nicht'));
  const leer = await p.evaluate(() => [...document.images].filter(i => i.complete && !i.naturalWidth && !i.closest('.bilder')).map(i => i.src)); if (leer.length) f.push('Bild fehlt: ' + leer);
  await p.evaluate(() => scrollTo(0, 0)); await p.addScriptTag({ content: axe });
  const v = await p.evaluate(async () => (await axe.run(document, { runOnly: ['wcag2a', 'wcag2aa', 'wcag21aa', 'best-practice'] })).violations.map(v => `${v.id} x${v.nodes.length}: ${v.nodes.slice(0, 2).map(n => n.target + ' ' + (n.any[0]?.message || '').slice(0, 130)).join(' | ')}`));
  const tot = await p.evaluate(() => [...document.querySelectorAll('a, button, summary, input, select, textarea')].filter(x => x.checkVisibility() && !(innerWidth > 860 && x.matches('details[open] > summary')) && getComputedStyle(x).pointerEvents === 'none').map(x => 'nicht anklickbar: ' + x.textContent.trim().slice(0, 40)));
  const maengel = [...f, ...v, ...tot, ...m.klein.slice(0, 4), ...m.raus.slice(0, 4), ...m.eng.slice(0, 6)];
  if (m.ueber > 0) maengel.push('Überlauf ' + m.ueber); if (m.hochkant) maengel.push('Bildreihe lässt sich senkrecht verschieben');
  if (m.knopf !== (w > 2000 ? '700 17px' : '700 15px') || m.h1 !== 1 || !/noindex/.test(m.noindex) || m.titel > 60 || m.text > 160 || m.orte !== 22) maengel.push(JSON.stringify(m));
  if (m.krumen !== (s === '404.html' ? 0 : soll.weg)) maengel.push('Brotkrumen ' + m.krumen);
  if (!OHNE.includes(s) && (m.leistung !== soll.leistung || m.nachricht !== (soll.anliegen && 'Anfrage zu: ' + soll.anliegen))) maengel.push(`Formular: ${m.leistung} / ${m.nachricht}`);
  if (m.knopfUnten > h && !s.startsWith('kontakt')) maengel.push('Hauptknopf unter dem Rand: ' + m.knopfUnten);
  if (bewegt) await p.screenshot({ path: `${ziel}/${n}.png` }); maengel.length ? schlecht++ : gut++;
  if (maengel.length) console.log(n, m.gross, m.h2, '\n  ' + maengel.join('\n  ')); await p.close();
};
// Eine Seite je Bauart in allen Breiten und mit Bewegung, alle anderen am Handy und am PC
const breiten = [[360, 640], [390, 724], [844, 390], [768, 1024], [1024, 768], [1240, 800], [1440, 900], [2560, 1440]];
// Bilderwand auf Über uns: jeder Filter zeigt die richtigen Bilder
{ const q = await b.newPage({ viewport: { width: 1440, height: 900 }, reducedMotion: 'reduce' }); await q.goto(basis + 'ueber-uns-werkstatt/');
  for (const [f, soll] of [['fahrzeug', 4], ['felge', 2], ['veredelung', 2], ['alle', 8]]) { await q.click(`.werkstatt label:has([value=${f}])`); assert.equal(await q.locator('.wand li:visible').count(), soll, 'Bilderfilter ' + f); } await q.close(); }
const VERTRETER = ['felgenaufbereitung/', 'felgenveredelung/', 'fahrzeugaufbereitung/', 'felgenveredelung/pulverbeschichtung/', 'felgenaufbereitung/speyer/', 'fahrzeugaufbereitung/dellenentfernung/', 'ueber-uns-werkstatt/', 'kontakt/', 'impressum/', '404.html'];
VERTRETER.forEach(s => assert(SEITEN[s], s));
const offen = Object.keys(SEITEN).flatMap(s => breiten.filter(([w]) => VERTRETER.includes(s) || w === 390 || w === 1440).map(([w, h]) => [s, w, h, VERTRETER.includes(s)])).filter((_, i) => i % von === teil - 1);
const bedienung = async () => {
  const p = await b.newPage({ viewport: { width: 1440, height: 900 } });
  await p.goto(basis); await p.locator('.lader').waitFor({ state: 'hidden' }); await p.click('.bereiche .b'); await p.waitForURL(basis + 'felgenaufbereitung/');
  for (const [i, w] of [[2, 'Felgenkratzer'], [3, 'entlacken'], [4, 'CNC'], [1, 'Bordstein']]) { await p.click(`.patient [for=s${i}]`); await p.waitForTimeout(300); assert.equal(await p.locator('.rat > div:visible').count(), 1); assert((await p.locator('.rat > div:visible').innerText()).includes(w), w); await p.waitForTimeout(700); }
  await p.focus('#s1'); await p.keyboard.press('ArrowRight'); assert(await p.isChecked('#s2'), 'Pfeiltaste'); await p.click('.patient [for=s4]'); await p.click('.rat > div:visible a'); await p.waitForURL('**/cnc-glanzdrehen/');
  await p.click('.krumen li:nth-child(2) a'); await p.waitForURL(basis + 'felgenaufbereitung/'); await p.click('.staedte a:has-text("Mannheim")'); await p.waitForURL('**/mannheim/'); await p.click('.kopf .logo'); await p.waitForURL(basis);
  // Rundgang: jeder Bereich zeigt Links mit Ziel
  for (const s of ['', 'fahrzeugaufbereitung/']) { await p.goto(basis + s); if (!s) await p.locator('.lader').waitFor({ state: 'hidden' }); for (const id of await p.$$eval('.buehne .reiter input', l => l.map(x => x.id))) { await p.locator(`.buehne .reiter label:has(#${id})`).click(); const ziele = await p.$$eval('.rund-liste a', l => l.map(a => a.getAttribute('href'))); assert(ziele.length && ziele.every(z => z && z.endsWith('/')), `${s} ${id}: ${ziele}`); } }
  // Vorher/Nachher-Regler mit der Tastatur
  await p.goto(basis + 'felgenaufbereitung/bordsteinschaden/'); await p.waitForTimeout(2000); await p.focus('.schieber input'); const vorher = await p.inputValue('.schieber input'); for (let i = 0; i < 10; i++) await p.keyboard.press('ArrowRight'); assert.notEqual(await p.inputValue('.schieber input'), vorher); await p.locator('.schieber').screenshot({ path: ziel + '/regler.png' });
  // Unbekannte Adresse: Fehlerseite mit Gestaltung und Weg zurück
  const r404 = await p.goto(basis + 'gibt/es/nicht/'); assert.equal(r404.status(), 404); assert.equal(await p.evaluate(() => getComputedStyle(document.body).fontFamily.startsWith('Lato')), true); await p.click('main .knopf'); await p.waitForURL(basis);
  await p.goto(basis + 'impressum/'); await p.click('.kopf .knopf'); await p.waitForURL(basis + 'kontakt/#kontakt');
  const h = await b.newPage({ viewport: { width: 390, height: 724 }, isMobile: true, hasTouch: true }); await h.goto(basis + 'felgenaufbereitung/mannheim/'); await h.click('.burger'); await h.click('.mobil details:first-of-type summary'); await h.waitForTimeout(500); await h.screenshot({ path: ziel + '/menue-handy.png' });
  await h.click('.mobil a:has-text("Alle Leistungen im Überblick")'); await h.waitForURL(basis + 'felgenaufbereitung/'); await h.click('.burger'); await h.click('.mobil a:text-is("Über uns")'); await h.waitForURL(basis + 'ueber-uns-werkstatt/');
  await h.goto(basis + 'felgenaufbereitung/cnc-glanzdrehen/'); await h.click('.auftakt .knopf'); await h.waitForTimeout(1200); assert(await h.locator('form').evaluate(e => e.getBoundingClientRect().top < innerHeight * 1.6), 'Termin anfragen führt nicht zum Formular');
  const r = await b.newPage({ reducedMotion: 'reduce' }); await r.goto(basis + 'felgenaufbereitung/cnc-glanzdrehen/'); assert.deepEqual(await r.evaluate(() => document.getAnimations().map(a => a.animationName).filter(Boolean)), [], 'Bewegung trotz Einstellung');
  const o = await (await b.newContext({ javaScriptEnabled: false })).newPage(); await o.goto(basis + 'felgenaufbereitung/'); await o.click('.patient [for=s2]'); assert((await o.locator('.rat > div:visible').innerText()).includes('Felgenkratzer'), 'ohne Skript');
  console.log('Menü und Bedienung ok');
};
await Promise.all([teil > 1 ? 0 : bedienung().catch(e => { schlecht++; console.log('BEDIENUNG', e.message.slice(0, 600)); }), ...Array.from({ length: 4 }, async () => { while (offen.length) { const x = offen.shift(); await pruefe(x).catch(e => { schlecht++; console.log(x.join(' '), e.message.slice(0, 300)); }); } })]);
console.log(`${gut} Ansichten ok, ${schlecht} mit Mängeln`);
await b.close(); server.close(); process.exit(schlecht ? 1 : 0);
