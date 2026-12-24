const $ = (s, w = document) => w.querySelector(s), $$ = (s, w = document) => [...w.querySelectorAll(s)];
const ruhig = matchMedia('(prefers-reduced-motion: reduce)').matches;
document.documentElement.classList.add('js');

// Film: Auto, Innenraum, Felge. Zwei Ebenen blenden ineinander über, die hintere lädt schon die nächste Szene
const SZENEN = [['6872081', 25, .6, 5.6, .7, '50% 60%'], ['6157907', 30, .3, 4.3, .7, '50% 50%'], ['13643108', 24, 1.6, 4.6, .5, '50% 45%']];
const BLENDE = 0.55, filme = $$('.film video'), pause = $('.pause');
let vorn = 0, szene = 0, steht = ruhig;
const [erster, zweiter] = filme;
const laden = (v, n) => {
  const [id, bilder, anfang, , tempo, mitte] = SZENEN[n];
  v.src = `https://videos.pexels.com/video-files/${id}/${id}-hd_${innerWidth > 860 ? '1920_1080' : '1280_720'}_${bilder}fps.mp4`;
  v.preload = 'auto'; v.playbackRate = v.defaultPlaybackRate = tempo; v.style.objectPosition = innerWidth > 860 ? mitte : '';
  v.addEventListener('loadedmetadata', () => { v.currentTime = anfang; }, { once: true });
};
laden(erster, 0);
if (!steht) laden(zweiter, 1);
let wechselt = false;
filme.forEach((v, i) => v.addEventListener('timeupdate', () => {
  if (i !== vorn || steht || wechselt || v.currentTime < SZENEN[szene][3] - BLENDE) return;
  const neu = filme[1 - i];
  wechselt = true;
  // play() lädt auch dort, wo das Vorladen gesperrt ist. Bis die nächste Szene läuft, bleibt diese stehen
  neu.play().then(() => {
    if (steht) { neu.pause(); wechselt = false; return; }
    vorn = 1 - i; szene = (szene + 1) % SZENEN.length;
    zweiter.classList.toggle('an', neu === zweiter);
    setTimeout(() => { laden(v, (szene + 1) % SZENEN.length); wechselt = false; }, 1100);
  }, () => { wechselt = false; });
}));
const filmZustand = () => {
  pause.textContent = steht ? 'Film abspielen' : 'Film anhalten';
  steht ? filme.forEach(v => v.pause()) : filme[vorn].play().catch(() => {});
};
pause.addEventListener('click', () => { steht = !steht; if (!steht && !zweiter.src) laden(zweiter, 1); filmZustand(); });
filmZustand();
new IntersectionObserver(([e]) => { if (!steht) e.isIntersecting ? filme[vorn].play().catch(() => {}) : filme.forEach(v => v.pause()); }).observe($('.start'));

// Kopf und Handymenü
const kopf = $('.kopf'), burger = $('.burger'), mobil = $('.mobil');
const hoch = $('.hoch');
const gescrollt = () => {
  kopf.classList.toggle('fest', scrollY > 42);
  hoch.classList.toggle('an', scrollY > innerHeight);
  hoch.style.setProperty('--weit', scrollY / (document.documentElement.scrollHeight - innerHeight));
};
addEventListener('scroll', gescrollt, { passive: true }); gescrollt();
hoch.addEventListener('click', () => scrollTo({ top: 0 }));
const menue = auf => {
  burger.setAttribute('aria-expanded', auf); burger.setAttribute('aria-label', auf ? 'Menü schließen' : 'Menü');
  mobil.classList.toggle('offen', auf); mobil.inert = !auf; document.body.style.overflow = auf ? 'hidden' : '';
};
burger.addEventListener('click', () => menue(burger.getAttribute('aria-expanded') !== 'true'));
addEventListener('keydown', e => { if (e.key === 'Escape' && mobil.classList.contains('offen')) { menue(false); burger.focus(); } });
mobil.addEventListener('click', e => { if (e.target.closest('a')) menue(false); });
matchMedia('(min-width: 1241px)').addEventListener('change', e => e.matches && menue(false));

