"""Liest texte/*.txt und setzt daraus Leistungs- und Ortsseiten zusammen. Format: siehe texte/FORMAT.md"""
import html, pathlib, re
from types import SimpleNamespace
import aufbauten
T = pathlib.Path(__file__).parent / "texte"
WHATSAPP = "https://wa.me/4917664605068"
foto = lambda n, b: f"https://images.pexels.com/photos/{n}/pexels-photo-{n}.jpeg?auto=compress&cs=tinysrgb&w={b}" if str(n).isdigit() else f"bilder/{n}{'-900' if b <= 900 and pathlib.Path(__file__).parents[1].joinpath(f'bilder/{n}-900.webp').exists() else ''}.webp"  # Zahl: Pexels, Name: eigenes Bild, bis 900 px die kleine Fassung

def lies():
    seiten = {}
    for datei in sorted(T.glob("*.txt")):
        for block in re.split(r"^=== ", datei.read_text(encoding="utf8"), flags=re.M)[1:]:
            kopf, *teile = re.split(r"^## ", block, flags=re.M); erste, *zeilen = kopf.strip().splitlines()
            pfad, name = [x.strip() for x in erste.split("|")]; assert pfad not in seiten, pfad
            s = {"name": name, "datei": datei.name, **dict(z.split(" ", 1) for z in zeilen if z.strip())}; s["teile"] = {}
            for x in teile:
                k, _, text = x.partition("\n"); titel, *rest = [y.strip() for y in k.split("|")]
                s["teile"][titel] = (rest, [z.strip() for z in text.strip().splitlines() if z.strip()])
            seiten[pfad] = s
    return seiten

def inline(x, ziel):
    x = re.sub(r"\*(.+?)\*", r"<em>\1</em>", html.escape(x, quote=False))
    return re.sub(r"\[\[(.+?)(?:\|(.+?))?\]\]", lambda m: f"<a {ziel(m[1])}>{m[2] or m[1]}</a>", x)

# Lage der Orte (Breite, Länge) und grober Lauf von Rhein und Neckar für die schematische Karte, 10 Einheiten = 1 km
LAGE = {"Oppau": (49.520, 8.405), "Ludwigshafen": (49.477, 8.440), "Mannheim": (49.488, 8.475), "Frankenthal": (49.534, 8.350), "Mutterstadt": (49.441, 8.356), "Speyer": (49.318, 8.431), "Worms": (49.632, 8.359), "Viernheim": (49.540, 8.578), "Bad Dürkheim": (49.462, 8.172), "Heidelberg": (49.409, 8.694), "Grünstadt": (49.563, 8.163), "Maxdorf": (49.487, 8.291)}
RHEIN = [(49.24, 8.43), (49.29, 8.475), (49.325, 8.452), (49.355, 8.492), (49.39, 8.478), (49.43, 8.502), (49.452, 8.468), (49.482, 8.457), (49.502, 8.437), (49.525, 8.427), (49.55, 8.414), (49.585, 8.392), (49.632, 8.38), (49.67, 8.362), (49.72, 8.36)]
NECKAR = [(49.405, 8.79), (49.413, 8.69), (49.432, 8.635), (49.468, 8.60), (49.478, 8.55), (49.494, 8.482), (49.512, 8.437)]
XY = lambda p: ((p[1] - 8.09) * 723, (49.69 - p[0]) * 1112)
def linie(punkte):
    p = [XY(x) for x in punkte]; d = f"M{p[0][0]:.0f} {p[0][1]:.0f}"
    for a, b in zip(p[1:-1], p[2:]): d += f"Q{a[0]:.0f} {a[1]:.0f} {(a[0] + b[0]) / 2:.0f} {(a[1] + b[1]) / 2:.0f}"
    return d + f"L{p[-1][0]:.0f} {p[-1][1]:.0f}"
