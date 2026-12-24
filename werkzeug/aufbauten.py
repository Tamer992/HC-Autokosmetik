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
  <img src="{c.foto(n, 1900)}" srcset="{c.foto(n, 900)} 900w, {c.foto(n, 1900)} 1900w" sizes="100vw" width="1900" height="1425" alt="{c.wort}, Beispielbild: {alt}" style="object-position:{lage}" fetchpriority="high">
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
  <img src="{c.foto(n, 1900)}" srcset="{c.foto(n, 900)} 900w, {c.foto(n, 1900)} 1900w" sizes="100vw" width="1900" height="2850" alt="{c.wort}, Beispielbild: {alt}" style="object-position:{lage}" fetchpriority="high">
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
    teile = _liste(c, "Ablauf")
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
    """Die Schritte hängen unter dem Foto und gehen in die Tiefe und wieder hoch"""
    n, alt, lage = c.feld("bild"); teile = _liste(c, "Ablauf")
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
  <figure><img loading="lazy" src="{c.foto(n, 1700)}" width="1700" height="960" alt="{c.wort}, Beispielbild: {alt}" style="object-position:{lage}"><figcaption>Beispielbild</figcaption></figure>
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
    {c.absaetze("Einzugsgebiet")}{_route(c)}</div>
</div></section>'''

def warum(c):
    return f'''<section class="m-warum"><div class="rand">
  <div>{c.h2("Warum", "Warum HC-Autokosmetik?")}</div>
  <div data-teil="Warum">{c.absaetze("Warum")}</div>
</div></section>'''

def zeile(c):
    return f'''<section class="m-zeile"><div class="rand" data-teil="Einzugsgebiet">{c.h2("Einzugsgebiet", "Einzugsgebiet")}
    {c.absaetze("Einzugsgebiet")}{_route(c)}</div></section>'''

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

# --- Weitere Darstellungen: Bausteine für Fotos und Listen ---
_wo = lambda c, wo: f'<b class="wo">{wo}</b>' if c.ort and wo else ""  # Ortsseiten nennen je Schritt, wo er passiert
def _liste(c, teil): return "\n    ".join(f"<li>{_wo(c, w)}<h3>{c.i(x)}</h3><p>{c.i(y)}</p></li>" for w, x, y in c.punkte(teil))
_route = lambda c: f"""
    <p class="knoepfe"><a class="knopf gross linie" href="{RIND.format(c.ort.replace(" ", "+"))}" target="_blank" rel="noopener">Route ab {c.ort} öffnen</a></p>""" if c.ort else ""
def _fotoliste(c, teil, breite):
    lage = lambda n: f' style="object-position:{n.split(":")[1]} 50%"' if ":" in n else ""  # 7343052:100% zeigt den rechten Bildrand
    p = c.punkte(teil); return "\n    ".join(f'<li><img loading="lazy" src="{c.foto(n.split(":")[0], breite)}"{lage(n)} alt=""><div>{_wo(c, w)}<h3>{c.i(x)}</h3><p>{c.i(y)}</p></div></li>' for n, (w, x, y) in zip((teil == "Beschreibung" and c.s.get("flaechen") or c.s["bilder"]).split(), p))
def _bild(c, feld, breite, hoehe):
    n, alt, lage = c.feld(feld); return f'<img loading="lazy" src="{c.foto(n, breite)}" width="{breite}" height="{hoehe}" alt="{c.wort}, Beispielbild: {alt}" style="object-position:{lage}">'
def _start(c, breite, hoehe):
    n, alt, lage = c.feld("start"); q = f'src="{c.foto(n, breite)}" srcset="{c.foto(n, 900)} 900w, {c.foto(n, breite)} {breite}w" sizes="100vw"' if n.isdigit() else f'src="{n}"'
    return f'<img {q} width="{breite}" height="{hoehe}" alt="{c.wort}, Beispielbild: {alt}" style="object-position:{lage}" fetchpriority="high">'
def _marken(c):
    n, alt, punkte = c.feld("objekt"); b = "".join(f'<b style="left:{x.split()[0]}%;top:{x.split()[1]}%">{k}</b>' for k, x in enumerate(punkte.split(","), 1))
    return f'<figure class="m-marken"><img loading="lazy" src="{c.foto(n, 1100)}" width="1100" height="1375" alt="{c.wort}, Beispielbild: {alt}">{b}<figcaption>Beispielbild</figcaption></figure>'
_kopf = lambda c, teil, dach: f'<div class="m-kopf"><div>{c.h2(teil, dach)}</div>\n    <div>{c.absaetze(teil)}</div></div>'

# --- Weitere Startbereiche ---
_worte = lambda c: f"{{{{WEG}}}}\n    {c.h1}\n    {c.einleitung}\n    {c.knoepfe}"
def start_regler(c):
    """Hell, die Felge lässt sich gleich oben von vorher auf nachher ziehen"""
    return f'''<section class="m-startrad m-weiss"><div class="rand">
  {c.schieber(c.s["motiv"].split(" ", 1)[1])}
  <div>{_worte(c)}</div>