// Unterseiten gibt es in der Demo noch nicht
const hinweis = $('.hinweis'); let uhr;
const sag = t => { hinweis.textContent = t; hinweis.classList.add('an'); clearTimeout(uhr); uhr = setTimeout(() => hinweis.classList.remove('an'), 2600); };
document.addEventListener('click', e => { if (e.target.closest('[data-folgt]')) { e.preventDefault(); sag('Diese Unterseite folgt nach der Freigabe der Startseite.'); } });

// Veredelungs-Wähler
const oben = $('.rad .oben'), unten = $('.rad .unten'), beschreibung = $('.wahl .text'), anfrage = $('[data-anfrage]');
const name = r => r.parentElement.textContent.trim();
const nachricht = $('textarea'); let vorschlag = '';
$$('.wahl input').forEach(r => {
  new Image().src = `bilder/felge-${r.value}.webp`;
  r.addEventListener('change', () => {
    unten.src = oben.src;
    oben.src = `bilder/felge-${r.value}.webp`; oben.alt = `Felge in der Oberfläche ${name(r)}`;
    oben.classList.remove('dreht'); void oben.offsetWidth; oben.classList.add('dreht');
    beschreibung.textContent = r.dataset.text; anfrage.textContent = `${name(r)} anfragen`;
  });
});
beschreibung.textContent = $('.wahl :checked').dataset.text;
const uebernehmen = (bereich, text) => {
  $(`form [value=${bereich}]`).checked = true;
  if (nachricht.value && nachricht.value !== vorschlag) return; // eigenen Text nie überschreiben
  nachricht.value = vorschlag = text;
};
anfrage.addEventListener('click', () => uebernehmen('Veredelung', `Gewünschte Oberfläche: ${name($('.wahl :checked'))}`));

// Rundgang ums Auto
const buehne = $('.buehne'), wechsel = $('.wechsel'), rundKnopf = $('.buehne .knopf');
const IM_FORMULAR = { Lack: 'Lack', Versiegelung: 'Lack', 'Dellen und Kratzer': 'Lack', Innenraum: 'Innenraum', Leder: 'Innenraum' };
const zeigeBereich = b => {
  const liste = b.dataset.leistungen.split('|'), ganz = b.id === 'b0';
  buehne.classList.toggle('nah', !ganz);
  if (!ganz) $('.rahmen').style.setProperty('--ziel', b.dataset.ziel);
  $$('.szene').forEach(s => s.classList.toggle('an', s.dataset.b === b.value));
  $('.rund-satz').textContent = b.dataset.text;
  $('.rund-liste').classList.toggle('lang', liste.length > 3);
  $('.rund-liste').replaceChildren(...liste.map(l => Object.assign(document.createElement('li'), { textContent: l })));
  rundKnopf.textContent = ganz ? 'Termin anfragen' : `${b.value} anfragen`;
  wechsel.classList.remove('neu'); void wechsel.offsetWidth; wechsel.classList.add('neu');
};
$$('.reiter input').forEach(b => b.addEventListener('change', () => zeigeBereich(b)));
zeigeBereich($('.reiter :checked'));
rundKnopf.addEventListener('click', () => { const b = $('.reiter :checked'); uebernehmen(IM_FORMULAR[b.value] || 'Fahrzeug', b.id === 'b0' ? '' : `Es geht um: ${b.value}`); });

// Formular: prüft Pflichtfelder, versendet in der Demo nichts
const form = $('form');
$('.datei input').addEventListener('change', e => { const n = e.target.files.length; $('.datei span').textContent = n ? (n === 1 ? e.target.files[0].name : `${n} Fotos gewählt`) : 'Keine Datei gewählt'; });
form.addEventListener('submit', e => {
  e.preventDefault();
  const leer = $$('[required]', form).filter(f => { const l = !f.value.trim(); f.setAttribute('aria-invalid', l); return l; });
  if (leer.length) { leer[0].focus(); $('.meldung').textContent = 'Bitte Name und Telefonnummer eintragen.'; return; }
  $('.meldung').textContent = 'Demo: Das Formular funktioniert, versendet aber noch nichts.';
});

