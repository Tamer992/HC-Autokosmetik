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
new IntersectionObserver(([e]) => kopf.classList.toggle('fest', !e.isIntersecting)).observe($('.leiste'));
addEventListener('scroll', () => kopf.classList.toggle('fest', scrollY > 42), { passive: true });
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
const zeigen = $$('.kopfzeile, .flaeche, .wahl, .ablauf li, .fahrzeug-text, .betrieb .rand > *, .spalten, .wege, form');
const io = new IntersectionObserver(l => l.forEach(e => { if (e.isIntersecting) { e.target.classList.add('da'); io.unobserve(e.target); } }), { rootMargin: '0px 0px -8% 0px', threshold: .05 });
zeigen.forEach(z => { z.classList.add('zeig'); io.observe(z); });