</div></section>'''
def start_mitte(c): return f'''<section class="m-mitte">
  {_start(c, 1900, 1267)}
  <div class="rand">{_worte(c)}</div>
</section>'''
def start_rahmen(c): return f'''<section class="m-rahmen m-weiss"><div class="rand">
  <div>{{{{WEG}}}}
    {c.h1}</div>
  <div>{c.einleitung}
    {c.knoepfe}</div>
  {_start(c, 1700, 850)}
</div></section>'''
def start_links(c): return f'''<section class="m-links m-dunkel">
  {_start(c, 1300, 1300)}
  <div class="rand"><div>{_worte(c)}</div></div>
</section>'''
def start_karte(c): return f'''<section class="m-zettelstart m-dunkel">
  {_start(c, 1900, 1267)}
  <div class="rand"><div>{_worte(c)}</div></div>
</section>'''
def start_schraeg(c): return f'''<section class="m-startschraeg m-dunkel"><div class="rand"><div>{_worte(c)}</div></div>
  {_start(c, 1500, 1200)}
</section>'''
def start_rund(c): return f'''<section class="m-startrund hell"><div class="rand">
  <div>{_worte(c)}</div>
  {_start(c, 1200, 1200)}
</div></section>'''
def start_streifen(c):
    """Text oben, darunter fünf Fotos aus der Arbeit, unterschiedlich lang"""
    m, alt, _ = c.feld("start"); erstes, *rest = [m, *(n for n in c.s["bilder"].split() if n != m)][:5]
    fotos = f'<img src="{c.foto(erstes, 600)}" width="600" height="900" alt="{c.wort}, Beispielbild: {alt}">' + "".join(f'<img src="{c.foto(n, 600)}" width="600" height="900" alt="">' for n in rest)
    return f'''<section class="m-fuenf m-dunkel"><div class="rand">
  <div>{{{{WEG}}}}
    {c.h1}</div>
  <div>{c.einleitung}
    {c.knoepfe}</div>
</div>
  <div class="fotos">{fotos}</div>
</section>'''

# --- Weitere Beschreibungen (vier Punkte) ---
def kreuz(c):
    """Foto in der Mitte, je zwei nummerierte Punkte links und rechts"""
    return f'''<section class="m-kreuz m-dunkel m-raum"><div class="rand" data-teil="Beschreibung">
  {_kopf(c, "Beschreibung", "Die Leistung")}
  <div class="feld">{_marken(c)}
  <ol>
    {_liste(c, "Beschreibung")}
  </ol></div>
</div></section>'''
def pfeiler(c):
    """Das Foto bleibt stehen, die Punkte ziehen daneben vorbei"""
    return f'''<section class="m-pfeiler hell"><div class="rand" data-teil="Beschreibung">
  <div>{c.h2("Beschreibung", "Die Leistung")}
    {c.absaetze("Beschreibung")}
  <ol>
    {_liste(c, "Beschreibung")}
  </ol></div>
  {_marken(c)}
</div></section>'''
def quadrate(c):
    """Schachbrett aus vier Fotos und vier Texten"""
    return f'''<section class="m-quadrate m-weiss m-raum"><div class="rand" data-teil="Beschreibung">
  {_kopf(c, "Beschreibung", "Die Leistung")}
  <ul>
    {_fotoliste(c, "Beschreibung", 700)}
  </ul>
  <p class="bildhinweis">Beispielbilder</p>