def karte(orte, alle=False):
    o = XY(LAGE["Oppau"]); wege = ""
    for n in orte:
        x, y = XY(LAGE[n]); mx, my = (x + o[0]) / 2, (y + o[1]) / 2
        wege += f'<path class="route" pathLength="100" d="M{x:.0f} {y:.0f}Q{mx + (o[1] - y) * .16:.0f} {my + (x - o[0]) * .16:.0f} {o[0]:.0f} {o[1]:.0f}"/>'
    namen = "".join(f'<li class="{"oppau" if n == "Oppau" else "da" if n in orte and not alle else ""}{" links" if n in ("Ludwigshafen", "Mutterstadt", "Frankenthal", "Worms") else ""}{" unten" if n in ("Grünstadt", "Bad Dürkheim", "Heidelberg", "Ludwigshafen", "Mutterstadt") else ""}{" oben" if n == "Grünstadt" else ""}{" eng" if n in ("Ludwigshafen", "Mutterstadt", "Frankenthal", "Maxdorf") else ""}" style="left:{XY(p)[0] / 4.9:.1f}%;top:{XY(p)[1] / 4.5:.1f}%"><span>{n + ("<small>Nordring 48</small>" if n == "Oppau" else "")}</span></li>' for n, p in LAGE.items())
    text = "Schematische Karte: " + ("elf Orte rund um die Werkstatt in Oppau" if alle else f"{orte[0]} und die Werkstatt in Oppau")
    return f'<figure class="karte{" alle" if alle else ""}"><div><svg viewBox="0 0 490 450" aria-hidden="true"><path class="fluss neckar" d="{linie(NECKAR)}"/><path class="fluss" d="{linie(RHEIN)}"/>{wege}</svg><ul aria-hidden="true">{namen}</ul></div><figcaption>{text}</figcaption></figure>'

def schieber(angabe):
    vor, nach, *lage = angabe.split(); stil = f' style="--x:{lage[0]}%;--y:{lage[1]}%;--gross:{lage[2]}"' if lage else ""
    return f'''<div class="schieber{" nah" if lage else ""}"{stil}><div class="scheibe"><div class="teil"><img src="bilder/wahl-{vor}.webp" width="955" height="955" alt="Beispieldarstellung: Felge vorher"></div><div class="teil nachher"><img src="bilder/wahl-{nach}.webp" width="955" height="955" alt="Beispieldarstellung: dieselbe Felge nachher"></div></div>
    <i aria-hidden="true"></i><input type="range" min="0" max="100" value="50" aria-label="Vorher und nachher vergleichen"><p aria-hidden="true"><span>Vorher</span><small>Beispieldarstellung</small><span>Nachher</span></p></div>'''

