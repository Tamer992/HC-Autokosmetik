"""Baut aus der fertigen statischen Seite das WordPress-Theme samt Startinhalten: wordpress/paket/hc-autokosmetik und die ZIP-Datei.
Vorher werkzeug/bauen.py laufen lassen. CSS, Skript, Schriften und Bilder kommen unverändert aus dem Hauptordner."""
import hashlib, html, json, re, shutil, sys
from pathlib import Path
from urllib.parse import urljoin, urlsplit

HIER = Path(__file__).resolve().parent
QUELLE = HIER.parent
PAKET = HIER / "paket"
THEME = PAKET / "hc-autokosmetik"
INHALT = THEME / "inhalt"
VORSCHAU = "http://v"

ANGABEN = json.loads((QUELLE / "werkzeug/seiten.json").read_text(encoding="utf8"))
ROUTE = "https://www.google.com/maps/dir/?api=1&destination=Nordring+48+67069+Ludwigshafen"
KARTE = "https://www.google.com/maps/search/?api=1&query=HC-Autokosmetik%2C+Nordring+48%2C+67069+Ludwigshafen"
KONTAKT = {KARTE: "#hc-karte", "tel:+4917664605068": "#hc-tel", "mailto:info@hc-autokosmetik.de": "#hc-mail", "https://wa.me/4917664605068": "#hc-wa", ROUTE: "#hc-route",
           "https://www.instagram.com/hcautokosmetik/": "#hc-insta", "https://www.tiktok.com/@hc.autokosmetik": "#hc-tiktok", "https://www.google.com/maps?cid=16977670567434882055": "#hc-google"}
wert = lambda k: f'<span data-wert="{k}"></span>'
WERTE = [('aria-label="Nordring 48, 67069 Ludwigshafen-Oppau, in Google Maps öffnen"', 'title="In Google Maps öffnen"'),  # die Adresse steht im Link selbst und kommt aus den Einstellungen
         ("Nordring 48, 67069 Ludwigshafen-Oppau", wert("adresse")), (">0176 64605068<", f'>{wert("telefon")}<'), (">info@hc-autokosmetik.de<", f'>{wert("email")}<'),
         ("20 Google-Rezensionen", wert("bewertungen") + " Google-Rezensionen"), ("20 Kunden haben uns auf Google", wert("bewertungen") + " Kunden haben uns auf Google"),
         ("<dt>Öffnungszeiten</dt><dd>werden noch ergänzt</dd>", f'<dt>Öffnungszeiten</dt><dd>{wert("zeiten")}</dd>')]
EIGENE = {"auto-super-1600.webp": "auto-super-2400.webp"}  # kleine Fassungen erzeugt WordPress selbst
symbole, bilder = {}, {}


def zwischen(s, a, b):
    i = s.index(a)
    return s[i:s.index(b, i)]


def tausche(s, alt, neu, n=1):
    assert s.count(alt) == n, (s.count(alt), alt[:120])
    return s.replace(alt, neu)


def symbol(m):
    svg = m[0]
    if svg not in symbole.values():
        name = "wa" if 'd="M17.4' in svg else "tel" if 'd="M22 16.92v3' in svg else "s" + hashlib.md5(svg.encode()).hexdigest()[:8]  # bleibt bei späteren Theme-Fassungen gleich
        assert name not in symbole, name
        symbole[name] = svg
    return "[hc_symbol:%s]" % next(k for k, v in symbole.items() if v == svg)


def link(m, pfad):
    ziel = html.unescape(m[1])
    if ziel in KONTAKT:
        return f'href="{KONTAKT[ziel]}"'
    if ziel.startswith("#") or urlsplit(ziel).scheme:
        return f'href="{html.escape(ziel)}"'
    z = urlsplit(urljoin(f"{VORSCHAU}/{pfad}", ziel))
    p = z.path.removeprefix("/HC-Autokosmetik")
    assert p.strip("/") in SEITEN or p == "/", (pfad, ziel)
    return f'href="%%home%%{p}{"#" + z.fragment if z.fragment else ""}"'


