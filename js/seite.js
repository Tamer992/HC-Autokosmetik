const $ = (s, w = document) => w.querySelector(s), $$ = (s, w = document) => [...w.querySelectorAll(s)];
const ruhig = matchMedia('(prefers-reduced-motion: reduce)').matches;
document.documentElement.classList.add('js');
// In WordPress stehen diese Texte unter HC-Autokosmetik → Einstellungen
const TEXTE = window.hcSeite?.texte || {
  name: 'Bitte tragen Sie Ihren Namen ein.', kontakt: 'Bitte tragen Sie eine Telefonnummer oder E-Mail-Adresse ein.', leistung: 'Bitte wählen Sie etwas aus, auch „Weiß ich noch nicht“ geht.',
  danke: 'Danke für Ihre Anfrage', danach: 'Demo: Es wurde noch nichts verschickt. Auf der fertigen Seite gehen Ihre Angaben und Fotos an HC-Autokosmetik.',
  fotos: 'Nicht alles wurde übernommen. Möglich sind 6 Bilder mit je höchstens 15 MB.', spielen: 'Film abspielen', anfragen: 'anfragen', zu: 'Anfrage zu:', farbe: 'Gewünschte Oberfläche:' };

// Film: Auto, Innenraum, Felge. Zwei Ebenen blenden ineinander über, die hintere lädt schon die nächste Szene
if ($('.start .film') && window.hcSeite?.film.length !== 0) {
  // In WordPress kommen die Szenen aus den Einstellungen: [Datei am PC, Datei am Handy, Anfang, Ende, Tempo, Bildmitte]
  const pexels = (id, bilder) => ['1920_1080', '1280_720'].map(g => `https://videos.pexels.com/video-files/${id}/${id}-hd_${g}_${bilder}fps.mp4`);
  const SZENEN = window.hcSeite?.film || [[...pexels('6872081', 25), .6, 5.6, .7, '50% 60%'], [...pexels('6157907', 30), .3, 4.3, .7, '50% 50%'], [...pexels('13643108', 24), 1.6, 4.6, .5, '50% 45%']];
  const BLENDE = 0.55, filme = $$('.film video'), pause = $('.pause'), anhalten = pause.textContent;
  let vorn = 0, szene = 0, steht = ruhig;
  const [erster, zweiter] = filme;
  const laden = (v, n) => {
    const [pc, handy, anfang, , tempo, mitte] = SZENEN[n];
    v.src = innerWidth > 860 ? pc : handy || pc;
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
    if (i !== vorn || steht || wechselt || v.currentTime < Math.min(SZENEN[szene][3] || Infinity, v.duration) - BLENDE) return;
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
    pause.textContent = steht ? TEXTE.spielen : anhalten;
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
  const imWeg = innerWidth <= 860 && ['main form', '.waehler'].some(s => { const r = $(s)?.getBoundingClientRect(); return r && r.top < innerHeight && r.bottom > 0; });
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

// Auswahl ins Anfrageformular übernehmen
const name = r => r.parentElement.textContent.trim();
const form = $('main form'), nachricht = $('textarea'); let vorschlag = '', zeigeArbeiten;
const uebernehmen = (leistung, text) => {
  if (!form?.elements.leistung) return; // schon abgeschickt
  const kreuz = leistung && $(`form [value="${CSS.escape(leistung)}"]`); if (kreuz) kreuz.checked = true;
  zeigeArbeiten();
  if (!text || (nachricht.value && nachricht.value !== vorschlag)) return; // eigenen Text nie überschreiben
  nachricht.value = vorschlag = text;
};

// Veredelungs-Wähler
if ($('.waehler')) {
  const oben = $('.rad .oben'), unten = $('.rad .unten'), beschreibung = $('.wahl .text'), anfrage = $('[data-anfrage]');
  oben.removeAttribute('srcset'); unten.removeAttribute('srcset'); // WordPress ergänzt srcset, das hätte Vorrang vor src
  const vorrat = $$('.vorrat > div').map(d => [$('img', d), $('p', d).textContent]);
  $$('.wahl input').forEach((r, i) => {
    if (!vorrat[i]) return;
    const [bild, text] = vorrat[i]; new Image().src = bild.src; if (r.checked) { oben.src = unten.src = bild.src; beschreibung.textContent = text; }
    r.addEventListener('change', () => {
      unten.src = oben.src;
      oben.src = bild.src; oben.alt = bild.alt;
      oben.classList.remove('dreht'); void oben.offsetWidth; oben.classList.add('dreht');
      beschreibung.textContent = text; anfrage.textContent = `${name(r)} ${TEXTE.anfragen}`;
    });
  });
  anfrage.addEventListener('click', () => uebernehmen('Veredelung', `${TEXTE.farbe} ${name($('.wahl :checked'))}`));
}

// Rundgang ums Auto
if ($('.buehne')) {
  const buehne = $('.buehne'), wechsel = $('.wechsel'), rundKnopf = $('.buehne .knopf'), termin = rundKnopf.textContent;
  let bildStapel = 0, bildWeg;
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
    const ganz = b.id === 'b0';
    buehne.classList.toggle('nah', !ganz);
    if (!ganz) $('.rahmen').style.setProperty('--ziel', b.dataset.ziel);
    zeigeBild(b);
    $$('.tafel').forEach(t => t.classList.toggle('an', t.dataset.b === b.value));
    rundKnopf.textContent = ganz ? termin : `${name(b)} ${TEXTE.anfragen}`;
    wechsel.classList.remove('neu'); void wechsel.offsetWidth; wechsel.classList.add('neu');
  };
  $$('.buehne .reiter input').forEach(b => b.addEventListener('change', () => zeigeBereich(b)));
  zeigeBereich($('.reiter :checked'));
  rundKnopf.addEventListener('click', () => { const b = $('.reiter :checked'); uebernehmen(b.id === 'b0' ? '' : b.value); });
}

// Anfrage auf einen Blick: Arbeiten im Klappfeld ankreuzen, das Feld nennt die Auswahl. Versendet nur in WordPress
// Impressum, Datenschutz und Fehlerseite haben kein Formular
if (form) {
  const auswahl = $('.datei input'), feld = $('.arbeiten summary'), haken = $$('[name=leistung]'), leer = $('b', feld).textContent;
  zeigeArbeiten = () => {
    const gewaehlt = haken.filter(k => k.checked).map(name);
    $('b', feld).textContent = gewaehlt.join(', ') || leer;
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
  if (seite.leistung !== undefined) uebernehmen(seite.leistung, seite.anliegen && `${TEXTE.zu} ${seite.anliegen}`);

  // Fotos: sammeln, zeigen, einzeln entfernen
  const FOTOS = 6, MB = 15; let fotos = [];
  const nimm = neu => {
    const gut = [...neu].filter(d => (d.type.startsWith('image/') || /\.hei[cf]$/i.test(d.name)) && d.size <= MB * 1e6).slice(0, FOTOS - fotos.length);
    fotos.push(...gut);
    $('#e-fotos').textContent = gut.length < neu.length ? TEXTE.fotos : '';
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

  // Handyfotos vor dem Senden auf 2000 px verkleinern. Was der Browser nicht lesen kann (HEIC), geht im Original raus
  const kleiner = async f => {
    try {
      const b = await createImageBitmap(f), z = Math.min(1, 2000 / Math.max(b.width, b.height)), c = document.createElement('canvas');
      c.width = b.width * z; c.height = b.height * z; c.getContext('2d').drawImage(b, 0, 0, c.width, c.height);
      const neu = await new Promise(r => c.toBlob(r, 'image/jpeg', .85));
      return neu && neu.size < f.size ? new File([neu], f.name.replace(/\.\w+$/, '') + '.jpg', { type: 'image/jpeg' }) : f;
    } catch { return f; }
  };
  const PRUEFEN = {
    name: v => v.length > 1 ? '' : TEXTE.name,
    kontakt: v => /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(v) || (/^[0-9 +()\/-]+$/.test(v) && v.replace(/\D/g, '').length > 5) ? '' : TEXTE.kontakt,
  };
  const felder = Object.keys(PRUEFEN).map(n => form.elements[n]);
  const falsch = f => { const text = PRUEFEN[f.name](f.value.trim()); f.setAttribute('aria-invalid', !!text); $(`#e-${f.name}`).textContent = text; return !!text; };
  felder.forEach(f => {
    f.addEventListener('blur', () => f.value && falsch(f));
    f.addEventListener('input', () => f.getAttribute('aria-invalid') === 'true' && falsch(f));
  });
  form.addEventListener('submit', async e => {
    e.preventDefault(); const knopf = $('button.gross', form); if (knopf.disabled) return;
    const fehler = felder.filter(falsch);
    if (!haken.some(k => k.checked)) { $('#e-leistung').textContent = TEXTE.leistung; fehler.unshift(feld); }
    if (fehler.length) { fehler[0].focus(); return; }
    if (window.hcSeite) {
      const vorher = knopf.textContent, daten = new FormData(form);
      knopf.disabled = true; knopf.textContent = TEXTE.sendet; $('#e-senden').textContent = '';
      daten.set('action', 'hc_anfrage'); daten.set('seite', location.href); daten.delete('fotos');
      daten.set('leistung', $('b', feld).textContent); daten.set('wann', $('.zeit b').textContent); // die sichtbaren Namen
      for (const f of await Promise.all(fotos.map(kleiner))) daten.append('fotos[]', f);
      const ok = await fetch(window.hcSeite.ajax, { method: 'POST', body: daten }).then(r => r.json()).then(a => a.ok, () => false);
      knopf.disabled = false; knopf.textContent = vorher;
      if (!ok) { $('#e-senden').textContent = TEXTE.senden; return; }
    }
    const danke = Object.assign(document.createElement('div'), { className: 'danke', tabIndex: -1 });
    danke.append(Object.assign(document.createElement('h3'), { textContent: TEXTE.danke }), Object.assign(document.createElement('p'), { textContent: TEXTE.danach }));
    form.replaceChildren(danke); danke.focus();
  });
}

// Vorher/Nachher-Regler
$$('.schieber input').forEach(r => r.addEventListener('input', () => { r.parentNode.style.animation = 'none'; r.parentNode.style.setProperty('--teil', r.value + '%'); }));

// Leistungsliste: am Computer immer offen, am Handy zugeklappt
const schmal = matchMedia('(max-width: 860px)'), listen = $$('.spalten details, .m-liste details');
const klappen = () => listen.forEach(d => { d.open = !schmal.matches; $('summary', d).tabIndex = schmal.matches ? 0 : -1; });
klappen(); schmal.addEventListener('change', klappen);
listen.forEach(d => $('summary', d).addEventListener('click', e => { if (!schmal.matches) e.preventDefault(); }));

// Einblenden beim Scrollen
const zeigen = $$('.kopfzeile, .flaeche, .trenner p, .rad, .wahl, .wand, .index h2, .index .dach, .fragen h2, .fragen .dach, .fragen details, .spalten, .wege, form, .objekt figure, .objekt li, .satzspiegel, .vorteile img, .strecke, .preis .rand > *, .gebiet .rand, .anfahrt .rand > *, .lupe li, .schritte li, .verzeichnis li, .grenzen .rand > *, .m-szenen li, .m-licht li, .m-rau li, .m-tiefe h2, .m-pendel li, .m-doppel .rand > div, .m-stapel [data-teil], .m-schnitt h2, .m-regler [data-teil], .m-versetzt img, .m-liste details, .m-kopf, .m-pfeiler li, .m-kreuz li, .m-quadrate li, .m-streifen li, .m-zeichnung li, .m-treppe li, .m-mosaik li, .m-welle li, .m-platten li, .m-fenster [data-teil], .papier, .m-drei .feld > div');
const io = new IntersectionObserver(l => l.forEach(e => { if (e.isIntersecting) { e.target.classList.add('da'); io.unobserve(e.target); } }), { rootMargin: '0px 0px -8% 0px', threshold: .05 });
zeigen.forEach(z => { z.classList.add('zeig'); io.observe(z); });

// Firma: Licht in der Halle, sobald ein gutes Stück davon zu sehen ist
if ($('.halle')) {
  const halle = $('.halle');
  const gesehen = new IntersectionObserver((l, o) => { if (l.some(e => e.isIntersecting)) { $('.betrieb').classList.add('an'); o.disconnect(); } }, { threshold: .4 });
  gesehen.observe(halle); if ($('.google')) gesehen.observe($('.google')); // auch wer schnell am Foto vorbeiwischt, sieht leuchtende Sterne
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
