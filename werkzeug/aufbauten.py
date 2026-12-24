"""Abschnitte in mehreren Darstellungen. Welche Seite welche in welcher Reihenfolge nutzt, steht in texte/*.txt im Feld „aufbau“.
Regel (Tamer, 24.12.2026): Seiten nicht nach gleichem Muster, keine zwei Ortsseiten mit demselben Aufbau."""
import re
RIND = "https://www.google.com/maps/dir/?api=1&origin={}&destination=Nordring+48+67069+Ludwigshafen"
lupe = lambda src, alt, x, y, z: f'<div class="m-lupe" style="--x:{x}%;--y:{y}%;--z:{z}"><img loading="lazy" src="{src}" width="955" height="955" alt="{alt}"></div>'

# --- Startbereiche ---
def start_kante(c):
    n, alt, lage = c.feld("start"); return f'''<section class="m-kante"><div class="rand">
  <div>{{{{WEG}}}}
    {c.h1}</div>
  <div>{c.einleitung}
    {c.knoepfe}</div>
</div>
  <img src="{c.foto(n, 1900)}" srcset="{c.foto(n, 900)} 900w, {c.foto(n, 1900)} 1900w" sizes="100vw" width="1900" height="1425" alt="{alt}" style="object-position:{lage}" fetchpriority="high">
</section>'''

def start_farbe(c):
    ton, alt = c.feld("start"); return f'''<section class="m-farbe {ton}"><div class="rand">
  <div>{{{{WEG}}}}
    {c.h1}
    {c.einleitung}
    {c.knoepfe}</div>
  <figure><img src="bilder/felge-{ton}.webp" width="955" height="955" alt="{alt}" fetchpriority="high"><figcaption>Beispieldarstellung</figcaption></figure>
</div></section>'''

def start_breit(c):
    n, alt, lage = c.feld("start"); return f'''<section class="m-breit">
  <img src="{c.foto(n, 1900)}" srcset="{c.foto(n, 900)} 900w, {c.foto(n, 1900)} 1900w" sizes="100vw" width="1900" height="2850" alt="{alt}" style="object-position:{lage}" fetchpriority="high">
  <div class="rand"><div>{{{{WEG}}}}
    {c.h1}</div>
    <div>{c.einleitung}
    {c.knoepfe}</div></div>
</section>'''

def start_spalte(c):
    n, alt, lage = c.feld("start"); return f'''<section class="m-spalte"><div class="rand"><div>{{{{WEG}}}}
    {c.h1}
    {c.einleitung}
    {c.knoepfe}</div></div>
  <img src="{c.foto(n, 1100)}" width="1100" height="1650" alt="{alt}" style="object-position:{lage}" fetchpriority="high">
</section>'''

# --- Beschreibung ---
def szenen(c):
    """Je Punkt ein Ausschnitt aus der beschädigten Felge, zwei versetzte Spalten"""
    teile = "\n    ".join(f"<li>{lupe('bilder/felge-schaden.webp', f'{c.wort}, Beispieldarstellung: {x}', *lage.split())}<h3>{c.i(x)}</h3><p>{c.i(y)}</p></li>" for (_, x, y), lage in zip(c.punkte("Beschreibung"), c.feld("lupen"), strict=True))
    return f'''<section class="m-szenen hell"><div class="rand" data-teil="Beschreibung">
  <div>{c.h2("Beschreibung", "Die Leistung")}
    {c.absaetze("Beschreibung")}</div>
  <ul>
    {teile}
  </ul>
  <p class="bildhinweis">Beispieldarstellungen</p>
</div></section>'''

def lichtspiel(c):
    """Vier hohe Ausschnitte derselben Felge, unterschiedlich lang"""
    ton = c.feld("start")[0]
    teile = "\n    ".join(f"<li>{lupe(f'bilder/felge-{ton}.webp', f'{c.wort}, Beispieldarstellung: {x}', *lage.split())}<h3>{c.i(x)}</h3><p>{c.i(y)}</p></li>" for (_, x, y), lage in zip(c.punkte("Beschreibung"), c.feld("lupen"), strict=True))
    return f'''<section class="m-licht hell"><div class="rand" data-teil="Beschreibung">
  <div class="kopfzeile"><div>{c.h2("Beschreibung", "Die Leistung")}</div>
    {c.absaetze("Beschreibung")}</div>
  <ul>
    {teile}
  </ul>
</div></section>'''

def schnitt(c):
    """Querschnitt durch den Lack: vier Schichten, vier Kratzer, jeder reicht eine Schicht tiefer"""
    teile = "\n    ".join(f"<li><h3>{c.i(x)}</h3><p>{c.i(y)}</p></li>" for _, x, y in c.punkte("Beschreibung"))
    return f'''<section class="m-schnitt" data-teil="Beschreibung"><div class="rand">{c.h2("Beschreibung", "Die Leistung")}
    {c.absaetze("Beschreibung")}</div>
  <ol>
    {teile}
  </ol>
</section>'''