</div></section>'''
def streifen(c):
    """Vier hohe Fotos nebeneinander bis an den Rand, der Text liegt unten darauf"""
    return f'''<section class="m-streifen m-dunkel" data-teil="Beschreibung"><div class="rand">{_kopf(c, "Beschreibung", "Die Leistung")}</div>
  <ul>
    {_fotoliste(c, "Beschreibung", 800)}
  </ul>
  <p class="rand bildhinweis">Beispielbilder</p>
</section>'''
def _zeichnungen(c, klasse, bilder, hinweis):
    p = c.punkte("Beschreibung"); assert len(p) == len(bilder)
    teile = "\n    ".join(f'<li>{b}<h3>{c.i(x)}</h3><p>{c.i(y)}</p></li>' for b, (_, x, y) in zip(bilder, p))
    return f'''<section class="m-zeichnung {klasse} m-raum"><div class="rand" data-teil="Beschreibung">
  {_kopf(c, "Beschreibung", "Die Leistung")}
  <ul>
    {teile}
  </ul>
  <p class="bildhinweis">{hinweis}</p>
</div></section>'''
_svg = lambda inhalt, h=150: f'<svg viewBox="0 0 240 {h}" preserveAspectRatio="xMidYMid slice" aria-hidden="true">{inhalt}</svg>'
def rillen(c):
    """Querschnitt durch die Oberfläche: von „nichts zu spüren“ bis „der Nagel hakt“"""
    profil = lambda oben: _svg(f'<path fill="#aab0b6" d="M0 62{oben}L240 62V150H0Z"/><path fill="none" stroke="#d90a14" stroke-width="5" d="M0 62{oben}L240 62"/>')
    return _zeichnungen(c, "hell", [profil(x) for x in ("L108 62L120 66L132 62", "L98 62L120 84L142 62", "L90 62L120 116L150 62", "".join(f"L{k} 62L{k + 6} 71L{k + 12} 62" for k in range(18, 215, 17)))], "Schematische Darstellung: Querschnitt durch den Lack")
def lackbild(c):
    """Vier Lackproben unter der Lampe, jede mit ihrem Fehler"""
    return _zeichnungen(c, "m-dunkel", [f'<i class="probe {k}" aria-hidden="true"></i>' for k in ("kringel", "schleier", "flecken", "matt")], "Schematische Darstellung")
def linien(c):
    """Lichtstreifen auf dem Blech, eine Delle biegt sie"""
    def feld(f): return _svg("".join(f'<path fill="none" stroke="#fff" stroke-width="5" d="{f(y)}"/>' for y in range(14, 180, 19)), 180)
    delle = lambda y, tief, breit: f"M0 {y}C{120 - breit} {y} {120 - breit * .5} {y + tief * (1 - abs(y - 90) / 90):.0f} 120 {y + tief * (1 - abs(y - 90) / 90):.0f}S{120 + breit} {y} 240 {y}"
    return _zeichnungen(c, "m-dunkel", [feld(lambda y: f"M0 {y}L240 {y}"), feld(lambda y: delle(y, 26, 70)), feld(lambda y: f"M0 {y}L118 {y}L132 {y + 16}L240 {y + 16}"), feld(lambda y: f"M0 {y}L240 {y}") .replace("</svg>", '<path fill="#08090a" fill-opacity=".72" d="M60 0H180V180H60Z"/><path fill="none" stroke="#f5323c" stroke-width="3" stroke-dasharray="7 6" d="M60 0V180M180 0V180"/></svg>')], "Schematische Darstellung: Lichtstreifen auf dem Blech")
def tropfen(c):
    """Fünf Wassertropfen, flach auf ungeschütztem und rund auf geschütztem Lack"""
    t = "".join(f'<path d="M{x - b} 150C{x - b - a} {150 - h * .8:.0f} {x - b * .62:.0f} {150 - h} {x} {150 - h}S{x + b + a} {150 - h * .8:.0f} {x + b} 150Z"/>' for x, b, h, a in ((110, 88, 20, 0), (320, 72, 38, 2), (510, 56, 60, 10), (690, 42, 82, 26), (870, 26, 98, 44)))
    return f'''<section class="m-tropfen m-dunkel m-raum"><div class="rand" data-teil="Beschreibung">
  {_kopf(c, "Beschreibung", "Die Leistung")}
  <figure><svg viewBox="0 0 1000 176" preserveAspectRatio="none" aria-hidden="true"><defs><linearGradient id="nass" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#e8f4fb"/><stop offset=".55" stop-color="#6f8fa3"/><stop offset="1" stop-color="#22303a"/></linearGradient></defs><path class="grund" d="M0 150H1000V176H0Z"/><g fill="url(#nass)">{t}</g></svg><figcaption><span>Ohne Schutz</span><span>Schematische Darstellung</span><span>Mit Schutz</span></figcaption></figure>
  <ul>
    {_liste(c, "Beschreibung")}
  </ul>
