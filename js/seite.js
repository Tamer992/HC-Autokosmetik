const $ = (s, w = document) => w.querySelector(s), $$ = (s, w = document) => [...w.querySelectorAll(s)];
const ruhig = matchMedia('(prefers-reduced-motion: reduce)').matches;
document.documentElement.classList.add('js');

// Film: zwei Ebenen blenden ineinander über, so entsteht eine Schleife ohne Sprung
const FILM = 'https://videos.pexels.com/video-files/13643108/13643108-hd_';
const ANFANG = 1.6, ENDE = 4.6, BLENDE = 0.55, filme = $$('.film video'), pause = $('.pause');
let vorn = 0, steht = ruhig;
const [erster, zweiter] = filme;
filme.forEach(v => { v.src = FILM + (innerWidth > 860 ? '1920_1080' : '1280_720') + '_24fps.mp4'; v.playbackRate = v.defaultPlaybackRate = 0.5; v.addEventListener('loadedmetadata', () => { v.currentTime = ANFANG; }, { once: true }); });
filme.forEach((v, i) => v.addEventListener('timeupdate', () => {
  if (i !== vorn || steht || v.currentTime < ENDE - BLENDE) return;
  const neu = filme[1 - i];
  vorn = 1 - i;
  neu.currentTime = ANFANG;
  neu.play().catch(() => {});
  zweiter.classList.toggle('an', neu === zweiter);
  setTimeout(() => { if (filme[vorn] !== v) v.pause(); }, 1100);
}));
const filmZustand = () => {
  pause.textContent = steht ? 'Film abspielen' : 'Film anhalten';
  steht ? filme.forEach(v => v.pause()) : filme[vorn].play().catch(() => {});
};
pause.addEventListener('click', () => { steht = !steht; filmZustand(); });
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
anfrage.addEventListener('click', () => {
  $('[value=Veredelung]').checked = true;
  if (nachricht.value && nachricht.value !== vorschlag) return; // eigenen Text nie überschreiben
  nachricht.value = vorschlag = `Gewünschte Oberfläche: ${name($('.wahl :checked'))}`;
});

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
const zeigen = $$('.kopfzeile, .flaeche, .rad, .wahl, .ablauf h2, .ablauf li, .index h2, .fragen h2, .fragen details, .fahrzeug-text, .betrieb .rand > *, .spalten, .wege, form');
const io = new IntersectionObserver(l => l.forEach(e => { if (e.isIntersecting) { e.target.classList.add('da'); io.unobserve(e.target); } }), { rootMargin: '0px 0px -8% 0px', threshold: .05 });
zeigen.forEach(z => { z.classList.add('zeig'); io.observe(z); });

// Effekte mit der Maus: Zeiger, Licht, Neigung, magnetische Knöpfe, sanftes Scrollen
if (!ruhig && matchMedia('(hover: hover) and (pointer: fine)').matches) {
  const wurzel = document.documentElement, zeiger = document.createElement('div'), punkt = document.createElement('div');
  zeiger.className = 'zeiger'; punkt.className = 'punkt'; document.body.append(zeiger, punkt);
  const kanten = $$('.flaeche, .spalten details, .datei'), strahlen = $$('.waehler, .index, .kontakt'), karten = $$('.flaeche');
  kanten.forEach(k => k.classList.add('licht')); strahlen.forEach(s => s.classList.add('strahl'));
  const lichter = [...kanten, ...strahlen, $('.rillen')];
  const magnete = $$('.knopf:not(.linie)').map(el => ({ el, x: 0, y: 0 }));
  const grenze = (w, max) => Math.max(-max, Math.min(max, w));
  let maus = null, geplant = false;

  const zeichnen = () => {
    geplant = false;
    const { x, y } = maus;
    lichter.map(el => [el, el.getBoundingClientRect()]).forEach(([el, r]) => {
      if (r.bottom < -300 || r.top > innerHeight + 300) return;
      el.style.setProperty('--lx', x - r.left + 'px'); el.style.setProperty('--ly', y - r.top + 'px');
    });
    magnete.forEach(m => {
      const r = m.el.getBoundingClientRect(), dx = x - (r.left + r.width / 2 - m.x), dy = y - (r.top + r.height / 2 - m.y);
      const nah = Math.abs(dx) < r.width / 2 + 60 && Math.abs(dy) < r.height / 2 + 60;
      m.x = nah ? grenze(dx * .16, 12) : 0; m.y = nah ? grenze(dy * .22, 9) : 0;
      m.el.style.translate = `${m.x}px ${m.y}px`;
    });
  };
  addEventListener('pointermove', e => {
    if (e.pointerType === 'touch') return;
    maus = { x: e.clientX, y: e.clientY };
    zeiger.style.translate = punkt.style.translate = `${maus.x}px ${maus.y}px`;
    wurzel.classList.add('maus');
    wurzel.classList.toggle('schreibt', !!e.target.closest('textarea, .zwei input'));
    zeiger.classList.toggle('gross', !!e.target.closest('a, button, label, summary'));
    if (!geplant) { geplant = true; requestAnimationFrame(zeichnen); }
  }, { passive: true });
  wurzel.addEventListener('pointerleave', () => wurzel.classList.remove('maus'));

  karten.forEach(k => {
    k.addEventListener('pointermove', e => {
      const r = k.getBoundingClientRect(), qx = (e.clientX - r.left) / r.width - .5, qy = (e.clientY - r.top) / r.height - .5;
      k.style.rotate = `${-qy} ${qx} 0 ${Math.hypot(qx, qy) * 9}deg`; // höchstens 6,4 Grad in der Ecke
    });
    k.addEventListener('pointerleave', () => { k.style.rotate = ''; });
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