def lesetext(c):
    n, alt, lage = c.feld("bild"); return f'''<section class="m-lesen"><div class="rand">
  <div>{c.h2("Beschreibung", "Beschreibung")}</div>
  <figure><img loading="lazy" src="{c.foto(n, 1100)}" width="1100" height="1375" alt="{c.wort}, Beispielbild: {alt}" style="object-position:{lage}"><figcaption>Beispielbild</figcaption></figure>
  <div data-teil="Beschreibung">{c.absaetze("Beschreibung")}</div>
</div></section>'''

# --- Ablauf ---
def kante(c):
    """Die Oberkante des Abschnitts ist links rau und wird bis rechts glatt"""
    teile = "\n    ".join(f"<li><h3>{c.i(x)}</h3><p>{c.i(y)}</p></li>" for _, x, y in c.punkte("Ablauf"))
    return f'''<section class="m-rau"><div class="rand">
  {c.h2("Ablauf", "Ablauf")}
  <ol data-teil="Ablauf">
    {teile}
  </ol>
</div></section>'''

def schichtrad(c):
    """Ein Rad, vier Viertel: vorbereitet, Metallton, Farbe, Klarlack. Schritt 1 steht darüber"""
    ton = c.feld("start")[0]; teile = "\n    ".join(f"<li><h3>{c.i(x)}</h3><p>{c.i(y)}</p></li>" for _, x, y in c.punkte("Ablauf"))
    return f'''<section class="m-rad"><div class="rand">
  {c.h2("Ablauf", "Ablauf")}
  <figure><img loading="lazy" src="bilder/felge-schaden.webp" width="955" height="955" alt="Beispieldarstellung: Felge vor der Beschichtung"><img loading="lazy" src="bilder/felge-chrom.webp" width="955" height="955" alt="Beispieldarstellung: Metallton als Untergrund"><img loading="lazy" src="bilder/felge-{ton}.webp" width="955" height="955" alt="Beispieldarstellung: Farbe auf dem Metallton"><img loading="lazy" src="bilder/felge-{ton}.webp" width="955" height="955" alt="Beispieldarstellung: Farbe unter Klarlack"><figcaption>Beispieldarstellung</figcaption></figure>
  <ol data-teil="Ablauf">
    {teile}
  </ol>
</div></section>'''

def tiefe(c):
    """Die Schritte gehen in die Tiefe und wieder hoch, dahinter liegt das Foto wie in einer Kerbe"""
    n, alt, lage = c.feld("bild"); teile = "\n    ".join(f"<li><h3>{c.i(x)}</h3><p>{c.i(y)}</p></li>" for _, x, y in c.punkte("Ablauf"))
    return f'''<section class="m-tiefe"><div class="rand">{c.h2("Ablauf", "Ablauf")}</div>
  <div class="kerbe"><img loading="lazy" src="{c.foto(n, 1900)}" width="1900" height="1267" alt="{c.wort}, Beispielbild: {alt}" style="object-position:{lage}">
  <ol data-teil="Ablauf">
    {teile}
  </ol></div>
  <p class="rand hinweis">Beispielbild</p>
</section>'''

def pendel(c):
    """Zwei Seiten: links der Ort, rechts die Werkstatt. Jeder Schritt steht dort, wo er passiert"""
    teile = "\n    ".join(f'<li{" class=ort" if c.ort in w else ""}><b>{w}</b><h3>{c.i(x)}</h3><p>{c.i(y)}</p></li>'.replace("class=ort", 'class="ort"') for w, x, y in c.punkte("Ablauf"))
    return f'''<section class="m-pendel hell"><div class="rand">
  {c.h2("Ablauf", "Ablauf")}
  <p class="ufer" aria-hidden="true"><b>{c.ort}</b><b>Oppau</b></p>
  <ol data-teil="Ablauf">
    {teile}
  </ol>
</div></section>'''

# --- Vorteile ---
def regler(c):
    return f'''<section class="m-regler"><div class="rand">
  {c.schieber(c.s["regler"])}
  <div data-teil="Vorteile">{c.h2("Vorteile", "Vorteile")}
    {c.absaetze("Vorteile")}</div>
</div></section>'''

def geteilt(c):
    n, alt, lage = c.feld("bild"); return f'''<section class="m-geteilt"><figure><img loading="lazy" src="{c.foto(n, 1100)}" width="1100" height="1650" alt="{c.wort}, Beispielbild: {alt}" style="object-position:{lage}"><figcaption>Beispielbild</figcaption></figure>
  <div data-teil="Vorteile">{c.h2("Vorteile", "Vorteile")}
    {c.absaetze("Vorteile")}</div>
</section>'''