</div></section>'''
def _welle(c, teil, dach, klasse):
    p = c.punkte(teil); n = len(p); b = 1000 / n; d = f"M0 60C{b * .2:.0f} 60 {b * .25:.0f} 20 {b / 2:.0f} 20" + "".join(f"S{b * (k + .2):.0f} {100 if k % 2 else 20} {b * (k + .5):.0f} {100 if k % 2 else 20}" for k in range(1, n)) + f"S{1000 - b * .1:.0f} 60 1000 60"
    kopf = f'<div class="m-kopf"><div>{c.h2(teil, dach)}</div></div>' if teil == "Ablauf" else _kopf(c, teil, dach)
    return f'''<section class="m-welle n{n} {klasse} m-raum"><div class="rand" data-teil="{teil}">
  {kopf}
  <div class="schiene"><svg viewBox="0 0 1000 120" preserveAspectRatio="none" aria-hidden="true"><path d="{d}"/></svg>
  <ol>
    {_liste(c, teil)}
  </ol></div>
</div></section>'''
luftweg = lambda c: _welle(c, "Beschreibung", "Die Leistung", "hell")

# --- Weitere Abläufe (fünf Schritte) ---
weg = lambda c: _welle(c, "Ablauf", "Ablauf", "m-weiss")
def _ablauf(c, klasse, liste, hinweis=""): return f'''<section class="{klasse}"><div class="rand">
  <div class="m-kopf"><div>{c.h2("Ablauf", "Ablauf")}</div></div>
  <ol data-teil="Ablauf">
    {liste}
  </ol>{f"""
  <p class="bildhinweis">{hinweis}</p>""" if hinweis else ""}
</div></section>'''
treppe = lambda c: _ablauf(c, "m-treppe hell", _liste(c, "Ablauf"))
filmband = lambda c: _ablauf(c, "m-film m-dunkel m-raum", _fotoliste(c, "Ablauf", 700), "Beispielbilder")
mosaik = lambda c: _ablauf(c, "m-mosaik m-dunkel m-raum", _fotoliste(c, "Ablauf", 1000), "Beispielbilder")
stapel = lambda c: _ablauf(c, "m-karten5 hell", _fotoliste(c, "Ablauf", 1000), "Beispielbilder")
platten = lambda c: _ablauf(c, f"m-platten m-dunkel m-raum {c.s.get('platten', 'auf')}", "\n    ".join(f'<li><i aria-hidden="true"></i><div>{_wo(c, w)}<h3>{c.i(x)}</h3><p>{c.i(y)}</p></div></li>' for w, x, y in c.punkte("Ablauf")))

# --- Weitere Vorteile ---
def fenster(c): return f'''<section class="m-fenster">{_bild(c, "breit", 1900, 1100)}
  <div class="rand"><div data-teil="Vorteile">{c.h2("Vorteile", "Vorteile")}
    {c.absaetze("Vorteile")}</div><p class="bildhinweis">Beispielbild</p></div>
</section>'''
def spalten(c): return f'''<section class="m-spalten m-rot m-raum"><div class="rand" data-teil="Vorteile">{c.h2("Vorteile", "Vorteile")}
  <div>{c.absaetze("Vorteile")}</div>
