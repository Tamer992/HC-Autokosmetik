const $ = (s, w = document) => w.querySelector(s), $$ = (s, w = document) => [...w.querySelectorAll(s)];
const ruhig = matchMedia('(prefers-reduced-motion: reduce)').matches;
document.documentElement.classList.add('js');

// Film: Auto, Innenraum, Felge. Zwei Ebenen blenden ineinander über, die hintere lädt schon die nächste Szene
if ($('.start')) {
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

  // Ladeanimation: der Ring läuft einmal gleichmäßig herum, danach wartet sie noch auf Schrift und Startfilm, höchstens 2 s
  const lader = $('.lader'), warte = ms => new Promise(r => setTimeout(r, ms));
  if (!document.documentElement.classList.contains('laedt')) lader?.remove();
  else Promise.race([warte(2000), Promise.all([
    $('.lauf').decode().catch(() => {}),
    ...$('.bahn b').getAnimations().map(a => a.finished.catch(() => {})),
    document.fonts.ready,
    new Promise(r => ['canplay', 'error'].forEach(t => erster.addEventListener(t, r, { once: true }))),
  ])]).then(async () => {
    lader.classList.add('offen'); await warte(250);
    document.documentElement.classList.remove('laedt'); // jetzt blendet der Text ein
    await warte(550); lader.remove();
  });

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
}