def versetzt(c):
    n, alt, lage = c.feld("breit"); return f'''<section class="m-versetzt"><div class="rand">
  <img loading="lazy" src="{c.foto(n, 1700)}" width="1700" height="960" alt="{c.wort}, Beispielbild: {alt}" style="object-position:{lage}">
  <div data-teil="Vorteile">{c.h2("Vorteile", "Vorteile")}
    {c.absaetze("Vorteile")}</div>
</div></section>'''

# --- Kosten ---
def mass(c):
    skala = "".join(f"<li>{k}</li>" for k in range(0, 21)); return f'''<section class="m-mass"><ol aria-hidden="true">{skala}</ol><div class="rand" data-teil="Kosten">
  <div>{c.h2("Kosten", "Kosten und Preise")}</div>
  <div>{c.absaetze("Kosten")}
    {c.fotoknopf}</div>
</div></section>'''

def kosten_fotos(c):
    return f'''<section class="preis hell m-gedreht"><div class="rand">
  {c.zweifotos.replace("Diese zwei Fotos reichen", "Diese Fotos helfen").replace("Die Stelle aus der Nähe", "Die Stelle schräg aus der Nähe")}
  <div data-teil="Kosten">{c.h2("Kosten", "Kosten und Preise")}
    {c.absaetze("Kosten")}</div>
</div></section>'''

def farbkosten(c):
    """Kosten auf der Farbe, daneben die Werkstatt auf Schwarz"""
    return f'''<section class="m-felder {c.feld("start")[0]}">
  <div data-teil="Kosten">{c.h2("Kosten", "Kosten und Preise")}
    {c.absaetze("Kosten")}
    {c.fotoknopf}</div>
  <div data-teil="Warum">{c.h2("Warum", "Warum HC-Autokosmetik?")}
    {c.absaetze("Warum")}</div>
</section>'''

def nutzen_kosten(c):
    return f'''<section class="m-stapel"><div class="rand">
  <div data-teil="Vorteile">{c.h2("Vorteile", "Vorteile")}
    <div>{c.absaetze("Vorteile")}</div></div>
  <div data-teil="Kosten">{c.h2("Kosten", "Kosten und Preise")}
    <div>{c.absaetze("Kosten")}
    {c.fotoknopf}</div></div>
</div></section>'''

# --- Warum und Einzugsgebiet ---
def doppel(c):
    return f'''<section class="m-doppel"><div class="rand">
  <div data-teil="Warum">{c.h2("Warum", "Warum HC-Autokosmetik?")}
    {c.absaetze("Warum")}</div>
  <div data-teil="Einzugsgebiet">{c.h2("Einzugsgebiet", "Einzugsgebiet")}
    {c.absaetze("Einzugsgebiet")}</div>
</div></section>'''

def warum(c):
    return f'''<section class="m-warum"><div class="rand">
  <div>{c.h2("Warum", "Warum HC-Autokosmetik?")}</div>
  <div data-teil="Warum">{c.absaetze("Warum")}</div>
</div></section>'''

def zeile(c):
    return f'''<section class="m-zeile"><div class="rand" data-teil="Einzugsgebiet">{c.h2("Einzugsgebiet", "Einzugsgebiet")}
    {c.absaetze("Einzugsgebiet")}</div></section>'''

def gebiet_karte(c):
    return f'''<section class="m-karte"><div class="rand">
  {c.karte([c.ort] if c.ort else None)}
  <div data-teil="Einzugsgebiet">{c.h2("Einzugsgebiet", "Ihr Weg zu uns" if c.ort else "Einzugsgebiet")}
    {c.absaetze("Einzugsgebiet")}{f"""
    <p class="knoepfe"><a class="knopf gross linie" href="{RIND.format(c.ort.replace(" ", "+"))}" target="_blank" rel="noopener">Route ab {c.ort} öffnen</a></p>""" if c.ort else ""}</div>
</div></section>'''

def ortsliste(c):
    return f'''<section class="m-liste hell" data-punkt="Alle Leistungen"><div class="rand">
  <p class="dach">Übersicht</p><h2>Alle Leistungen für <em>{c.ort}</em></h2>
  <div>{{{{ORTSLISTE:{c.ort}}}}}</div>
</div></section>'''

# --- Fragen ---
def _fragen(c, art):
    return f'<section class="fragen hell {art}"><div class="rand">\n  <div class="titel">{c.h2("Fragen", "Fragen")}</div>\n  <div data-teil="Fragen">\n    {c.fragen}\n  </div>\n</div></section>'
fragen_spalte = lambda c: _fragen(c, "m-seitlich")
fragen_zwei = lambda c: _fragen(c, "m-zwei")
fragen_linien = lambda c: _fragen(c, "m-linien")
fragen_karten = lambda c: _fragen(c, "m-karten")

def baue(c):
    return "\n\n".join(globals()[name](c) for name in c.s["aufbau"].split())

def pruefe(seiten):
    folgen = [s["aufbau"] for s in seiten.values() if "aufbau" in s]; assert len(folgen) == len(set(folgen)), "zwei Seiten mit demselben Aufbau"