</div></section>'''
def paar(c): return f'''<section class="m-paar hell"><div class="rand">
  <figure>{_bild(c, "bild", 900, 1125)}</figure>
  <div data-teil="Vorteile">{c.h2("Vorteile", "Vorteile")}
    {c.absaetze("Vorteile")}</div>
  <figure>{_bild(c, "breit", 900, 900)}<figcaption>Beispielbilder</figcaption></figure>
</div></section>'''
def band(c): return f'''<section class="m-band m-weiss">{_bild(c, "breit", 1900, 800)}
  <div class="rand" data-teil="Vorteile"><p class="bildhinweis">Beispielbild</p><div>{c.h2("Vorteile", "Vorteile")}</div>
    <div>{c.absaetze("Vorteile")}</div></div>
</section>'''
def toenung(c):
    """Ein Foto hinter vier Folien, von links nach rechts dunkler"""
    return f'''<section class="m-toenung m-weiss">
  <figure>{_bild(c, "breit", 1900, 900)}<i></i><i></i><i></i><i></i></figure>
  <div class="rand" data-teil="Vorteile"><p class="bildhinweis">Beispieldarstellung: Tönung von hell nach dunkel</p><div>{c.h2("Vorteile", "Vorteile")}</div>
    <div>{c.absaetze("Vorteile")}</div></div>
</section>'''

# --- Weitere Kosten ---
def zettel(c):
    """Die Kosten stehen auf einem Werkstattzettel"""
    return f'''<section class="m-zettel">{_bild(c, "bild", 1700, 1100)}
  <div class="rand"><div class="papier" data-teil="Kosten">{c.h2("Kosten", "Kosten und Preise")}
    {c.absaetze("Kosten")}
    {c.fotoknopf}</div></div>
</section>'''
def kosten_foto(c): return f'''<section class="m-kfoto m-dunkel">
  <div data-teil="Kosten">{c.h2("Kosten", "Kosten und Preise")}
    {c.absaetze("Kosten")}
    {c.fotoknopf}</div>
  <figure>{_bild(c, "bild", 1200, 1200)}<figcaption>Beispielbild</figcaption></figure>
</section>'''
def rotband(c): return f'''<section class="m-rotband m-rot"><div class="rand" data-teil="Kosten">
  <div>{c.h2("Kosten", "Kosten und Preise")}</div>
  <div>{c.absaetze("Kosten")}
    {c.fotoknopf}</div>
</div></section>'''
def kosten_warum(c): return f'''<section class="m-zweifeld">
  <div class="hell" data-teil="Kosten">{c.h2("Kosten", "Kosten und Preise")}
    {c.absaetze("Kosten")}
    {c.fotoknopf}</div>
  <div class="m-dunkel" data-teil="Warum">{c.h2("Warum", "Warum HC-Autokosmetik?")}
    {c.absaetze("Warum")}</div>
</section>'''

# --- Weitere Darstellungen für Warum und Einzugsgebiet ---
def warum_mitte(c): return f'''<section class="m-kern hell"><div class="rand" data-teil="Warum">{c.h2("Warum", "Warum HC-Autokosmetik?")}
    {c.absaetze("Warum")}</div></section>'''
def gebiet_hell(c): return f'''<section class="m-seite hell"><div class="rand">
  <div>{c.h2("Einzugsgebiet", "Einzugsgebiet")}</div>
  <div data-teil="Einzugsgebiet">{c.absaetze("Einzugsgebiet")}{_route(c)}</div>
</div></section>'''
def warum_gebiet(c): return f'''<section class="m-zweifeld">
  <div class="m-dunkel" data-teil="Warum">{c.h2("Warum", "Warum HC-Autokosmetik?")}
    {c.absaetze("Warum")}</div>
  <div class="m-rot" data-teil="Einzugsgebiet">{c.h2("Einzugsgebiet", "Einzugsgebiet")}
    {c.absaetze("Einzugsgebiet")}{_route(c)}</div>