ORTSFOTO = {"Speyer": (38696264, "Dom zu Speyer von der Chorseite"), "Heidelberg": (37726347, "Heidelberger Schloss und Alte Brücke über dem Neckar"), "Bad Dürkheim": (37519371, "Blick über die Dächer von Bad Dürkheim")}
def baue(s, nr, ziel, bereich, knopf):
    """Inhalt einer Leistungs- oder Ortsseite. knopf = WhatsApp-Zeichen"""
    t = s["teile"]; i = lambda x: inline(x, ziel)
    def h2(teil, dach): r = t[teil][0]; return f'<p class="dach">{r[1] if len(r) > 1 else dach}</p><h2>{i(r[0])}</h2>'
    def absaetze(teil): return "\n    ".join(f"<p>{i(z)}</p>" for z in t[teil][1] if z[0] not in "+?")
    def punkte(teil): return [re.fullmatch(r"\+ (?:\((.+?)\) )?(.+?): (.+)", z).groups() for z in t[teil][1] if z[0] == "+"]
    ort = s.get("ort")
    def bild(feld, breite, klasse=""):
        n, alt, *mehr = [x.strip() for x in s[feld].split("|")]; lage = f' style="object-position:{mehr[0]}"' if mehr and "," not in mehr[0] else ""
        if feld == "objekt": alt = f"{s['worte'].split(', ')[0]}, Beispielbild: {alt}"
        return f'<img{klasse} loading="lazy" src="{foto(n, breite)}" width="{breite}" height="{breite * 5 // 4}" alt="{alt}"{lage}>'
    text = f'''<div class="auftakt-text">{{{{WEG}}}}
    <h1><strong class="auf">{i(s["h1"])}</strong></h1>
    <p class="auf" data-teil="Einleitung">{i(" ".join(t["Einleitung"][1]))}</p>
    <div class="knoepfe auf"><a class="knopf gross" href="#kontakt">Termin anfragen</a><a class="knopf gross linie" href="{WHATSAPP}" target="_blank" rel="noopener">{knopf}Foto per WhatsApp</a></div>
  </div>'''
    fragen = "\n    ".join(f"<details><summary>{html.escape(q[2:])}</summary><p>{i(a)}</p></details>" for q, a in zip(t["Fragen"][1][::2], t["Fragen"][1][1::2]))
    assert all(z.startswith("? ") for z in t["Fragen"][1][::2]) and 5 <= len(t["Fragen"][1]) // 2 <= 8, s["name"]
    if "aufbau" in s:
        ERSATZ = {"start": "motiv", "bild": "objekt", "breit": "nah"}
        def feld(k):  # fehlt start, bild oder breit, gilt das Foto aus motiv, objekt oder nah
            f = [x.strip() for x in s[k if k in s else ERSATZ[k]].split("|")]; assert f[0].split()[0] not in ("schieber", "karte"), (s["name"], k)
            return f[:2] + ["50% 50%"] if k in ERSATZ and len(f) > 2 and "," in f[2] else f
        text_p = lambda k: f'<p data-teil="{k}">{i(" ".join(t[k][1]))}</p>'
        return aufbauten.baue(SimpleNamespace(s=s, i=i, h2=h2, absaetze=absaetze, punkte=punkte, foto=foto, schieber=schieber, fragen=fragen, ort=ort, wort=s["worte"].split(", ")[0],
            feld=feld, karte=lambda o: karte(o) if o else karte([x for x in LAGE if x != "Oppau"], True), zweifotos=zweifotos(bereich, knopf),
            h1=f'<h1><strong class="auf">{i(s["h1"])}</strong></h1>', einleitung=text_p("Einleitung").replace("<p ", '<p class="auf" ', 1),
            knoepfe=f'<div class="knoepfe auf"><a class="knopf gross" href="#kontakt">Termin anfragen</a><a class="knopf gross linie" href="{WHATSAPP}" target="_blank" rel="noopener">{knopf}Foto per WhatsApp</a></div>',
            fotoknopf=f'<a class="knopf gross linie" href="{WHATSAPP}" target="_blank" rel="noopener">{knopf}Fotos per WhatsApp schicken</a>'))
    fragen = f'<section class="fragen hell"><div class="rand">\n  {h2("Fragen", "Fragen")}\n  <div data-teil="Fragen">\n    {fragen}\n  </div>\n</div></section>'
    betrieb = f'''<section class="betrieb"><div class="firma">
  {{{{HALLE}}}}
  <div class="rand"><div class="vorstellung" data-teil="Warum">{h2("Warum", "Warum HC-Autokosmetik?")}
    {absaetze("Warum")}</div></div></div>
  {{{{GOOGLE}}}}
</section>'''
    if ort: return ortsseite(s, nr, ort, text, h2, absaetze, punkte, bild, betrieb, fragen, knopf, bereich)
    art = s["motiv"].split()[0]
    motiv = schieber(s["motiv"].split(" ", 1)[1]) if art == "schieber" else karte([o for o in LAGE if o != "Oppau"], True) if art == "karte" else ""
    if not motiv: n, alt, *lage = [x.strip() for x in s["motiv"].split("|")]; q = f'src="{foto(n, 1800)}" srcset="{foto(n, 900)} 900w, {foto(n, 1800)} 1800w" sizes="(max-width: 860px) 100vw, 60vw"' if n.isdigit() else f'src="{n}"'; motiv = f'<div class="motiv"><img {q} width="1800" height="1200" alt="{alt}" fetchpriority="high"{f""" style="object-position:{lage[0]}" """ if lage else ""}></div>'
    marken = "".join(f'<b style="left:{x.split()[0]}%;top:{x.split()[1]}%">{k}</b>' for k, x in enumerate(s["objekt"].split("|")[2].split(","), 1))
    p = punkte("Beschreibung"); assert len(p) == marken.count("<b "), (s["name"], len(p), marken.count("<b "))
    bilder = s["bilder"].split(); a = punkte("Ablauf"); assert len(a) == len(bilder) == 5, (s["name"], len(a), len(bilder))
    strecke = "\n    ".join(f'<li><img loading="lazy" src="{foto(b, 800)}" alt=""><div><h3>{i(x)}</h3><p>{i(y)}</p></div></li>' for b, (_, x, y) in zip(bilder, a))
    return f'''<section class="auftakt{" foto" if art not in ("schieber", "karte") else ""}"><div class="rand">
  {text}
  {motiv}
</div></section>

<section class="objekt hell{" spiegel" if nr % 2 else ""}"><div class="rand">
  <figure>{bild("objekt", 1100)}{marken}<figcaption>Beispielbild</figcaption></figure>
  <div data-teil="Beschreibung">{h2("Beschreibung", "Die Leistung")}
    {absaetze("Beschreibung")}
    <ol>
      {"".join(f"<li><h3>{i(x)}</h3><p>{i(y)}</p></li>" for _, x, y in p)}
    </ol></div>
</div></section>

<section class="vorteile{" oben" if nr % 3 == 1 else ""}"><div class="rand">
  <div class="kopfzeile"><div>{h2("Vorteile", "Vorteile")}</div></div>
  <div class="satzspiegel" data-teil="Vorteile">{absaetze("Vorteile")}</div>
  {bild("nah", 1800)}
</div></section>

<section class="ablauf"><div class="rand">
  <div class="kopfzeile"><div>{h2("Ablauf", "Ablauf")}</div></div>
</div>
  <ol class="strecke" tabindex="0" aria-label="Ablauf in fünf Schritten" data-teil="Ablauf">
    {strecke}
  </ol>
  <p class="rand bildhinweis">Beispielbilder, Fotos aus der eigenen Werkstatt folgen.</p>
</section>

<section class="preis hell"><div class="rand">
  <div data-teil="Kosten">{h2("Kosten", "Kosten und Preise")}
    {absaetze("Kosten")}</div>
  {zweifotos(bereich, knopf)}
</div></section>

{betrieb}

<section class="gebiet"><div class="rand">{h2("Einzugsgebiet", "Einzugsgebiet")}
  <p data-teil="Einzugsgebiet">{i(" ".join(t["Einzugsgebiet"][1]))}</p>
</div></section>

{fragen}'''

