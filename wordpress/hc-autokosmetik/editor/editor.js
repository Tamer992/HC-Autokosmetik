/* Bearbeiten direkt auf der Seite: Texte anklicken und tippen, Bilder und Links über die Leiste unten. */
(function () {
  const main = document.querySelector('main[data-hc-inhalt]'), daten = window.hcEditor;
  if (!main) return;
  const verlauf = [];
  let wahl = {}, geaendert = false, feldZuvor = null, ersetzt = null;
  const FEST = '[data-fest]', TEXT = '[contenteditable="plaintext-only"]';
  // Bilder, die übereinander liegen: ein Klick zeigt sie alle zur Auswahl
  const STAPEL = '.patient, .schieber, .dreher, .bilder, .m-rad figure';
  const lupe = (b) => b.closest('.m-lupe'); // vergrößerter Ausschnitt: Lage und Zoom stehen am Rahmen

  const neu = (tag, attr = {}, ...kinder) => {
    const e = document.createElement(tag);
    Object.entries(attr).forEach(([k, v]) => (k === 'click' ? e.addEventListener('click', v) : e.setAttribute(k, v)));
    e.append(...kinder);
    return e;
  };

  const vorbereiten = () => {
    main.querySelectorAll('[hidden]').forEach((e) => {
      if (e.closest(FEST)) return;
      e.removeAttribute('hidden');
      e.setAttribute('data-hc-aus', '');
    });
    main.querySelectorAll('details:not([open])').forEach((d) => { d.open = true; if (!d.closest(FEST)) d.setAttribute('data-hc-zu', ''); });
    const gesperrt = `${FEST}, [data-wert], ${TEXT}, textarea`;
    main.querySelectorAll('*').forEach((e) => {
      if (e.closest(gesperrt)) return;
      const texte = [...e.childNodes].filter((k) => k.nodeType === 3 && k.textContent.trim());
      if (!texte.length) return;
      // Steht Text neben Symbolen, Feldern oder Listen, wird nur der Text beschreibbar, damit Tippen sie nicht löscht
      if ([...e.children].some((k) => k.matches(`input, img, i, ul, ol, div, ${FEST}, [data-wert]`) || k.querySelector(`input, img, ${FEST}, [data-wert]`))) {
        texte.forEach((t) => { const h = neu('hc-t', { contenteditable: 'plaintext-only' }); t.replaceWith(h); h.append(t); });
      } else e.setAttribute('contenteditable', 'plaintext-only');
    });
  };

  /* ---------- Leiste ---------- */
  const meldung = neu('p', { class: 'hc-meldung', role: 'status' });
  const knopf = (text, tun, klasse = '', hilfe = '') => neu('button', { type: 'button', class: 'hc-knopf ' + klasse, click: tun, ...(hilfe && { 'aria-label': hilfe, title: hilfe }) }, text);
  const feld = (id, name, attr = {}) => { const f = neu('input', { type: 'text', id, ...attr }); return [neu('label', { for: id }, name), f]; };
  const gruppe = (...teile) => neu('div', { class: 'hc-gruppe' }, ...teile);

  const [linkName, linkFeld] = feld('hc-ziel', 'Link-Ziel', { list: 'hc-ziele' });
  const linkBlock = gruppe(linkName, linkFeld, neu('datalist', { id: 'hc-ziele' }, ...daten.ziele.map(([wert, name]) => neu('option', { value: wert }, name))));

  const stapelWahl = neu('div', { class: 'hc-stapel' });
  const [altName, altFeld] = feld('hc-alt', 'Bildbeschreibung');
  const regler = (id, name, max, hilfe) => { const [l, f] = feld(id, name, { type: 'range', min: 0, max, step: 1 }); f.setAttribute('aria-label', hilfe); return [l, f]; };
  const [xName, xFeld] = regler('hc-x', 'Ausschnitt ↔', 100, 'Bildausschnitt waagerecht');
  const [yName, yFeld] = regler('hc-y', '↕', 100, 'Bildausschnitt senkrecht');
  const [zName, zFeld] = regler('hc-z', 'Größe', 600, 'Bildausschnitt vergrößern');
  zFeld.min = 100;
  const altBlock = gruppe(altName, altFeld), zoomBlock = gruppe(zName, zFeld), lageBlock = gruppe(xName, xFeld, yName, yFeld);
  const bildBlock = gruppe(stapelWahl, knopf('Bild tauschen', () => bildWaehlen()), altBlock, lageBlock, zoomBlock);

  const ueberallText = neu('span');
  const ueberallBlock = gruppe(ueberallText, knopf('Dort auch tauschen', () => ueberall(true)), knopf('Nur hier', () => { ersetzt = null; ueberallBlock.hidden = true; }));
  ueberallBlock.hidden = true;

  const teilLink = neu('a', { class: 'hc-knopf', target: '_blank', rel: 'noopener' });
  const teilBlock = gruppe(teilLink);
  const rotBlock = gruppe(knopf('Markierte Wörter rot', () => rot()));

  const umbau = (art, name) => {
    const aus = knopf('Ausblenden', () => umbauen(art, 'aus'));
    const block = gruppe(neu('span', { class: 'hc-titel' }, name), knopf('↑', () => umbauen(art, 'hoch'), '', name + ' nach oben'), knopf('↓', () => umbauen(art, 'runter'), '', name + ' nach unten'),
      knopf('Kopieren', () => umbauen(art, 'kopie')), aus, knopf('Löschen', () => umbauen(art, 'weg'), 'hc-knopf--rot'));
    return { block, aus };
  };
  const eintragGruppe = umbau('eintrag', 'Eintrag'), abschnittGruppe = umbau('abschnitt', 'Abschnitt');
  const [punktName, punktFeld] = feld('hc-punkt', 'Name in „Auf dieser Seite“', { maxlength: 40 });
  const punktBlock = gruppe(punktName, punktFeld);

  const zurueck = knopf('Rückgängig', () => {
    const stand = verlauf.pop();
    if (stand === undefined) return;
    main.innerHTML = stand;
    main.querySelectorAll('[data-hc-wahl]').forEach((e) => e.removeAttribute('data-hc-wahl'));
    markieren({});
    feldZuvor = null;
    zurueck.disabled = !verlauf.length;
    geaendert = true;
  });
  zurueck.disabled = true;
  const speichernKnopf = knopf('Speichern', () => speichern(), 'hc-knopf--haupt');

  const leiste = neu('div', { class: 'hc-leiste', role: 'region', 'aria-label': 'Seite bearbeiten' },
    neu('div', { class: 'hc-zeile' }, ueberallBlock, teilBlock, linkBlock, bildBlock, rotBlock, eintragGruppe.block, abschnittGruppe.block, punktBlock),
    neu('div', { class: 'hc-zeile hc-zeile--fest' }, meldung, zurueck, knopf('Verwerfen', () => {
      if (geaendert && !confirm('Alle Änderungen seit dem letzten Speichern verwerfen?')) return;
      geaendert = false;
      location.reload();
    }), speichernKnopf));
  document.body.append(leiste);
  new ResizeObserver(() => { document.body.style.paddingBottom = leiste.offsetHeight + 'px'; }).observe(leiste);

  const sagen = (text, fehler) => { meldung.textContent = text; meldung.classList.toggle('ist-fehler', !!fehler); };

  /* ---------- Auswahl ---------- */
  const eintragVon = (el) => {
    for (let e = el; e && e !== main && e.parentElement !== main; e = e.parentElement) {
      if (e.closest(FEST) || ['TD', 'TH', 'DT', 'DD', 'BR', 'THEAD', 'TBODY', 'HC-T', 'EM', 'SMALL', 'LEGEND', 'INPUT'].includes(e.tagName)) continue;
      if (e.matches('li, details, tr, figure, p, blockquote')) return e;
      if ([...e.parentElement.children].some((g) => g !== e && g.tagName === e.tagName && g.classList[0] === e.classList[0])) return e;
    }
    return null;
  };

  const lageVon = (b) => {
    const s = getComputedStyle(b);
    if (b.dataset.hg || lupe(b)) return ['--x', '--y'].map((n) => { const z = parseFloat(s.getPropertyValue(n)); return isNaN(z) ? 50 : z; });
    return s.objectPosition.split(' ').map(parseFloat);
  };

  const markieren = (w) => {
    main.querySelectorAll('[data-hc-wahl]').forEach((e) => e.removeAttribute('data-hc-wahl'));
    wahl = w;
    ['abschnitt', 'eintrag', 'bild'].forEach((n) => wahl[n]?.setAttribute('data-hc-wahl', n));
    const teil = wahl.teil, b = wahl.bild, hg = !!b?.dataset.hg, baustein = wahl.abschnitt?.matches('.hc-teil');
    teilBlock.hidden = !teil; linkBlock.hidden = !wahl.link; bildBlock.hidden = !b; rotBlock.hidden = !wahl.titel;
    eintragGruppe.block.hidden = !wahl.eintrag; abschnittGruppe.block.hidden = punktBlock.hidden = !wahl.abschnitt || baustein;
    if (teil) { teilLink.textContent = `${teil[0]} ändern`; teilLink.href = teil[1]; }
    if (wahl.link) linkFeld.value = wahl.link.getAttribute('href') || '';
    if (b) {
      altBlock.hidden = hg; altFeld.value = b.getAttribute('alt') || '';
      zoomBlock.hidden = !hg && !lupe(b); lageBlock.hidden = zoomBlock.hidden && getComputedStyle(b).objectFit !== 'cover';
      [xFeld.value, yFeld.value] = lageVon(b);
      if (lupe(b)) zFeld.value = 100 * getComputedStyle(b).getPropertyValue('--z') || 100;
      if (hg) zFeld.value = parseFloat(getComputedStyle(b).backgroundSize) || 100;
      const liste = wahl.stapel || [];
      stapelWahl.hidden = liste.length < 2;
      stapelWahl.replaceChildren(...liste.map((x, i) => {
        const k = neu('button', { type: 'button', 'aria-label': `Bild ${i + 1} von ${liste.length}`, 'aria-pressed': x === b, click: () => auswaehlen(x, x, liste) }, neu('img', { src: x.getAttribute('src'), alt: '' }));
        return k;
      }));
    }
    if (wahl.eintrag) eintragGruppe.aus.textContent = wahl.eintrag.hasAttribute('data-hc-aus') ? 'Einblenden' : 'Ausblenden';
    if (wahl.abschnitt) {
      abschnittGruppe.aus.textContent = wahl.abschnitt.hasAttribute('data-hc-aus') ? 'Einblenden' : 'Ausblenden';
      punktFeld.value = wahl.abschnitt.dataset.punkt || '';
    }
  };

  const auswaehlen = (ziel, bild, stapel) => {
    if (!ziel || ziel === main) return markieren({});
    const fest = ziel.closest(FEST), link = ziel.closest('a'), abschnitt = (bild || ziel).closest('main > *');
    const film = abschnitt?.querySelector('[data-fest="hc_film"]');
    markieren({
      link: link && main.contains(link) && !fest ? link : null,
      bild: bild || null, stapel,
      titel: ziel.closest('h1, h2') && ziel.closest(TEXT) && !fest ? ziel.closest('h1, h2') : null,
      eintrag: fest || stapel ? null : eintragVon(bild || ziel), // Bilder im Stapel gehören zu festen Knöpfen, einzeln löschen verschöbe die Zuordnung
      abschnitt: abschnitt?.matches(FEST) ? null : abschnitt,
      teil: fest && daten.teile[fest.dataset.fest.split(':')[0]] ? daten.teile[fest.dataset.fest.split(':')[0]] : ziel.closest('[data-wert]') ? ['Kontaktdaten', daten.angaben] : film ? daten.teile.hc_film : null,
    });
    if (fest?.dataset.fest === 'hc_sprungleiste') sagen('Diese Leiste entsteht aus den Abschnitten. Den Namen ändern Sie am Abschnitt selbst.');
    else if (fest && wahl.teil) sagen('Dieser Teil gilt für alle Seiten und wird an einer Stelle geändert.');
    else sagen(geaendert ? 'Noch nicht gespeichert' : '');
  };

  main.addEventListener('click', (e) => {
    if (e.target.closest('a, button, summary, label, select, input, textarea')) e.preventDefault();
    const unter = document.elementsFromPoint(e.clientX, e.clientY).filter((x) => main.contains(x) && !x.closest(FEST));
    const bilder = unter.filter((x) => x.tagName === 'IMG' || x.dataset.hg);
    let bild = e.target.closest(TEXT) ? null : bilder.find((x) => getComputedStyle(x).opacity > 0) || bilder[0], stapel;
    if (bild) {
      const rad = bild.closest('.rad'), s = bild.closest(STAPEL); // die Felge im Farbwähler kommt aus den Bildern darunter
      stapel = rad ? [...rad.closest('section').querySelectorAll('.vorrat img')] : s ? [...s.querySelectorAll('img')] : null;
      if (rad) bild = stapel[0];
    }
    auswaehlen(e.target, bild, stapel);
  }, true);
  main.addEventListener('focusin', (e) => { if (e.target.closest(TEXT)) auswaehlen(e.target); });
  ['submit', 'dragstart', 'drop', 'change'].forEach((t) => main.addEventListener(t, (e) => e.preventDefault(), true));

  main.addEventListener('keydown', (e) => {
    if (!e.target.closest(TEXT)) return;
    if (e.key === 'Enter') e.preventDefault();
    // In Fragen und Knöpfen löst die Leertaste sonst das Element aus
    if (e.key === ' ' && e.target.closest('summary, button')) { e.preventDefault(); document.execCommand('insertText', false, ' '); }
  });
  main.addEventListener('keyup', (e) => { if (e.key === ' ' && e.target.closest('summary, button')) e.preventDefault(); });
  main.addEventListener('beforeinput', (e) => { // vor der ersten Änderung in einem Feld den Stand merken
    const f = e.target.closest(TEXT);
    if (f && f !== feldZuvor) { merken(); feldZuvor = f; }
  });
  main.addEventListener('input', () => { geaendert = true; sagen('Noch nicht gespeichert'); });

  /* ---------- Punkte auf Bildern und Karte verschieben ---------- */
  let punkt = null;
  main.addEventListener('pointerdown', (e) => {
    const p = document.elementsFromPoint(e.clientX, e.clientY).find((x) => main.contains(x) && /left\s*:/.test(x.getAttribute('style') || '') && !x.closest(FEST));
    if (!p) return;
    punkt = { p, x: e.clientX, y: e.clientY, l: parseFloat(p.style.left), t: parseFloat(p.style.top), zieht: false };
  });
  addEventListener('pointermove', (e) => {
    if (!punkt) return;
    const { p } = punkt, r = p.offsetParent.getBoundingClientRect(), dx = e.clientX - punkt.x, dy = e.clientY - punkt.y;
    if (!punkt.zieht) { if (Math.hypot(dx, dy) < 5) return; merken(); feldZuvor = null; punkt.zieht = true; getSelection().removeAllRanges(); }
    e.preventDefault();
    const grenze = (n) => Math.round(Math.max(0, Math.min(100, n)) * 10) / 10 + '%';
    p.style.left = grenze(punkt.l + dx / r.width * 100); p.style.top = grenze(punkt.t + dy / r.height * 100);
  });
  ['pointerup', 'pointercancel'].forEach((t) => addEventListener(t, () => { punkt = null; }));

  /* ---------- Ändern ---------- */
  function merken() {
    verlauf.push(main.innerHTML);
    if (verlauf.length > 50) verlauf.shift();
    zurueck.disabled = false;
    geaendert = true;
    sagen('Noch nicht gespeichert');
  }

  function umbauen(art, was) {
    const e = wahl[art];
    if (!e || !e.isConnected) return;
    if (was === 'weg' && art === 'abschnitt') {
      if (main.querySelectorAll(':scope > section').length < 2) return sagen('Der letzte Abschnitt bleibt erhalten.', true);
      if (!confirm('Den ganzen Abschnitt löschen?')) return;
    }
    if ((was === 'hoch' && !e.previousElementSibling) || (was === 'runter' && !e.nextElementSibling)) return;
    merken();
    if (was === 'hoch') e.previousElementSibling.before(e);
    if (was === 'runter') e.nextElementSibling.after(e);
    if (was === 'aus') e.toggleAttribute('data-hc-aus');
    if (was === 'weg') { e.remove(); return markieren({}); }
    if (was === 'kopie') {
      const k = e.cloneNode(true);
      [k, ...k.querySelectorAll('*')].forEach((x) => ['id', 'data-hc-wahl', 'data-punkt'].forEach((a) => x.removeAttribute(a)));
      e.after(k);
    }
    markieren(wahl);
    e.scrollIntoView({ block: 'nearest' });
  }

  function rot() {
    const s = getSelection();
    if (!s.rangeCount || s.isCollapsed || !wahl.titel?.contains(s.anchorNode) || !wahl.titel.contains(s.focusNode)) return sagen('Erst in der Überschrift die Wörter markieren.', true);
    merken();
    const text = s.toString(), bereich = s.getRangeAt(0), em = [...wahl.titel.querySelectorAll('em')].filter((x) => bereich.intersectsNode(x) && x.textContent.trim() && x.contains(s.anchorNode) && x.contains(s.focusNode));
    if (em.length) return em.forEach((x) => x.replaceWith(...x.childNodes)); // schon rot: wieder normal
    bereich.deleteContents();
    bereich.insertNode(neu('em', {}, text));
    wahl.titel.querySelectorAll('em:empty').forEach((x) => x.remove());
  }

  linkFeld.addEventListener('change', () => {
    const ziel = linkFeld.value.trim();
    if (!wahl.link) return;
    if (!/^(https?:\/\/|\/|#|mailto:|tel:)/i.test(ziel)) {
      linkFeld.value = wahl.link.getAttribute('href') || '';
      return sagen('Ein Link beginnt mit https://, /, #, mailto: oder tel:', true);
    }
    merken();
    wahl.link.setAttribute('href', ziel);
  });
  altFeld.addEventListener('change', () => { if (wahl.bild) { merken(); wahl.bild.setAttribute('alt', altFeld.value); } });
  punktFeld.addEventListener('change', () => {
    const a = wahl.abschnitt, name = punktFeld.value.trim();
    if (!a) return;
    merken();
    if (!name) return a.removeAttribute('data-punkt');
    a.dataset.punkt = name;
    if (a.id) return;
    const basis = name.toLowerCase().replace(/[äöüß]/g, (z) => ({ ä: 'ae', ö: 'oe', ü: 'ue', ß: 'ss' }[z])).replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '') || 'abschnitt';
    let id = basis;
    for (let i = 2; document.getElementById(id); i++) id = `${basis}-${i}`;
    a.id = id;
  });
  [xFeld, yFeld, zFeld].forEach((f) => {
    f.addEventListener('pointerdown', () => { if (wahl.bild) merken(); });
    f.addEventListener('keydown', (e) => { if (wahl.bild && !e.repeat && e.key.startsWith('Arrow')) merken(); });
    f.addEventListener('input', () => {
      const b = wahl.bild;
      if (!b) return;
      const l = lupe(b);
      if (l && f === zFeld) l.style.setProperty('--z', f.value / 100);
      else if (f === zFeld) b.style.setProperty('--zoom', +f.value > 100 ? f.value + '%' : 'cover');
      else if (b.dataset.hg || l) { (l || b).style.setProperty('--x', xFeld.value + '%'); (l || b).style.setProperty('--y', yFeld.value + '%'); }
      else b.style.objectPosition = `${xFeld.value}% ${yFeld.value}%`;
      geaendert = true;
    });
  });

  const schluessel = (b) => { const px = /images\.pexels\.com\/photos\/(\d+)\//.exec(b.getAttribute('src') || ''), wp = /\bwp-image-(\d+)\b/.exec(b.className); return px ? 'px:' + px[1] : wp ? 'wp:' + wp[1] : ''; };

  function bildWaehlen() {
    const bild = wahl.bild;
    if (!bild) return;
    const fenster = wp.media({ title: 'Bild wählen oder hochladen', button: { text: 'Dieses Bild verwenden' }, multiple: false, library: { type: 'image' } });
    fenster.on('select', () => {
      const a = fenster.state().get('selection').first().toJSON();
      merken();
      if (bild.dataset.hg) {
        bild.style.setProperty('--bild', `url("${a.url}")`);
        bild.style.setProperty('--x', '50%'); bild.style.setProperty('--y', '50%'); bild.style.setProperty('--zoom', 'cover');
        return markieren(wahl);
      }
      const alt = schluessel(bild);
      bild.setAttribute('src', a.url);
      bild.removeAttribute('srcset');
      bild.style.objectPosition = '';
      if (a.width && a.height) { bild.setAttribute('width', a.width); bild.setAttribute('height', a.height); }
      [...bild.classList].filter((c) => c.startsWith('wp-image-')).forEach((c) => bild.classList.remove(c));
      bild.classList.add('wp-image-' + a.id);
      if (a.alt) bild.setAttribute('alt', a.alt);
      markieren(wahl);
      if (!a.alt) sagen('Bitte die Bildbeschreibung zum neuen Bild anpassen.');
      ersetzt = alt && alt !== 'wp:' + a.id ? { alt, neu: a.id } : null;
      ueberall(false);
    });
    fenster.open();
  }

  async function ueberall(tun) {
    ueberallBlock.hidden = true;
    if (!ersetzt) return;
    const a = await senden({ action: 'hc_bild_ueberall', id: daten.id, nonce: daten.nonce, alt: ersetzt.alt, neu: ersetzt.neu, ...(tun && { tun: 1 }) }).catch(() => ({}));
    if (!a.ok) { if (tun) sagen(a.grund || 'Das Tauschen auf den anderen Seiten hat nicht geklappt.', true); return; }
    if (tun) { ersetzt = null; return sagen(`Auf ${a.seiten} weiteren Seiten getauscht. Diese Seite bitte noch speichern.`); }
    if (!a.seiten) return;
    ueberallText.textContent = `Das alte Bild steht auch auf ${a.seiten} ${a.seiten === 1 ? 'anderen Seite' : 'anderen Seiten'}.`;
    ueberallBlock.hidden = false;
  }

  /* ---------- Speichern ---------- */
  const fertigesHtml = () => {
    const k = main.cloneNode(true);
    k.querySelectorAll('[data-fest]').forEach((f) => f.replaceWith('[' + f.dataset.fest + ']'));
    k.querySelectorAll('[data-wert]').forEach((w) => { w.textContent = ''; });
    k.querySelectorAll('hc-t').forEach((h) => h.replaceWith(...h.childNodes));
    ['contenteditable', 'data-hc-wahl'].forEach((n) => k.querySelectorAll(`[${n}]`).forEach((e) => e.removeAttribute(n)));
    k.querySelectorAll('[data-hc-aus]').forEach((e) => { e.removeAttribute('data-hc-aus'); e.setAttribute('hidden', ''); });
    k.querySelectorAll('[data-hc-zu]').forEach((d) => { d.removeAttribute('data-hc-zu'); d.removeAttribute('open'); });
    k.querySelectorAll('[style=""]').forEach((e) => e.removeAttribute('style'));
    // Kopierte Antworten im Formular bekommen ihren eigenen Wert
    const werte = new Set();
    k.querySelectorAll('input[type=checkbox][value], input[type=radio][value]').forEach((i) => {
      const w = i.name + '|' + i.value;
      if (werte.has(w)) i.setAttribute('value', i.parentElement.textContent.trim());
      werte.add(w);
    });
    return k.innerHTML + '<!--ende-->';
  };

  async function senden(felder) {
    const antwort = await fetch(daten.ajax, { method: 'POST', credentials: 'same-origin', body: new URLSearchParams(felder) });
    return antwort.json();
  }

  async function speichern(zweiterVersuch) {
    if (leiste.contains(document.activeElement)) document.activeElement.blur();
    speichernKnopf.disabled = true;
    sagen('Speichert …');
    const html = fertigesHtml();
    try {
      const a = await senden({ action: 'hc_speichern', id: daten.id, nonce: daten.nonce, stand: daten.stand, inhalt: html });
      if (a.ok) {
        daten.stand = a.stand;
        geaendert = html !== fertigesHtml();
        sagen(geaendert ? 'Noch nicht gespeichert' : 'Gespeichert');
      } else if (a.grund === 'nonce' && !zweiterVersuch) {
        const n = await senden({ action: 'hc_nonce', id: daten.id });
        if (!n.ok) throw new Error();
        daten.nonce = n.nonce;
        return speichern(true);
      } else sagen(a.grund || 'Speichern fehlgeschlagen.', true);
    } catch {
      sagen('Speichern fehlgeschlagen. Melden Sie sich in einem zweiten Tab neu an und speichern Sie dann noch einmal.', true);
    } finally {
      speichernKnopf.disabled = false;
    }
  }

  document.addEventListener('keydown', (e) => { if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 's') { e.preventDefault(); speichern(); } });
  window.addEventListener('beforeunload', (e) => { if (geaendert) e.preventDefault(); });

  vorbereiten();
  markieren({});
  sagen('Text anklicken und tippen. Für Bilder auf das Bild klicken.');
})();
