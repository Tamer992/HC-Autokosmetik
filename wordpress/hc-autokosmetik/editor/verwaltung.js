/* Einstellungsseite: Bild und Video aus der Mediathek wählen, Beispielmedien Stück für Stück holen */
document.addEventListener('click', (e) => {
  const zelle = e.target.closest('td'), feld = zelle?.querySelector('input[type=hidden]');
  const zeigen = (wert, url) => { const v = zelle.querySelector('img, video'); feld.value = wert; v.src = url; v.style.display = url ? 'block' : 'none'; };
  if (e.target.matches('[data-hc-waehlen]')) {
    const film = e.target.dataset.hcWaehlen === 'video';
    const fenster = wp.media({ title: film ? 'Video wählen oder hochladen' : 'Bild wählen oder hochladen', button: { text: 'Übernehmen' }, multiple: false, library: { type: film ? 'video' : 'image' } });
    fenster.on('select', () => {
      const a = fenster.state().get('selection').first().toJSON(), name = feld.id.replace(/^hc-/, '');
      zeigen(a.id, a.url);
      const szene = /^(film\d)_pc$/.exec(name)?.[1];
      if (!szene) return;
      // Neues Video: ganz und in normalem Tempo zeigen, die alte Handyfassung gehört nicht dazu
      const setze = (n, w) => { document.getElementById(`hc-${szene}_${n}`).value = w; };
      setze('von', '0'); setze('bis', '0'); setze('tempo', '1'); setze('mitte', '50% 50%'); setze('handy', '');
      const alt = document.getElementById(`hc-${szene}_handy`).closest('td').querySelector('video');
      alt.removeAttribute('src'); alt.style.display = 'none';
    });
    fenster.open();
  }
  if (e.target.matches('[data-hc-leeren]')) { const s = zelle.querySelector('[data-hc-standard]'); zeigen(s?.dataset.hcStandard || '', s?.dataset.hcAdresse || ''); }
});

const holen = document.querySelector('[data-hc-holen]');
holen?.addEventListener('click', async () => {
  const karte = holen.closest('.card'), balken = karte.querySelector('progress'), stand = karte.querySelector('[data-hc-stand]');
  const frage = (felder) => fetch(hcVerwaltung.ajax, { method: 'POST', body: new URLSearchParams({ nonce: hcVerwaltung.nonce, ...felder }) }).then((r) => r.json());
  holen.disabled = true; balken.hidden = false;
  const offen = [];
  try {
    const { liste } = await frage({ action: 'hc_medien_liste' });
    balken.max = liste.length;
    for (const [i, schluessel] of liste.entries()) {
      stand.textContent = `Datei ${i + 1} von ${liste.length} …`;
      const a = await frage({ action: 'hc_medium', schluessel }).catch(() => ({ ok: false, grund: 'Der Server hat nicht geantwortet.' }));
      if (!a.ok) offen.push(`${schluessel}: ${a.grund}`);
      balken.value = i + 1;
    }
    stand.textContent = offen.length ? `${offen.length} Dateien fehlen noch, bitte noch einmal klicken. ${offen[0]}` : 'Fertig. Alle Bilder und Filme liegen in der Mediathek.';
  } catch { stand.textContent = 'Die Verbindung ist abgebrochen, bitte noch einmal klicken.'; }
  holen.disabled = false;
});