def bild(m):
    t = m[0]
    src = html.unescape(re.search(r'\ssrc="([^"]+)"', t)[1])
    alt = html.unescape((re.search(r'\salt="([^"]*)"', t) or [0, ""])[1])
    breite = int((re.search(r"[?&]w=(\d+)", src) or re.search(r'width="(\d+)', t))[1])
    if "bilder/" in src:
        name = src.split("bilder/")[1]
        name = EIGENE.get(name, name)
        bilder[name] = bilder.get(name) or alt
        t = re.sub(r'\ssrcset="[^"]*"', "", t)
        t = re.sub(r'\ssrc="[^"]*"', f' src="%%bild:{name}%%"', t)
        t = t.replace(' class="', f' class="%%id:{name}%% ', 1) if ' class="' in t else t.replace("<img", f'<img class="%%id:{name}%%"', 1)
    if " sizes=" not in t:  # Platzbreite, damit WordPress später nicht zu große Fassungen lädt
        t = t.replace("<img", '<img sizes="%s"' % ("100vw" if breite > 1200 else f"(max-width: 860px) 100vw, {round(breite * .55)}px"), 1)
    return re.sub(r"\s+>", ">", t)


def umwandeln(s, pfad):
    s = re.sub(r"<!--.*?-->", "", s, flags=re.S)
    s = re.sub(r"<svg.*?</svg>", symbol, s, flags=re.S)
    s = re.sub(r"<img\b[^>]*>", bild, s)
    s = re.sub(r'href="([^"]*)"', lambda m: link(m, pfad), s)
    s = re.sub(r'(<a\b[^>]*?) aria-current="page"', r"\1", s)  # kennzeichnet das Theme selbst
    for alt, neu in WERTE:
        s = s.replace(alt, neu)
    s = re.sub(r"<i style=\"(--x[^\"]*)\"></i>", r'<i style="\1" data-hg="--bild"></i>', s)
    s = s.replace("<i></i><figcaption>", '<i data-hg="--bild"></i><figcaption>')
    s = re.sub(r"&(?!\w+;|#\d+;)", "&amp;", s)
    assert "<svg" not in s and '"../' not in s and "bilder/" not in s.replace("%%bild", ""), s[:300]
    return re.sub(r"\n\s*\n+", "\n\n", s).strip()


def bloecke(s):
    """Impressum und Datenschutz für den normalen WordPress-Editor"""
    s = re.sub(r"<a href=\"tel:[^>]*>.*?</a>", "[hc_telefon]", s)
    s = re.sub(r"<a href=\"mailto:[^>]*>.*?</a>", "[hc_email]", s)
    teile = re.findall(r"<(h2|p)( class=\"entwurf\")?>(.*?)</\1>", s, re.S)
    assert len(teile) == len(re.findall(r"<(?:h2|p)\b", s))
    h = []
    for art, entwurf, text in teile:
        if art == "h2":
            h.append(f'<!-- wp:heading -->\n<h2 class="wp-block-heading">{text}</h2>\n<!-- /wp:heading -->')
        else:
            h.append(("<!-- wp:paragraph {\"className\":\"entwurf\"} -->" if entwurf else "<!-- wp:paragraph -->") + f"\n<p{entwurf}>{text}</p>\n<!-- /wp:paragraph -->")
    return "\n\n".join(h)


def menue(kopf):
    """Menüpunkte aus der Kopfzeile. Jede neue Spalte beginnt mit einem Punkt der Klasse neue-spalte"""
    a = lambda s: [dict(name=html.unescape(t), quelle=h.strip("/") or "start") for h, t in re.findall(r'<a href="([^"]+)"[^>]*>(.*?)</a>', s)]
    punkte = []
    for li in re.split(r'(?=<li class="hat">)|(?=<li><a href="(?:ueber|kontakt))', zwischen(kopf, '<ul class="menue">', "</nav>"))[1:]:
        p = a(li)[0]
        if "klapp breit" in li:
            p["kinder"] = []
            for i, spalte in enumerate(re.findall(r"<div>(.*?)</div>", li)):
                for j, (name, liste) in enumerate(re.findall(r"<b>(.*?)</b><ul>(.*?)</ul>", spalte)):
                    p["kinder"].append(dict(name=html.unescape(name), klasse="neue-spalte" if i and not j else "", kinder=a(liste)))
        elif "klapp" in li:
            p["kinder"] = a(li)[1:]
        punkte.append(p)
    return punkte