# Zwei Beispielfotos neben dem Preis: erst das Ganze, dann die Stelle. Beide zeigen dasselbe Fahrzeug, (Foto, x, y, Zoom) ist ein Ausschnitt um den Punkt x, y
AUTO, NAH = (9120441, 100, 100), (9120440, 55, 58, 1.5)
POLO = (AUTO, "Das Auto von der Seite", NAH, "Die Stelle aus der Nähe")
PAAR = {"Ganzes Auto": (AUTO, "Das Auto von der Seite", (7343052,), "Innen, was Sie stört"), "Wäsche": (AUTO, "Das Auto von der Seite", (9120441, 32, 78, 2.4), "Räder und Schweller"), "Lack": POLO, "Dellen und Kratzer": POLO, "Versiegelung": (AUTO, "Das Auto von der Seite", NAH, "Der Lack schräg im Licht"), "Scheiben": ((35252961,), "Das Auto von der Seite", (35252961, 80, 45, 2.6), "Die hintere Scheibe"), "Innenraum": (("innen-tuer-quadrat",), "Der Innenraum im Ganzen", ("innen-tuer", 52, 80, 2.6), "Die Stelle aus der Nähe"), "Leder": ((10316820,), "Der ganze Sitz", (10316820, 30, 55, 2.4), "Naht und Wange aus der Nähe"), "Teile": (("entlack-teile",), "Alle Teile auf einen Blick", ("entlack-nah",), "Rost und alter Lack aus der Nähe")}
def stelle(n, alt, x=50, y=50, zoom=1):
    """Quadratischer Ausschnitt eines Fotos: x und y in Prozent, zoom vergrößert"""
    assert zoom == 1 or all(50 / zoom <= p <= 100 - 50 / zoom for p in (x, y)), (n, "Ausschnitt ragt über das Foto hinaus")
    if zoom > 1: return aufbauten.lupe(foto(n, 1600), alt, x, y, zoom).replace('width="955" height="955"', f'width="700" height="700" style="object-position:{x}% {y}%"')
    return f'<img loading="lazy" src="{foto(n, 900)}" width="700" height="700" alt="{alt}" style="object-position:{x}% {y}%">'
def zweifotos(bereich, knopf):
    if bereich in ("Felgen", "Veredelung"): return "{{ZWEIFOTOS}}"
    a, ta, b, tb = PAAR[bereich]; zeig = lambda x, alt: stelle(x[0], f"Beispiel: {alt}", *x[1:])
    return f'''<div class="zwei"><p><b>Diese zwei Fotos reichen</b></p>
    <figure>{zeig(a, ta)}<figcaption>{ta}</figcaption></figure>
    <figure>{zeig(b, tb)}<figcaption>{tb}</figcaption></figure>
    <a class="knopf gross linie" href="{WHATSAPP}" target="_blank" rel="noopener">{knopf}Fotos per WhatsApp schicken</a></div>'''