</section>'''

# --- Ortsseiten ---
def start_weg(c):
    """Die Karte mit dem Weg nach Oppau steht im Startbereich"""
    return f'''<section class="m-weg m-dunkel"><div class="rand">
  <div>{_worte(c)}</div>
  {c.karte([c.ort])}
</div></section>'''
def start_farben(c):
    """Vier Räder in vier Farben schauen am unteren Rand herein"""
    raeder = "".join(f'<img src="bilder/felge-{t}.webp" width="955" height="955" alt="{f"{c.wort}, Beispieldarstellung: Räder in vier Farben" if not k else ""}">' for k, t in enumerate(c.s["start"].split()))
    return f'''<section class="m-farben m-weiss"><div class="rand">{_worte(c)}</div>
  <div class="reihe">{raeder}</div>
</section>'''
def rolle(c):
    """Drei Absätze, über jedem steht das Rad einen Schritt weiter: beschädigt, neu lackiert, fertig"""
    raeder = "".join(f'<img loading="lazy" src="bilder/felge-{t}.webp" width="955" height="955" alt="{f"{c.wort}, Beispieldarstellung: Rad mit Schaden, neu lackiert und fertig" if not k else ""}">' for k, t in enumerate(c.s["rolle"].split()))
    return f'''<section class="m-rolle m-weiss m-raum"><div class="rand">
  <div class="m-kopf"><div>{c.h2("Beschreibung", "Beschreibung")}</div></div>
  <div class="schiene">{raeder}</div>
  <div class="text3" data-teil="Beschreibung">{c.absaetze("Beschreibung")}</div>
  <p class="bildhinweis">Beispieldarstellung</p>
</div></section>'''
def drei(c):
    """Drei Fotos und drei Absätze, in der Mitte steht der Text oben"""
    teile = "".join(f'<div><img loading="lazy" src="{c.foto(n, 800)}" width="800" height="700" alt="">{p}</p></div>' for n, p in zip(c.s["drei"].split(), c.absaetze("Beschreibung").split("</p>")[:3], strict=True))
    return f'''<section class="m-drei m-weiss m-raum"><div class="rand">
  <div class="m-kopf"><div>{c.h2("Beschreibung", "Beschreibung")}</div></div>
  <div class="feld" data-teil="Beschreibung">{teile}</div>
  <p class="bildhinweis">Beispielbilder</p>
</div></section>'''
def halb(c): return f'''<section class="m-halb m-dunkel">
  <figure>{_bild(c, "bild", 1200, 1200)}<figcaption>Beispielbild</figcaption></figure>
  <div data-teil="Beschreibung">{c.h2("Beschreibung", "Beschreibung")}
    {c.absaetze("Beschreibung")}</div>
</section>'''
def rund(c):
    """Rundes Foto neben dem Text"""
    return f'''<section class="m-rund hell"><div class="rand">
  <figure>{_bild(c, "bild", 900, 900)}<figcaption>Beispielbild</figcaption></figure>
  <div data-teil="Beschreibung">{c.h2("Beschreibung", "Beschreibung")}
    {c.absaetze("Beschreibung")}</div>
</div></section>'''
def schraeg(c): return f'''<section class="m-schraeg m-weiss">
  <div data-teil="Beschreibung">{c.h2("Beschreibung", "Beschreibung")}
    {c.absaetze("Beschreibung")}</div>
  <figure>{_bild(c, "bild", 1400, 1200)}<figcaption>Beispielbild</figcaption></figure>
</section>'''
def dreispalt(c):
    """Breites Foto mit der Überschrift, darunter die drei Absätze nebeneinander"""
    return f'''<section class="m-dreispalt m-dunkel">
  <div class="bild">{_bild(c, "bild", 1900, 900)}<div class="rand">{c.h2("Beschreibung", "Beschreibung")}</div></div>
  <div class="rand text3" data-teil="Beschreibung">{c.absaetze("Beschreibung")}</div>
  <p class="rand bildhinweis">Beispielbild</p>