if PAKET.exists():
    shutil.rmtree(PAKET)  # nur Bauergebnis
shutil.copytree(HIER / "hc-autokosmetik", THEME)
for ordner in ("css", "js", "schrift", "bilder"):
    shutil.copytree(QUELLE / ordner, THEME / ordner, dirs_exist_ok=True)
INHALT.mkdir()

dateien = sorted((d for d in QUELLE.rglob("index.html") if not {"werkzeug", "wordpress"} & set(d.relative_to(QUELLE).parts)), key=lambda d: (len(d.parts), str(d)))
SEITEN = {d.parent.relative_to(QUELLE).as_posix().removeprefix("."): d for d in dateien} | {"404": QUELLE / "404.html"}
start = SEITEN[""].read_text(encoding="utf8")
wege = set()
liste = []

for reihe, (pfad, datei) in enumerate(SEITEN.items()):
    s = datei.read_text(encoding="utf8")
    adresse = pfad + "/" if pfad and pfad != "404" else ""
    a = ANGABEN["404.html" if pfad == "404" else adresse]
    main = re.search(r"<main[^>]*>(.*?)</main>", s, re.S)[1]
    ld = re.search(r'<script type="application/ld\+json">(.*?)</script>', s, re.S)
    graph = {e["@type"]: e for e in json.loads(ld[1])["@graph"]} if ld else {}
    dienst = graph.get("Service", {})
    krume = re.search(r'<li aria-current="page">(.*?)</li>', main)
    name = dienst.get("name") or (html.unescape(krume[1]) if krume else {"": "Startseite", "404": "Seite nicht gefunden"}.get(pfad) or re.sub("<[^>]+>", "", re.search(r"<h1.*?</h1>", main, re.S)[0]))
    typ = {"": "start", "404": "fehler", "impressum": "", "datenschutz": ""}.get(pfad, "seite")
    if typ == "":
        name = html.unescape(re.sub("<[^>]+>", "", re.search(r"<h1.*?</h1>", main, re.S)[0]))
    if typ == "":
        inhalt = bloecke(zwischen(main, "</h1>", "</section>"))
    else:
        if punkte := re.search(r'\s*<nav class="wp-block-rank-math-toc-block.*?</nav>\s*', main, re.S):
            for anker, text in re.findall(r'<a href="#([^"]+)">(.*?)</a>', punkte[0]):
                main, n = re.subn(rf'(<section\b[^>]*\bid="{anker}"[^>]*)>', rf'\1 data-punkt="{text}">', main)
                assert n == 1, (pfad, anker)
            main = main.replace(punkte[0], "\n[hc_sprungleiste]\n")
        if 'class="rand google"' in main:
            main = tausche(main, zwischen(main, '<div class="rand google">', "</section>").rstrip(), "[hc_bewertungen]")
        if "<form" in main:
            main = tausche(main, zwischen(main, "<form", "</form>") + "</form>", "[hc_formular:h2]" if "<h2>Kurz anfragen" in main else "[hc_formular]")
            weg = zwischen(main, '<a class="nummer"', "</dl>") + "</dl>"
            wege.add(umwandeln(weg, adresse))
            main = tausche(main, weg, "[hc_kontaktwege]")
        if pfad == "":
            film = zwischen(main, '<div class="film"', '<div class="rand start-in">').rstrip()
            main = tausche(main, film, "[hc_film]")
            main = re.sub(r'(<div class="trenner"><p class="rand">)<img[^>]*>', r"\1[hc_zierlogo]", main)
        inhalt = umwandeln(main, adresse)
    eltern, _, slug = pfad.rpartition("/")
    orte = [o["name"] for o in dienst.get("areaServed", [])]
    quelle = pfad or "start"
    (INHALT / f"{quelle.replace('/', '--')}.html").write_text(inhalt + "\n", encoding="utf8", newline="\n")
    meta = lambda n: html.unescape((re.search(rf'<meta name="{n}" content="([^"]*)"', s) or [0, ""])[1])
    liste.append(dict(quelle=quelle, datei=f"{quelle.replace('/', '--')}.html", titel=name, slug={"": "startseite", "404": "seite-nicht-gefunden"}.get(pfad, slug), eltern=eltern, typ=typ, reihe=reihe,
                      vorwahl=a.get("leistung", "") if "data-leistung" in s else "", anliegen=a.get("anliegen", "") if typ == "seite" else "", dienst=dienst.get("name", ""), dienstart=dienst.get("serviceType", ""),
                      ort="\n".join(orte) if len(orte) < 11 else "", seo_titel=html.unescape(re.search("<title>(.*?)</title>", s)[1]), seo_text=meta("description"), keywords=",".join(a.get("worte", []))))