// Kopf und Handymenü
const kopf = $('.kopf'), burger = $('.burger'), mobil = $('.mobil');
const hoch = $('.hoch');
const gescrollt = () => {
  kopf.classList.toggle('fest', scrollY > 42);
  // am Handy läge der Pfeil auf den Eingabefeldern und auf den Farben der Felge
  const imWeg = innerWidth <= 860 && ['form', '.waehler'].some(s => { const r = $(s)?.getBoundingClientRect(); return r && r.top < innerHeight && r.bottom > 0; });
  hoch.classList.toggle('an', scrollY > innerHeight && !imWeg);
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

// Die meisten Unterseiten gibt es in der Demo noch nicht
const hinweis = $('.hinweis'); let uhr;
const sag = t => { hinweis.textContent = t; hinweis.classList.add('an'); clearTimeout(uhr); uhr = setTimeout(() => hinweis.classList.remove('an'), 2600); };
document.addEventListener('click', e => { if (e.target.closest('[data-folgt]')) { e.preventDefault(); sag('Diese Unterseite folgt nach der Freigabe der Muster.'); } });

// Auswahl ins Anfrageformular übernehmen
const name = r => r.parentElement.textContent.trim();
const nachricht = $('textarea'); let vorschlag = '';
const uebernehmen = (leistung, text) => {
  if (!form.elements.leistung) return; // schon abgeschickt
  if (leistung) $(`form [value="${leistung}"]`).checked = true;
  zeigeArbeiten();
  if (!text || (nachricht.value && nachricht.value !== vorschlag)) return; // eigenen Text nie überschreiben
  nachricht.value = vorschlag = text;
};

// Veredelungs-Wähler
if ($('.waehler')) {
  const oben = $('.rad .oben'), unten = $('.rad .unten'), beschreibung = $('.wahl .text'), anfrage = $('[data-anfrage]');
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
  anfrage.addEventListener('click', () => uebernehmen('Veredelung', `Gewünschte Oberfläche: ${name($('.wahl :checked'))}`));
}

// Rundgang ums Auto
if ($('.buehne')) {
  const buehne = $('.buehne'), wechsel = $('.wechsel'), rundKnopf = $('.buehne .knopf');
  let bildStapel = 0, bildWeg;
  const wege = new Map($$('header a[href]').map(a => [a.textContent, a.getAttribute('href')]));
  // Das alte Nahbild bleibt liegen, bis das neue geladen ist und es ganz verdeckt, sonst blitzt dazwischen das Auto durch
  const zeigeBild = async b => {
    const alle = $$('.szene'), neu = alle.find(s => s.dataset.b === b.value);
    if (neu) { neu.loading = 'eager'; await neu.decode().catch(() => {}); }
    if (!b.checked) return;
    clearTimeout(bildWeg);
    const raeumen = () => alle.forEach(s => s !== neu && s.classList.remove('an'));
    if (!neu) return raeumen();
    neu.style.zIndex = ++bildStapel; neu.classList.add('an'); bildWeg = setTimeout(raeumen, 900);
  };
  const zeigeBereich = b => {
    const liste = b.dataset.leistungen.split('|'), ganz = b.id === 'b0';
    buehne.classList.toggle('nah', !ganz);
    if (!ganz) $('.rahmen').style.setProperty('--ziel', b.dataset.ziel);
    zeigeBild(b);
    $('.rund-satz').textContent = b.dataset.text;
    $('.rund-liste').classList.toggle('lang', liste.length > 3);
    $('.rund-liste').replaceChildren(...liste.map(l => {
      const li = document.createElement('li');
      li.append(Object.assign(document.createElement('a'), { textContent: l, href: wege.get(l) }));
      return li;
    }));
    rundKnopf.textContent = ganz ? 'Termin anfragen' : `${b.value} anfragen`;
    wechsel.classList.remove('neu'); void wechsel.offsetWidth; wechsel.classList.add('neu');
  };
  $$('.buehne .reiter input').forEach(b => b.addEventListener('change', () => zeigeBereich(b)));
  zeigeBereich($('.reiter :checked'));
  rundKnopf.addEventListener('click', () => { const b = $('.reiter :checked'); uebernehmen(b.id === 'b0' ? '' : b.value); });
}

// Anfrage auf einen Blick: Arbeiten im Klappfeld ankreuzen, das Feld nennt die Auswahl. Versendet in der Demo nichts
const form = $('form'), auswahl = $('.datei input'), feld = $('.arbeiten summary'), haken = $$('[name=leistung]');
const zeigeArbeiten = () => {
  const gewaehlt = haken.filter(k => k.checked).map(name);
  $('b', feld).textContent = gewaehlt.join(', ') || 'Bitte wählen';
  if (gewaehlt.length) $('#e-leistung').textContent = '';
};
haken.forEach(k => k.addEventListener('change', zeigeArbeiten));
zeigeArbeiten();
const zeigeZeit = () => { $('.zeit b').textContent = name($('[name=wann]:checked')); };
$$('[name=wann]').forEach(r => r.addEventListener('change', zeigeZeit));
zeigeZeit();
$$('.arbeiten').forEach(k => {
  const zu = () => { k.open = false; $('summary', k).focus({ preventScroll: true }); };
  // Beim Zeitpunkt schließt das Antippen sofort, mit den Pfeiltasten bleibt die Liste offen bis Enter
  k.addEventListener('click', e => { if (e.target.matches('button, [name=wann]:not(:focus-visible)')) zu(); });
  k.addEventListener('keydown', e => { if (k.open && (e.key === 'Escape' || (e.key === 'Enter' && e.target.name === 'wann'))) { e.preventDefault(); zu(); } });
  document.addEventListener('pointerdown', e => { if (!k.contains(e.target)) k.open = false; });
  k.addEventListener('focusout', e => { if (e.relatedTarget && !k.contains(e.relatedTarget)) k.open = false; });
});

// Unterseiten: Leistung steht schon im Formular
const seite = $('main').dataset;
if (seite.leistung) uebernehmen(seite.leistung, `Anfrage zu: ${seite.anliegen}`);

// Vorher/Nachher-Regler
$$('.schieber input').forEach(r => r.addEventListener('input', () => { r.parentNode.style.animation = 'none'; r.parentNode.style.setProperty('--teil', r.value + '%'); }));

// Fotos: sammeln, zeigen, einzeln entfernen
const FOTOS = 6, MB = 15; let fotos = [];
const nimm = neu => {
  const gut = [...neu].filter(d => (d.type.startsWith('image/') || /\.hei[cf]$/i.test(d.name)) && d.size <= MB * 1e6).slice(0, FOTOS - fotos.length);
  fotos.push(...gut);
  $('#e-fotos').textContent = gut.length < neu.length ? `Nicht alles wurde übernommen. Möglich sind ${FOTOS} Bilder mit je höchstens ${MB} MB.` : '';
  zeigeFotos();
};
const zeigeFotos = () => {
  const ablage = new DataTransfer(); fotos.forEach(f => ablage.items.add(f)); auswahl.files = ablage.files;
  $$('.fotos img').forEach(b => URL.revokeObjectURL(b.src));
  $('.fotos').replaceChildren(...fotos.map((f, i) => {
    const li = document.createElement('li'), weg = Object.assign(document.createElement('button'), { type: 'button' });
    weg.setAttribute('aria-label', `Foto ${i + 1} entfernen`);
    weg.addEventListener('click', () => { fotos.splice(i, 1); $('#e-fotos').textContent = ''; zeigeFotos(); auswahl.focus(); });
    li.append(Object.assign(new Image(), { src: URL.createObjectURL(f), alt: f.name }), weg); return li;
  }));
};
auswahl.addEventListener('change', () => nimm(auswahl.files));
['dragover', 'dragleave', 'drop'].forEach(t => $('.datei').addEventListener(t, e => {
  e.preventDefault(); $('.datei').classList.toggle('drueber', t === 'dragover');
  if (t === 'drop') nimm(e.dataTransfer.files);
}));

const PRUEFEN = {
  name: v => v.length > 1 ? '' : 'Bitte tragen Sie Ihren Namen ein.',
  kontakt: v => /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(v) || (/^[0-9 +()\/-]+$/.test(v) && v.replace(/\D/g, '').length > 5) ? '' : 'Bitte tragen Sie eine Telefonnummer oder E-Mail-Adresse ein.',
};
const felder = Object.keys(PRUEFEN).map(n => form.elements[n]);
const falsch = f => { const text = PRUEFEN[f.name](f.value.trim()); f.setAttribute('aria-invalid', !!text); $(`#e-${f.name}`).textContent = text; return !!text; };
felder.forEach(f => {
  f.addEventListener('blur', () => f.value && falsch(f));
  f.addEventListener('input', () => f.getAttribute('aria-invalid') === 'true' && falsch(f));
});
form.addEventListener('submit', e => {
  e.preventDefault();
  const fehler = felder.filter(falsch);
  if (!haken.some(k => k.checked)) { $('#e-leistung').textContent = 'Bitte wählen Sie etwas aus, auch „Weiß ich noch nicht“ geht.'; fehler.unshift(feld); }
  if (fehler.length) { fehler[0].focus(); return; }
  const danke = Object.assign(document.createElement('div'), { className: 'danke', tabIndex: -1, innerHTML: '<h3>Danke für Ihre Anfrage</h3><p>Demo: Es wurde noch nichts verschickt. Auf der fertigen Seite gehen Ihre Angaben und Fotos an HC-Autokosmetik.</p>' });
  form.replaceChildren(danke); danke.focus();
});

// Leistungsliste: am Computer immer offen, am Handy zugeklappt
const schmal = matchMedia('(max-width: 860px)'), listen = $$('.spalten details');
const klappen = () => listen.forEach(d => { d.open = !schmal.matches; $('summary', d).tabIndex = schmal.matches ? 0 : -1; });
klappen(); schmal.addEventListener('change', klappen);
listen.forEach(d => $('summary', d).addEventListener('click', e => { if (!schmal.matches) e.preventDefault(); }));

// Einblenden beim Scrollen
const zeigen = $$('.kopfzeile, .flaeche, .trenner p, .rad, .wahl, .wand, .index h2, .index .dach, .fragen h2, .fragen .dach, .fragen details, .spalten, .wege, form, .objekt figure, .objekt li, .satzspiegel, .vorteile img, .strecke, .preis .rand > *, .gebiet .rand, .anfahrt .rand > *, .lupe li, .schritte li, .verzeichnis li, .grenzen .rand > *');
const io = new IntersectionObserver(l => l.forEach(e => { if (e.isIntersecting) { e.target.classList.add('da'); io.unobserve(e.target); } }), { rootMargin: '0px 0px -8% 0px', threshold: .05 });
zeigen.forEach(z => { z.classList.add('zeig'); io.observe(z); });

// Firma: Licht in der Halle, sobald ein gutes Stück davon zu sehen ist
if ($('.halle')) {
  const halle = $('.halle');
  const gesehen = new IntersectionObserver((l, o) => { if (l.some(e => e.isIntersecting)) { $('.betrieb').classList.add('an'); o.disconnect(); } }, { threshold: .4 });
  gesehen.observe(halle); gesehen.observe($('.google')); // auch wer schnell am Foto vorbeiwischt, sieht leuchtende Sterne
}

// Effekte mit der Maus: Licht, Neigung, sanftes Scrollen
if (!ruhig && matchMedia('(hover: hover) and (pointer: fine)').matches) {
  const wurzel = document.documentElement;
  const kanten = $$('.flaeche, .spalten details'), strahlen = $$('.index, .kontakt'), karten = $$('.flaeche');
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