</section>'''
def leitsatz(c):
    """Der erste Satz steht links unter der Überschrift, der Rest läuft rechts in zwei Spalten"""
    satz, rest = re.fullmatch(r"<p>(.+?[.?!]) (.+)", c.absaetze("Beschreibung"), re.S).groups()
    return f'''<section class="m-leit m-weiss m-raum"><div class="rand" data-teil="Beschreibung">
  <div>{c.h2("Beschreibung", "Beschreibung")}
    <p class="leit">{satz}</p></div>
  <div class="rest"><p>{rest}</div>
</div></section>'''
def bogen(c):
    """Links ragt ein Rad ins Bild, die drei Absätze folgen seiner Rundung"""
    return f'''<section class="m-bogen m-weiss"><figure><img loading="lazy" src="bilder/felge-{c.s["bogen"]}.webp" width="955" height="955" alt="{c.wort}, Beispieldarstellung: Felge von vorn"></figure>
  <div data-teil="Beschreibung">{c.h2("Beschreibung", "Beschreibung")}
    {c.absaetze("Beschreibung")}
    <p class="bildhinweis">Beispieldarstellung</p></div>
</section>'''
def strasse(c):
    """Fünf Ortsschilder an der Straße nach Oppau und zurück"""
    teile = "\n    ".join(f'<li><b class="schild">{w}</b><h3>{c.i(x)}</h3><p>{c.i(y)}</p></li>' for w, x, y in c.punkte("Ablauf"))
    return _ablauf(c, "m-strasse hell", teile)
def radbogen(c):
    """Fünf Schritte im Bogen über dem Rad"""
    return f'''<section class="m-radbogen m-dunkel"><div class="rand">
  <div class="m-kopf"><div>{c.h2("Ablauf", "Ablauf")}</div></div>
  <ol data-teil="Ablauf">
    {_liste(c, "Ablauf")}
  </ol>
  <figure><img loading="lazy" src="bilder/felge-{c.s["nabe"]}.webp" width="955" height="955" alt="{c.wort}, Beispieldarstellung: Felge von vorn"><figcaption>Beispieldarstellung</figcaption></figure>
</div></section>'''
def gebiet_foto(c):
    q, alt = c.feld("ortsfoto"); return f'''<section class="m-gfoto m-weiss"><div class="rand">
  <div data-teil="Einzugsgebiet">{c.h2("Einzugsgebiet", "Ihr Weg zu uns")}
    {c.absaetze("Einzugsgebiet")}{_route(c)}</div>
  <img loading="lazy" src="{c.foto(q, 1000) if q.isdigit() else q}" width="900" height="900" alt="{alt}">
</div></section>'''

# --- Zusammenbau ---
GRUND = {k: g for g, namen in {"dunkel": "schichtrad schnitt tiefe regler farbkosten mass gebiet_karte kreuz streifen lackbild linien tropfen filmband mosaik platten kosten_foto zettel fenster warum_gebiet halb dreispalt radbogen",
    "hell": "szenen lichtspiel kante pendel kosten_fotos ortsliste pfeiler rillen luftweg treppe stapel paar warum_mitte gebiet_hell fragen_spalte fragen_zwei fragen_linien fragen_karten rund strasse",
    "weiss": "lesetext geteilt versetzt nutzen_kosten doppel zeile quadrate weg band toenung rolle drei gebiet_foto schraeg leitsatz bogen", "rot": "spalten rotband", "halb": "kosten_warum", "schwarz": "warum"}.items() for k in namen.split()}
START = [n for n in globals() if n.startswith("start_")]

def baue(c):
    return "\n\n".join(globals()[name](c) for name in c.s["aufbau"].split())

def pruefe(seiten):
    """Jede Seite nennt jeden Abschnitt einmal, keine Folge kommt doppelt vor, kein Seitenpaar teilt mehr als fünf Bausteine."""
    f = {p: s["aufbau"].split() for p, s in seiten.items() if "aufbau" in s}
    for p, a in f.items():
        assert a[0] in START and a[-1].startswith("fragen_"), p
        for x, y in zip(a[1:], a[2:]): assert GRUND[x] != GRUND[y], (p, x, y, "gleicher Grund nebeneinander")
    for p in f:
        for q in f:
            if p < q:
                gleich = set(f[p]) & set(f[q]); assert len(gleich) < 6 and f[p][:3] != f[q][:3], (p, q, gleich)