assert len(wege) == 1, len(wege)
fuss = zwischen(start, "<footer>", "</footer>") + "</footer>"
fuss = re.sub(r'<img[^>]*weiss-rot-scaled[^>]*>', "[hc_logo]", fuss)
fuss = tausche(fuss, zwischen(fuss, '<div class="netz">', "</div>") + "</div>", "[hc_netz]")
for art, titel, klasse, teil in (
    ("bewertungen", "Google-Bewertungen", "betrieb", umwandeln(zwischen(start, '<div class="rand google">', "</section>"), "")),
    ("kontaktwege", "Kontaktangaben am Formular", "kontakt wege", wege.pop()),
    ("formular", "Anfrageformular", "kontakt", umwandeln(zwischen(start, "<form", "</form>") + "</form>", "")),
    ("fuss", "Fußzeile", "", umwandeln(fuss, ""))):
    (INHALT / f"baustein-{art}.html").write_text(f'<section class="hc-teil{" " + klasse if klasse else ""}">{teil}</section>\n', encoding="utf8", newline="\n")
    liste.append(dict(quelle=f"baustein-{art}", datei=f"baustein-{art}.html", titel=f"Baustein: {titel}", slug=f"baustein-{art}", eltern="", typ="baustein", reihe=900))

# Symbole für Kopf- und Handymenü
for k, url in (("insta", "instagram.com"), ("tiktok", "tiktok.com")):
    svg = re.search(rf'<a href="[^"]*{url}[^>]*>(<svg.*?</svg>)', start, re.S)[1]
    alt = next((n for n, v in symbole.items() if v == svg), None)
    if alt:  # schon unter einem Zählnamen benutzt
        for d in INHALT.glob("*.html"):
            d.write_text(d.read_text(encoding="utf8").replace(f"[hc_symbol:{alt}]", f"[hc_symbol:{k}]"), encoding="utf8", newline="\n")
        del symbole[alt]
    symbole[k] = svg
for datei, daten in (("seiten.json", dict(seiten=liste, bilder=bilder, menue=menue(start))), ("symbole.json", symbole)):
    (INHALT / datei).write_text(json.dumps(daten, ensure_ascii=False, indent=1), encoding="utf8", newline="\n")

version = re.search(r"Version: ([\d.]+)", (THEME / "style.css").read_text(encoding="utf8"))[1]
zip_datei = shutil.make_archive(str(HIER / f"hc-autokosmetik-theme-{version}"), "zip", root_dir=PAKET)
sys.stdout.reconfigure(encoding="utf8")
print(len(liste), "Seiten und Bausteine |", len(bilder), "eigene Bilder |", len(symbole), "Symbole", list(symbole), "|", round(Path(zip_datei).stat().st_size / 1e6, 1), "MB ZIP")
