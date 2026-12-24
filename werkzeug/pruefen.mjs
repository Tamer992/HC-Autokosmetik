// Aufruf: node werkzeug/pruefen.mjs <Zielordner> [breiten|bedienung], ohne Angabe beides. Vorschau muss auf Port 8880 laufen
import { createRequire } from 'node:module';
import fs from 'node:fs';
// shortcut: nutzt die Werkzeuge aus dem Ordner MM-Cleaner, eigenes package.json erst beim Ausbau der Unterseiten
const nm = 'C:/Users/TK/Desktop/Kunden/MM-Cleaner/node_modules/';
const { chromium } = createRequire(nm)('playwright-core');
const axe = fs.readFileSync(nm + 'axe-core/axe.min.js', 'utf8');
const ziel = process.argv[2]; fs.mkdirSync(ziel, { recursive: true });
const b = await chromium.launch({ executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe' });
const breite = async ([w, h]) => {
  const p = await b.newPage({ viewport: { width: w, height: h }, isMobile: w < 800, hasTouch: w < 800 });
  const fehler = [];
  p.on('console', m => m.type() === 'error' && fehler.push(m.text())); p.on('pageerror', e => fehler.push(e.message));
  p.on('response', r => r.status() >= 400 && fehler.push(r.status() + ' ' + r.url()));
  await p.goto('http://127.0.0.1:8880/', { waitUntil: 'load' }); await p.locator('.lader').waitFor({ state: 'hidden' });
  await p.waitForTimeout(3500);
  await p.screenshot({ path: `${ziel}/${w}-start.png` });
  const m = await p.evaluate(() => {
    const e = document.documentElement;
    return { ueber: e.scrollWidth - e.clientWidth, knopfSichtbar: document.querySelector('.start .knopf').getBoundingClientRect().bottom <= innerHeight, startHoehe: Math.round(document.querySelector('.start').getBoundingClientRect().bottom) };
  });
  await p.evaluate(async () => { document.documentElement.style.scrollBehavior = 'auto'; for (let y = 0; y < document.body.scrollHeight; y += 500) { scrollTo(0, y); await new Promise(r => setTimeout(r, 120)); } await Promise.all([...document.images].filter(i => !i.closest('.vorrat')).map(i => i.decode().catch(() => {}))); });
  await p.waitForTimeout(1000);
  await p.evaluate(() => scrollTo(0, 0));
  await p.addScriptTag({ content: axe });
  const v = await p.evaluate(async () => (await axe.run(document, { runOnly: ['wcag2a', 'wcag2aa', 'wcag21aa', 'best-practice'] })).violations.map(v => `${v.id} x${v.nodes.length}: ${v.nodes.slice(0, 2).map(n => n.target + ' ' + (n.any[0]?.message || '').slice(0, 110)).join(' | ')}`));
  await p.addStyleTag({ content: '.kopf{position:relative!important}.start{min-height:' + (m.startHoehe - 100) + 'px!important}.fahrt{height:100svh!important}' });
  await p.screenshot({ path: `${ziel}/${w}-ganz.png`, fullPage: true });
  console.log(w, JSON.stringify(m), fehler.length ? fehler : 'keine Fehler', v.length ? '\n  ' + v.join('\n  ') : 'axe ok');
  await p.close();
};
const offen = [[360, 640], [375, 667], [390, 724], [430, 800], [844, 390], [768, 1024], [1024, 768], [980, 1900], [1280, 720], [1440, 900], [1920, 1080], [2560, 1440]];
if (process.argv[3] === 'bedienung') offen.length = 0;
await Promise.all([0, 1, 2].map(async i => { await new Promise(r => setTimeout(r, i * 1200)); while (offen.length) await breite(offen.shift()); }));
if (process.argv[3] === 'breiten') { await b.close(); process.exit(); }
// Bedienung: Menü per Tastatur, Wähler, Formular
const p = await b.newPage({ viewport: { width: 1440, height: 900 } });
await p.goto('http://127.0.0.1:8880/'); await p.locator('.lader').waitFor({ state: 'hidden' }); await p.waitForTimeout(1500);
await p.hover('.menue .hat:nth-child(3)'); await p.waitForTimeout(400); await p.screenshot({ path: `${ziel}/menue.png` });
await p.mouse.move(5, 600);
await p.click('.wahl label:has([value=bronze])'); await p.waitForTimeout(1100);
await p.locator('.waehler').scrollIntoViewIfNeeded(); await p.screenshot({ path: `${ziel}/waehler.png` });
await p.click('[data-anfrage]'); await p.waitForTimeout(1200);
const text = await p.inputValue('textarea'); if (text !== 'Gewünschte Oberfläche: Pulver Bronze') throw Error('Übernahme ins Formular: ' + text);
await p.fill('textarea', 'Eigener Text'); await p.click('[data-anfrage]');
if (await p.inputValue('textarea') !== 'Eigener Text') throw Error('Eigener Text überschrieben');
// Vorgaben CAN MEDIA: Lato, kein Text unter 15 px, Knöpfe 15 px fett, elf Orte je Handwerk im Fuß, Bilderfilter
for (const w of [1440, 390]) {
  await p.setViewportSize({ width: w, height: 844 }); await p.waitForTimeout(300);
  const v = await p.evaluate(() => {
    const c = e => getComputedStyle(e), t = [...document.querySelectorAll('body *')].filter(e => [...e.childNodes].some(n => n.nodeType === 3 && n.data.trim()) && !e.matches('script, style') && e.checkVisibility());
    return { klein: t.filter(e => parseFloat(c(e).fontSize) < 15 || !c(e).fontFamily.startsWith('Lato')).map(e => e.className + e.tagName + c(e).fontSize), knopf: [...new Set([...document.querySelectorAll('.knopf')].map(e => c(e).font.split(' ').slice(0, 2).join(' ')))], h1: c(document.querySelector('h1 strong')).fontSize, orte: document.querySelectorAll('.orte li a').length };
  });
  if (v.klein.length || v.knopf.join() !== '700 15px' || v.orte !== 22) throw Error('Vorgaben: ' + JSON.stringify(v)); console.log(w, 'Vorgaben ok, h1', v.h1);
}
for (const [f, soll] of [['fahrzeug', 4], ['felge', 2], ['veredelung', 2], ['alle', 8]]) { await p.click(`.werkstatt label:has([value=${f}])`); const n = await p.locator('.wand li:visible').count(); if (n !== soll) throw Error(`Bilderfilter ${f}: ${n}`); }
const r = await b.newPage({ viewport: { width: 1440, height: 900 }, reducedMotion: 'reduce' });
await r.goto('http://127.0.0.1:8880/'); await r.locator('.lader').waitFor({ state: 'hidden' }); await r.waitForTimeout(1500);
if (!await r.evaluate(() => [...document.querySelectorAll('video')].every(v => v.paused))) throw Error('Film läuft trotz reduzierter Bewegung');
console.log('Bedienung ok'); await b.close();
