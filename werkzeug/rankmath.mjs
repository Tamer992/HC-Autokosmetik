// Bewertet alle Seiten mit dem Original-Prüfmodul von Rank Math (Einstellung Deutsch). Aufruf: node werkzeug/rankmath.mjs <Ordner> [Domain]
// Der Ordner enthält das entpackte Plugin (seo-by-rank-math/) und wp-includes/js/dist als wpdist/. Gezählt wird der Inhalt von <main> ohne Formular.
import { createRequire } from 'node:module';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
const { chromium } = createRequire('C:/Users/TK/Desktop/Kunden/MM-Cleaner/node_modules/')('playwright-core');
const [, , R, DOMAIN = 'https://www.hc-autokosmetik.de/'] = process.argv, W = path.dirname(fileURLToPath(import.meta.url)), S = JSON.parse(fs.readFileSync(W + '/seiten.json', 'utf8'));
const php = f => [...fs.readFileSync(`${R}/seo-by-rank-math/assets/vendor/${f}/de.php`, 'utf8').matchAll(/'((?:[^'\\]|\\.)*)'/g)].map(m => m[1]);
const zeichen = Object.fromEntries([...fs.readFileSync(`${R}/seo-by-rank-math/assets/vendor/diacritics/de.php`, 'utf8').matchAll(/'([^']+)'\s*=>\s*'([^']*)'/g)].map(m => [m[1], m[2]]));
const b = await chromium.launch({ executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe' }), p = await b.newPage(); p.on('pageerror', e => console.log('Fehler', e.message));
await p.evaluate(([powerWords, diacritics, homeUrl]) => {
  window.rankMath = { localeFull: 'de_DE', locale: 'de', homeUrl, parentDomain: new URL(homeUrl).host.replace('www.', ''), postType: 'page', links: {}, noFollowExternalLinks: false, noFollowDomains: [], noFollowExcludeDomains: [], ajaxurl: '', assessor: { powerWords, diacritics, hasTOCPlugin: false, focusKeywordLink: '' } };
  const nichts = { done: () => nichts, fail: () => nichts }; window.jQuery = window.$ = { ajax: () => nichts };
}, [php('powerwords').map(x => x.toLowerCase()), zeichen, DOMAIN]);
for (const f of ['vendor/lodash.min.js', 'hooks.min.js', 'i18n.min.js', 'autop.min.js', 'wordcount.min.js', 'url.min.js']) await p.addScriptTag({ path: `${R}/wpdist/${f}` });
await p.evaluate(() => { window.lodash = window._; });
await p.addScriptTag({ path: `${R}/seo-by-rank-math/assets/admin/js/analyzer.js` });
const start = Date.now(), aus = [];
for (const [pfad, s] of Object.entries(S)) {
  if (!s.worte?.length) continue;
  const html = fs.readFileSync(`${W}/../${pfad}index.html`, 'utf8'), r = await p.evaluate(async ([html, s, url, home]) => {
    const d = new DOMParser().parseFromString(html, 'text/html'), m = d.querySelector('main'); m.querySelectorAll('form, script, svg, .krumen').forEach(x => x.remove());
    m.querySelectorAll('a[href]').forEach(a => a.setAttribute('href', new URL(a.getAttribute('href'), url).href)); // wie in WordPress volle Adressen
    const A = window.rankMathAnalyzer, papier = new A.Paper(m.innerHTML, { locale: 'de_DE' });
    papier.setTitle(d.title); papier.setDescription(d.querySelector('meta[name=description]').content); papier.setPermalink(url); papier.setUrl(url); papier.setKeyword(s.worte[0]); papier.setKeywords(s.worte);
    const tests = ['contentHasTOC', 'contentHasShortParagraphs', 'contentHasAssets', 'keywordInTitle', 'keywordInMetaDescription', 'keywordInPermalink', 'keywordIn10Percent', 'keywordInContent', 'keywordInSubheadings', 'keywordInImageAlt', 'keywordDensity', 'lengthContent', 'lengthPermalink', 'linksHasInternal', 'linksHasExternals', 'linksNotAllExternals', 'titleStartWithKeyword', 'titleSentiment', 'titleHasPowerWords', 'titleHasNumber', 'hasContentAI'];
    // Startseite: diese Tests lässt Rank Math dort selbst weg (class-post-screen.php, exclude_tests)
    const weg = url === home ? ['contentHasTOC', 'keywordInPermalink', 'lengthPermalink', 'linksHasExternals', 'linksNotAllExternals', 'titleSentiment', 'titleHasPowerWords', 'titleHasNumber'] : [];
    const e = await new A.Analyzer({ analyses: tests }).analyzeSome(tests.filter(t => !weg.includes(t)), papier); let ist = 0, soll = 0; const fehlt = {};
    for (const [k, v] of Object.entries(e)) { ist += v.getScore(); soll += v.getMaxScore('de'); if (v.getScore() < v.getMaxScore('de')) fehlt[k] = `${v.getScore()}/${v.getMaxScore('de')}`; }
    const zweite = {}; for (const w of s.worte.slice(1)) { papier.setKeyword(w); const x = await new A.Analyzer({}).analyzeSome(['keywordInContent', 'keywordInSubheadings'], papier); const f = Object.keys(x).filter(k => !x[k].getScore()); if (f.length) zweite[w] = f.map(k => k.slice(9)).join(); }
    return { punkte: Math.round(ist / soll * 100), ist, soll, fehlt, zweite, dichte: e.keywordDensity.getText().match(/[\d.]+/)?.[0], worte: +e.lengthContent.getText().match(/\d+/)?.[0] };
  }, [html, s, DOMAIN + pfad, DOMAIN]);
  aus.push([pfad, r]);
}
const z = {}; for (const [, r] of aus) for (const [k, v] of Object.entries(r.fehlt)) (z[`${k} ${v}`] ??= []).push(1);
fs.writeFileSync(`${R}/ergebnis.json`, JSON.stringify(Object.fromEntries(aus), null, 1));
for (const [pf, r] of aus) console.log(String(r.punkte).padStart(3), `${r.ist}/${r.soll}`, '/' + pf, r.worte, 'Wörter', r.dichte + '%', Object.entries(r.fehlt).map(x => x.join(' ')).join(', '), Object.keys(r.zweite).length ? '| Nebenwörter ' + JSON.stringify(r.zweite) : '');
console.log('\nFehlt auf Seiten:', Object.entries(z).map(([k, v]) => `${k}: ${v.length}`).join(' | '), `\n${aus.length} Seiten, Punkte ${Math.min(...aus.map(x => x[1].punkte))} bis ${Math.max(...aus.map(x => x[1].punkte))}, ${Date.now() - start} ms`);
await b.close();
