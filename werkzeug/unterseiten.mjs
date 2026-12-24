// Prüft die Unterseiten im Unterordner /HC-Autokosmetik/ wie bei GitHub, mit eigenem Server. Aufruf: node werkzeug/unterseiten.mjs <Zielordner>
import { createRequire } from 'node:module';
import assert from 'node:assert';
import fs from 'node:fs';
import http from 'node:http';
import path from 'node:path';
const nm = 'C:/Users/TK/Desktop/Kunden/MM-Cleaner/node_modules/';
const { chromium } = createRequire(nm)('playwright-core');
const axe = fs.readFileSync(nm + 'axe-core/axe.min.js', 'utf8'), wurzel = path.resolve(import.meta.dirname, '..'), ziel = process.argv[2];
fs.mkdirSync(ziel, { recursive: true });
const art = { '.html': 'text/html', '.css': 'text/css', '.js': 'text/javascript', '.webp': 'image/webp', '.svg': 'image/svg+xml', '.woff2': 'font/woff2', '.mp4': 'video/mp4', '.jpg': 'image/jpeg', '.png': 'image/png' };
const server = http.createServer((q, a) => {
  const u = decodeURIComponent(q.url.split('?')[0]); let f = u.startsWith('/HC-Autokosmetik/') && path.join(wurzel, u.slice(17)); if (f && u.endsWith('/')) f = path.join(f, 'index.html');
  if (!f || !f.startsWith(wurzel) || !fs.existsSync(f)) { a.writeHead(404); return a.end(); }
  a.writeHead(200, { 'content-type': art[path.extname(f)] || 'application/octet-stream' }); fs.createReadStream(f).pipe(a);
}).listen(0, '127.0.0.1'); await new Promise(r => server.once('listening', r));
const basis = `http://127.0.0.1:${server.address().port}/HC-Autokosmetik/`;
const SEITEN = { 'felgenaufbereitung/': 'Felgenaufbereitung', 'felgenaufbereitung/cnc-glanzdrehen/': 'CNC-Glanzdrehen', 'felgenaufbereitung/mannheim/': 'Felgenaufbereitung für Mannheim' };
const b = await chromium.launch({ executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe' });
let schlecht = 0;
const pruefe = async ([s, w, h]) => {
  const p = await b.newPage({ viewport: { width: w, height: h }, isMobile: w < 800, hasTouch: w < 800 }), f = [], n = s.split('/').at(-2) + '-' + w;
  p.on('console', m => m.type() === 'error' && f.push(m.text())); p.on('pageerror', e => f.push(e.message)); p.on('response', r => r.status() >= 400 && f.push(r.status() + ' ' + r.url()));
  await p.goto(basis + s, { waitUntil: 'load' }); await p.waitForTimeout(2600);
  const m = await p.evaluate(() => {
    const e = document.documentElement, c = x => getComputedStyle(x), t = [...document.querySelectorAll('body *')].filter(x => [...x.childNodes].some(y => y.nodeType === 3 && y.data.trim()) && !x.matches('script, style') && x.checkVisibility());
    return { ueber: e.scrollWidth - e.clientWidth, klein: t.filter(x => parseFloat(c(x).fontSize) < 15 || !c(x).fontFamily.startsWith('Lato')).map(x => x.className + x.tagName + c(x).fontSize),
      knopf: [...new Set([...document.querySelectorAll('.knopf')].map(x => c(x).font.split(' ').slice(0, 2).join(' ')))].join(), h1: document.querySelectorAll('h1').length, gross: c(document.querySelector('h1 strong')).fontSize, h2: c(document.querySelector('h2')).fontSize,
      knopfUnten: Math.round(document.querySelector('.auftakt .knopf').getBoundingClientRect().bottom), raus: t.filter(x => { const r = x.getBoundingClientRect(); return !x.closest('.strecke, .weg, .sprung') && !x.matches('.sprung') && r.width && (r.right > innerWidth + 1 || r.left < -1); }).map(x => x.tagName + ' ' + x.textContent.trim().slice(0, 30)),
      eng: innerWidth < 800 ? [...document.querySelectorAll('main a, main button, main label, main summary')].filter(x => x.checkVisibility() && !x.closest('.gebiet, small, form, .kontakt')).filter(x => x.getBoundingClientRect().height < 40).map(x => x.textContent.trim().slice(0, 30) + ' ' + Math.round(x.getBoundingClientRect().height)) : [],
      noindex: document.querySelector('[name=robots]')?.content, titel: document.title.length, text: document.querySelector('[name=description]').content.length, leistung: [...document.querySelectorAll('[name=leistung]:checked')].map(x => x.value).join(), nachricht: document.querySelector('textarea').value };
  });
  await p.evaluate(async () => { document.documentElement.style.scrollBehavior = 'auto'; for (let y = 0; y < document.body.scrollHeight; y += 500) { scrollTo(0, y); await new Promise(r => setTimeout(r, 90)); } document.querySelector('.strecke')?.scrollTo(9999, 0); }); await p.waitForTimeout(1500);
  const leer = await p.evaluate(() => [...document.images].filter(i => i.complete && !i.naturalWidth || !i.complete && !i.closest('.strecke')).map(i => i.src)); if (leer.length) f.push('Bild fehlt: ' + leer);
  await p.evaluate(() => scrollTo(0, 0)); await p.addScriptTag({ content: axe });
  const v = await p.evaluate(async () => (await axe.run(document, { runOnly: ['wcag2a', 'wcag2aa', 'wcag21aa', 'best-practice'] })).violations.map(v => `${v.id} x${v.nodes.length}: ${v.nodes.slice(0, 2).map(n => n.target + ' ' + (n.any[0]?.message || '').slice(0, 130)).join(' | ')}`));
  const maengel = [...f, ...v, ...m.klein.slice(0, 4), ...m.raus.slice(0, 4), ...m.eng.slice(0, 6)];
  if (m.ueber > 0) maengel.push('Überlauf ' + m.ueber); if (m.knopf !== (w > 2000 ? '700 17px' : '700 15px') || m.h1 !== 1 || !/noindex/.test(m.noindex) || m.titel > 60 || m.text > 160) maengel.push(JSON.stringify(m));
  if (m.leistung !== 'Felgen' || m.nachricht !== 'Anfrage zu: ' + SEITEN[s]) maengel.push('Formular: ' + m.leistung + ' / ' + m.nachricht);
  if (m.knopfUnten > h) maengel.push('Hauptknopf unter dem Rand: ' + m.knopfUnten);
  await p.screenshot({ path: `${ziel}/${n}.png` }); if (maengel.length) schlecht++;
  console.log(n, m.gross, m.h2, maengel.length ? '\n  ' + maengel.join('\n  ') : 'ok'); await p.close();
};
const breiten = [[360, 640], [390, 724], [844, 390], [768, 1024], [1024, 768], [1240, 800], [1440, 900], [2560, 1440]];
const offen = Object.keys(SEITEN).flatMap(s => breiten.map(([w, h]) => [s, w, h]));
const bedienung = async () => {
  // Alle Links: echte Ziele antworten mit 200, Anker gibt es, der Rest ist als „folgt“ markiert
  const p = await b.newPage({ viewport: { width: 1440, height: 900 } }), gesehen = new Map();
  for (const s of ['', ...Object.keys(SEITEN)]) {
    await p.goto(basis + s); const links = await p.$$eval('a[href]', l => l.map(a => [a.getAttribute('href'), a.href, a.hasAttribute('data-folgt'), a.textContent.trim()]));
    for (const [roh, voll, folgt, text] of links) {
      if (roh === '#') { assert(folgt, `${s}: toter Link ${text}`); continue; } if (!voll.startsWith(basis)) continue;
      const [u, anker] = voll.split('#'); if (!gesehen.has(u)) { const r = await fetch(u); assert.equal(r.status, 200, `${s}: ${text} -> ${u}`); gesehen.set(u, await r.text()); }
      if (anker) assert(gesehen.get(u).includes(`id="${anker}"`), `${s}: Anker #${anker} fehlt`);
    }
    if (s) assert.equal(await p.locator('.krumen li').count(), s.split('/').length, 'Brotkrumen ' + s);
    assert.equal(await p.locator('.orte li').count(), 11); assert.equal(await p.locator('.orte li a').count(), 22);
  }
  for (const s of Object.keys(SEITEN)) assert([...gesehen.keys()].some(u => u === basis + s), 'nicht verlinkt: ' + s);
  // Startseite: Kachel und Menü führen zur Übersicht, von dort zu CNC und Mannheim, das Logo zurück
  await p.goto(basis); await p.locator('.lader').waitFor({ state: 'hidden' }); await p.click('.bereiche .b'); await p.waitForURL(basis + 'felgenaufbereitung/');
  for (const [i, w] of [[2, 'Felgenkratzer'], [3, 'entlacken'], [4, 'CNC'], [1, 'Bordstein']]) { await p.click(`.patient [for=s${i}]`); await p.waitForTimeout(300); assert.equal(await p.locator('.rat > div:visible').count(), 1); assert((await p.locator('.rat > div:visible').innerText()).includes(w), w); await p.waitForTimeout(700); await p.locator('.auftakt').screenshot({ path: `${ziel}/schaden-${i}.png` }); }
  await p.focus('#s1'); await p.keyboard.press('ArrowRight'); assert(await p.isChecked('#s2'), 'Pfeiltaste'); await p.click('.patient [for=s4]'); await p.click('.rat > div:visible a'); await p.waitForURL('**/cnc-glanzdrehen/');
  await p.click('.krumen li:nth-child(2) a'); await p.waitForURL(basis + 'felgenaufbereitung/'); await p.click('.staedte a:has-text("Mannheim")'); await p.waitForURL('**/mannheim/'); await p.click('.kopf a:has(img), .kopf .marke'); await p.waitForURL(basis);
  const h = await b.newPage({ viewport: { width: 390, height: 724 }, isMobile: true, hasTouch: true }); await h.goto(basis + 'felgenaufbereitung/mannheim/'); await h.click('.burger'); await h.click('.mobil details:first-of-type summary'); await h.waitForTimeout(500); await h.screenshot({ path: ziel + '/menue-handy.png' });
  await h.click('.mobil a:has-text("Alle Leistungen im Überblick")'); await h.waitForURL(basis + 'felgenaufbereitung/');
  await h.goto(basis + 'felgenaufbereitung/cnc-glanzdrehen/'); await h.click('.auftakt .knopf'); await h.waitForTimeout(1200); assert(await h.locator('form').evaluate(e => e.getBoundingClientRect().top < innerHeight * 1.6), 'Termin anfragen führt nicht zum Formular');
  await h.click('footer [data-folgt]'); await h.waitForTimeout(400); await h.screenshot({ path: ziel + '/folgt.png' });
  const r = await b.newPage({ reducedMotion: 'reduce' }); await r.goto(basis + 'felgenaufbereitung/cnc-glanzdrehen/'); assert.deepEqual(await r.evaluate(() => document.getAnimations().map(a => a.animationName).filter(Boolean)), [], 'Bewegung trotz Einstellung');
  const o = await (await b.newContext({ javaScriptEnabled: false })).newPage(); await o.goto(basis + 'felgenaufbereitung/'); await o.click('.patient [for=s2]'); assert((await o.locator('.rat > div:visible').innerText()).includes('Felgenkratzer'), 'ohne Skript');
  console.log('Links, Menü und Bedienung ok');
};
await Promise.all([bedienung(), ...[0, 1, 2].map(async () => { while (offen.length) await pruefe(offen.shift()); })]);
await b.close(); server.close(); process.exit(schlecht ? 1 : 0);