// Leistungsliste: am Computer immer offen, am Handy zugeklappt
const schmal = matchMedia('(max-width: 860px)'), listen = $$('.spalten details');
const klappen = () => listen.forEach(d => { d.open = !schmal.matches; $('summary', d).tabIndex = schmal.matches ? 0 : -1; });
klappen(); schmal.addEventListener('change', klappen);
listen.forEach(d => $('summary', d).addEventListener('click', e => { if (!schmal.matches) e.preventDefault(); }));

// Einblenden beim Scrollen
const zeigen = $$('.kopfzeile, .flaeche, .rad, .wahl, .index h2, .fragen h2, .fragen details, .betrieb .rand > *, .spalten, .wege, form');
const io = new IntersectionObserver(l => l.forEach(e => { if (e.isIntersecting) { e.target.classList.add('da'); io.unobserve(e.target); } }), { rootMargin: '0px 0px -8% 0px', threshold: .05 });
zeigen.forEach(z => { z.classList.add('zeig'); io.observe(z); });

// Effekte mit der Maus: Licht, Neigung, sanftes Scrollen
if (!ruhig && matchMedia('(hover: hover) and (pointer: fine)').matches) {
  const wurzel = document.documentElement;
  const kanten = $$('.flaeche, .spalten details, .datei'), strahlen = $$('.index, .kontakt'), karten = $$('.flaeche');
  kanten.forEach(k => k.classList.add('licht')); strahlen.forEach(s => s.classList.add('strahl'));
  const lichter = [...kanten, ...strahlen];
  let maus = null, geplant = false;

  const zeichnen = () => {
    geplant = false;
    const { x, y } = maus;
    lichter.map(el => [el, el.getBoundingClientRect()]).forEach(([el, r]) => {
      if (r.bottom < -300 || r.top > innerHeight + 300) return;
      el.style.setProperty('--lx', x - r.left + 'px'); el.style.setProperty('--ly', y - r.top + 'px');
    });
  };
  addEventListener('pointermove', e => {
    if (e.pointerType === 'touch') return;
    maus = { x: e.clientX, y: e.clientY };
    if (!geplant) { geplant = true; requestAnimationFrame(zeichnen); }
  }, { passive: true });

  karten.forEach(k => {
    k.addEventListener('pointermove', e => {
      const r = k.getBoundingClientRect(), qx = (e.clientX - r.left) / r.width - .5, qy = (e.clientY - r.top) / r.height - .5;
      // die Ecke unter der Maus kommt nach vorn, sonst kippt sie am Rand unter der Maus weg und die Kachel zittert. Höchstens 6,4 Grad
      k.style.transform = `perspective(1400px) rotate3d(${qy}, ${-qx}, 0, ${Math.hypot(qx, qy) * 9}deg)`; k.classList.add('kippt');
    });
    k.addEventListener('pointerleave', () => { k.style.transform = ''; k.classList.remove('kippt'); });
  });

  let ziel = null, ort = 0, zeit = 0;
  const rollen = jetzt => {
    // bricht ab, sobald Tastatur, Scrollbalken oder ein Sprungziel die Seite bewegt
    if (ziel === null || Math.abs(scrollY - ort) > 3) { ziel = null; return; }
    const rest = ziel - ort;
    ort = Math.abs(rest) < 1 ? ziel : ort + rest * (1 - Math.exp(-Math.max(0, Math.min(jetzt - zeit, 50)) / 95));
    zeit = jetzt; // der erste Bildtakt kann vor dem Mausrad liegen, daher oben mindestens 0
    scrollTo({ top: ort, behavior: 'instant' });
    ort === ziel ? ziel = null : requestAnimationFrame(rollen);
  };
  addEventListener('wheel', e => {
    if (e.ctrlKey || e.shiftKey || Math.abs(e.deltaX) > Math.abs(e.deltaY) || mobil.classList.contains('offen') || e.target.closest('textarea')) return;
    e.preventDefault();
    const neu = ziel === null;
    if (neu) { ort = scrollY; zeit = performance.now(); }
    ziel = Math.max(0, Math.min(wurzel.scrollHeight - innerHeight, (neu ? ort : ziel) + e.deltaY * [1, 32, innerHeight][e.deltaMode]));
    if (neu) requestAnimationFrame(rollen);
  }, { passive: false });
  ['pointerdown', 'keydown'].forEach(t => addEventListener(t, () => { ziel = null; }));
}