LUPE = '<ul class="lupe"><li><i style="--x:79%;--y:31%"></i>Rauer Rand</li><li><i style="--x:59%;--y:66%"></i>Kleine Abplatzer</li><li><i style="--x:100%;--y:100%"></i>Alter Lack</li></ul>'
def ortsseite(s, nr, ort, text, h2, absaetze, punkte, bild, betrieb, fragen, knopf, bereich):
    felge = bereich in ("Felgen", "Veredelung"); n, alt = ORTSFOTO.get(ort, (0, ""))
    schritte = "\n    ".join(f"<li><b>{w}</b><h3>{x}</h3><p>{y}</p></li>" for w, x, y in punkte("Ablauf")); assert schritte.count("<li>") == 5, s["name"]
    if "objekt" in s: beschreibung = f'''<section class="objekt halb{" spiegel" if nr % 2 else ""}"><div class="rand">
  <figure>{bild("objekt", 1100)}<figcaption>Beispielbild</figcaption></figure>
  <div data-teil="Beschreibung">{h2("Beschreibung", "Beschreibung")}
    {absaetze("Beschreibung")}</div>
</div></section>'''
    else: beschreibung = f'''<section class="vorteile lupen"><div class="rand">
  <div class="kopfzeile"><div>{h2("Beschreibung", "Beschreibung")}</div></div>
  {LUPE}
  <div class="satzspiegel" data-teil="Beschreibung">{absaetze("Beschreibung")}</div>
  <p class="bildhinweis">Beispieldarstellung</p>
</div></section>'''
    zweiter = ("Abholen lassen", "Adresse und Foto per WhatsApp schicken") if felge else ("Erst ein Foto schicken", "Einschätzung per WhatsApp bekommen")
    return f'''<section class="auftakt ort"><div class="rand">
  {text}
  {karte([ort])}
</div></section>

<section class="anfahrt hell"><div class="rand">
  <div data-teil="Einzugsgebiet">{h2("Einzugsgebiet", "Ihr Weg zu uns")}
    {absaetze("Einzugsgebiet")}</div>
  <div>{f'<img loading="lazy" src="{foto(n, 900)}" width="900" height="560" alt="{alt}">' if n else ""}<ul><li><a href="https://www.google.com/maps/dir/?api=1&origin={ort.replace(" ", "+")}&destination=Nordring+48+67069+Ludwigshafen" target="_blank" rel="noopener"><b>Selbst bringen</b><span>Route ab {ort} öffnen</span></a></li>
    <li><a href="{WHATSAPP}" target="_blank" rel="noopener"><b>{zweiter[0]}</b><span>{zweiter[1]}</span></a></li></ul></div>
</div></section>

{beschreibung}

<section class="schritte"><div class="rand">
  <div class="kopfzeile"><div>{h2("Ablauf", "Ablauf")}</div></div>
  <ol data-teil="Ablauf">
    {schritte}
  </ol>
</div></section>

<section class="preis hell"><div class="rand">
  <div data-teil="Vorteile">{h2("Vorteile", "Vorteile")}
    {absaetze("Vorteile")}</div>
  <div data-teil="Kosten">{h2("Kosten", "Kosten und Preise")}
    {absaetze("Kosten")}
    <a class="knopf gross linie" href="{WHATSAPP}" target="_blank" rel="noopener">{knopf}Fotos per WhatsApp schicken</a></div>
</div></section>

{betrieb}

{fragen}

<section class="index"><div class="rand">
  <p class="dach">Übersicht</p><h2>Alle Leistungen für <em>{ort}</em></h2>
  <div class="spalten">{{{{INDEX:{ort}}}}}</div>
</div></section>'''

def aehnlich(seiten, n=7, grenze=.03):
    """Kein Seitenpaar darf mehr als 3 % gleiche Folgen aus sieben Wörtern haben."""
    f = {}
    for p, s in seiten.items():
        w = re.findall(r"\w+", " ".join(z for _, zeilen in s["teile"].values() for z in zeilen).lower()); f[p] = {tuple(w[k:k + n]) for k in range(len(w) - n)}
    paare = [(len(f[a] & f[b]) / min(len(f[a]), len(f[b])), a, b, [" ".join(x) for x in f[a] & f[b]][:3]) for a in f for b in f if a < b]
    schlecht = [x for x in sorted(paare, reverse=True) if x[0] > grenze]; assert not schlecht, schlecht[:5]
    return max(paare, default=(0,))[0]
