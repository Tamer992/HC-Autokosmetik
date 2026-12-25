"""Baut die Startseite aus vorlage.html und die Unterseiten aus seiten/ und texte/. Kopf, Anfrageformular und Fuß der Unterseiten kommen aus der Startseite.
Aufruf: python werkzeug/bauen.py"""
import json, pathlib, html, re, sys
from html.parser import HTMLParser
sys.path.insert(0, str(pathlib.Path(__file__).parent)); import seitenbau as SB
W = pathlib.Path(__file__).parent
# Vor dem Umzug auf die eigene Domain LIVE = True setzen: Seiten werden für Suchmaschinen freigegeben, die Fehlerseite bekommt ihre festen Pfade
LIVE, DOMAIN = False, "https://www.hc-autokosmetik.de/"
L = {
 "Felgenaufbereitung": ["Felgenaufbereitung","Felgeninstandsetzung","Bordsteinschäden","CNC-Glanzdrehen","Felgenkratzer entfernen","Felgen entlacken","Felgen-Abholservice"],
 "Felgenveredelung": ["Pulverbeschichtung","Chromoptik","Candy-Farben","Hochglanzverdichtung","Keramikversiegelung für Felgen","Pulverbeschichtung von Motorradteilen","Pulverbeschichtung von Kleinteilen","Entlackung von Teilen bis 1 m²"],
 "Fahrzeugaufbereitung": ["Fahrzeugaufbereitung","Lackaufbereitung","Fahrzeugpolitur","Lackkratzerentfernung","Lackversiegelung","Keramikversiegelung","Innenraumreinigung","Lederreinigung und Lederpflege","Polster- und Sitzreinigung","Tierhaarentfernung","Geruchsbeseitigung und Ozon","Trockeneisreinigung","Dampfreinigung","Handwäsche und Außenreinigung","Klimaanlagenreinigung","Smart Repair","Dellenentfernung","Scheibenfolierung und Tönung","Leasingrückgabe","Neuwagenversiegelung","Autohäuser und Gewerbekunden"],
}
assert [len(v) for v in L.values()] == [7, 8, 21]
# Volle Namen aus der Seitenliste von CAN MEDIA, im Menü stehen die kurzen von oben
LANG = {"Bordsteinschäden": "Felgenaufbereitung bei Bordsteinschäden", "Pulverbeschichtung": "Felgen-Pulverbeschichtung", "Chromoptik": "Felgen-Pulverbeschichtung in Chromoptik", "Candy-Farben": "Felgen-Pulverbeschichtung in Candy-Farben", "Hochglanzverdichtung": "Felgen-Hochglanzverdichtung", "Keramikversiegelung für Felgen": "Felgen-Keramikversiegelung", "Entlackung von Teilen bis 1 m²": "Entlackung von Motorrad- und Kleinteilen bis 1 m²", "Fahrzeugaufbereitung": "Professionelle Fahrzeugaufbereitung", "Lackaufbereitung": "Professionelle Lackaufbereitung", "Innenraumreinigung": "Professionelle Innenraumreinigung", "Geruchsbeseitigung und Ozon": "Geruchsbeseitigung und Ozonbehandlung", "Handwäsche und Außenreinigung": "Fahrzeughandwäsche und Außenreinigung", "Klimaanlagenreinigung": "Klimaanlagenreinigung und Desinfektion", "Scheibenfolierung und Tönung": "Scheibenfolierung und Scheibentönung", "Leasingrückgabe": "Leasingrückgabe-Aufbereitung", "Neuwagenversiegelung": "Neuwagenaufbereitung und Neuwagenversiegelung", "Autohäuser und Gewerbekunden": "Fahrzeugaufbereitung für Autohäuser und Gewerbekunden"}
assert LANG.keys() <= set(sum(L.values(), []))
ORTE = "Ludwigshafen, Mannheim, Frankenthal, Mutterstadt, Speyer, Worms, Viernheim, Bad Dürkheim, Heidelberg, Grünstadt, Maxdorf".split(", ")
# Bilderwand: Platzhalter von Pexels, gegen eigene Fotos des Kunden tauschen
WAND = [("fahrzeug", "lack", "Wassertropfen perlen auf rotem Lack"), ("felge", "drehbank", "Felge auf der CNC-Drehmaschine"), ("veredelung", "candy", "Felge in Candy Rot an einem grauen Auto"), ("fahrzeug", "konsole", "Gereinigte Mittelkonsole mit schwarzem Leder"), ("felge", "regal", "Felgen in einem Werkstattregal"), ("fahrzeug", "sportwagen", "Dunkelblauer Sportwagen mit silberner Felge"), ("veredelung", "chrom", "Felge mit silbern glänzenden Speichen"), ("fahrzeug", "sitz", "Schwarzer Ledersitz mit roter Ziernaht")]
assert {a for a, *_ in WAND} == {"fahrzeug", "felge", "veredelung"}
# Bereich: Foto, Bildmitte, Zielpunkt der Kamera am ganzen Auto, Satz, Leistungen
AUTO = {
 "Ganzes Auto": (0, "", "50% 50%", "Komplett von außen nach innen, auch vor Leasingrückgabe oder Verkauf.", ["Fahrzeugaufbereitung","Leasingrückgabe","Autohäuser und Gewerbekunden"]),
 "Wäsche": (28995189, "50% 50%", "55% 71%", "Schmutz lösen wir von Hand. Trockeneis reinigt auch dort, wo kein Wasser hin darf.", ["Handwäsche und Außenreinigung","Trockeneisreinigung"]),
 "Lack": (32692329, "50% 60%", "74.5% 59%", "Stumpfer Lack und feine Kratzer werden maschinell auspoliert. Danach spiegelt die Fläche wieder.", ["Lackaufbereitung","Fahrzeugpolitur","Lackkratzerentfernung"]),
 "Versiegelung": (17216297, "50% 50%", "78% 61%", "Eine Schutzschicht auf dem Lack. Wasser perlt ab, Schmutz haftet schlechter.", ["Lackversiegelung","Keramikversiegelung","Neuwagenversiegelung"]),
 "Dellen und Kratzer": (6873177, "50% 50%", "21.5% 57.5%", "Unter Lichtstreifen wird jede Delle sichtbar. Kleine Schäden beheben wir gezielt an der Stelle.", ["Smart Repair","Dellenentfernung"]),
 "Scheiben": (20036216, "50% 40%", "40% 51.6%", "Folie an den hinteren Scheiben hält Sonne und Blicke ab.", ["Scheibenfolierung und Tönung"]),
 "Innenraum": ("innen-tuer", "50% 50%", "51% 52.2%", "Polster, Teppich, Lüftung und jede Fuge. Auch um Tierhaare und Gerüche kümmern wir uns.", ["Innenraumreinigung","Polster- und Sitzreinigung","Tierhaarentfernung","Geruchsbeseitigung und Ozon","Dampfreinigung","Klimaanlagenreinigung"]),
 "Leder": (10316820, "50% 40%", "50% 55%", "Leder wird gereinigt und gepflegt, damit es sauber, matt und weich bleibt.", ["Lederreinigung und Lederpflege"]),
}
assert sorted(x for a in AUTO.values() for x in a[4]) == sorted(L["Fahrzeugaufbereitung"])
# Ortsseiten je Leistung. ZIEL: Name der Seite -> Adresse
ORTSSEITEN = {"Felgenaufbereitung": ORTE, "CNC-Glanzdrehen": ORTE[:3], "Felgen-Pulverbeschichtung": [ORTE[i] for i in (0, 1, 2, 4, 5, 8)], "Professionelle Fahrzeugaufbereitung": ORTE, "Keramikversiegelung": [ORTE[i] for i in (0, 1, 2, 4, 5, 8)]}
assert sum(map(len, ORTSSEITEN.values())) == 37
NAMEN = {LANG.get(x, x) for v in L.values() for x in v} | {f"{k} {o}" for k, v in ORTSSEITEN.items() for o in v} | {f"Übersicht {k}" for k in L}
assert len(NAMEN) == 36 + 37 + 3
NAMEN |= {"Über uns", "Kontakt", "Impressum", "Datenschutz", "404"}
ZIEL = {"Übersicht Felgenaufbereitung": "felgenaufbereitung/", "CNC-Glanzdrehen": "felgenaufbereitung/cnc-glanzdrehen/", "Felgenaufbereitung Mannheim": "felgenaufbereitung/mannheim/"}
TEXTE = SB.lies(); SB.aufbauten.pruefe(TEXTE); ZIEL |= {s["name"]: p for p, s in TEXTE.items()}
FEST = {"Übersicht Felgenveredelung": "felgenveredelung/", "Übersicht Fahrzeugaufbereitung": "fahrzeugaufbereitung/", "Über uns": "ueber-uns-werkstatt/", "Kontakt": "kontakt/", "Impressum": "impressum/", "Datenschutz": "datenschutz/", "404": "404.html"}
ZIEL |= FEST
assert ZIEL.keys() == NAMEN, ZIEL.keys() ^ NAMEN
ziel = lambda name: f'href="{ZIEL[name]}"'
li = lambda v: "".join(f'<li><a {ziel(LANG.get(x, x))}>{html.escape(x)}</a></li>' for x in v)
SPALTEN = [("Ganzes Auto", "Wäsche"), ("Lack", "Versiegelung"), ("Dellen und Kratzer", "Scheiben", "Leder"), ("Innenraum",)]
assert sorted(sum(SPALTEN, ())) == sorted(AUTO)
gruppen = "".join("<div>" + "".join(f"<b>{k}</b><ul>{li(AUTO[k][4])}</ul>" for k in s) + "</div>" for s in SPALTEN)
nav = "".join(f'<li class="hat"><a {ziel("Übersicht " + k)} aria-haspopup="true">{k}</a><div class="klapp{" breit" if len(v) > 10 else ""}">{gruppen if len(v) > 10 else f"<ul>{li(v)}</ul>"}</div></li>' for k, v in L.items())
foto = SB.foto
szenen = "".join(f'<img class="szene" data-b="{k}" src="{foto(a[0], 1920)}" srcset="{foto(a[0], 1100)} 1100w, {foto(a[0], 1920)} 1920w" sizes="100vw" style="object-position:{a[1]}" alt="" loading="lazy">' for k, a in AUTO.items() if a[0])
punkte = "".join(f'<label for="b{i}" style="left:{a[2].split()[0]};top:{a[2].split()[1]}"><span>{k}</span></label>' for i, (k, a) in enumerate(AUTO.items()) if k in ("Wäsche", "Lack", "Scheiben", "Innenraum", "Dellen und Kratzer"))
wahl = "".join(f'<label><input type="radio" name="b" id="b{i}" value="{k}" data-ziel="{a[2]}"{" checked" if not i else ""}><span>{k}</span></label>' for i, (k, a) in enumerate(AUTO.items()))
tafeln = "".join(f'<div class="tafel{" an" if not i else ""}" data-b="{k}"><p class="rund-satz">{a[3]}</p><ul class="rund-liste{" lang" if len(a[4]) > 3 else ""}">{li(a[4])}</ul></div>' for i, (k, a) in enumerate(AUTO.items()))
mobil = "".join(f'<details name="m"><summary>{k}</summary><ul><li><a {ziel("Übersicht " + k)}>Alle Leistungen im Überblick</a></li>{li(v)}</ul></details>' for k, v in L.items())
index = "".join(f'<details open><summary><h3>{k}</h3></summary><ul>{li([LANG.get(x, x) for x in v])}</ul></details>' for k, v in L.items())
wand = "".join(f'<li class="{a}"><img loading="lazy" src="bilder/wand-{n}.webp" width="900" height="600" alt="{t}"></li>' for a, n, t in WAND)
orte = "".join(f'<div><h3>{kurz} in</h3><ul>' + "".join(f'<li><a {ziel(f"{lang} {o}")} aria-label="{kurz} {o}">{o}</a></li>' for o in ORTE) + "</ul></div>" for kurz, lang in (("Felgenaufbereitung", "Felgenaufbereitung"), ("Fahrzeugaufbereitung", "Professionelle Fahrzeugaufbereitung")))
# Stand des Google-Profils, vor dem Live-Gang prüfen. Note, „alle mit fünf Sternen“ und Themen stehen in vorlage.html
BEWERTUNGEN, STAND = 20, "24. Dezember 2026"
WA = '''<svg width="24" height="24" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M17.472 14.382c-.297-.149-1.758-.867-2.03-.967-.273-.099-.471-.148-.67.15-.197.297-.767.966-.94 1.164-.173.199-.347.223-.644.075-.297-.15-1.255-.463-2.39-1.475-.883-.788-1.48-1.761-1.653-2.059-.173-.297-.018-.458.13-.606.134-.133.298-.347.446-.52.149-.174.198-.298.298-.497.099-.198.05-.371-.025-.52-.075-.149-.669-1.612-.916-2.207-.242-.579-.487-.5-.669-.51-.173-.008-.371-.01-.57-.01-.198 0-.52.074-.792.372-.272.297-1.04 1.016-1.04 2.479 0 1.462 1.065 2.875 1.213 3.074.149.198 2.096 3.2 5.077 4.487.709.306 1.262.489 1.694.625.712.227 1.36.195 1.871.118.571-.085 1.758-.719 2.006-1.413.248-.694.248-1.289.173-1.413-.074-.124-.272-.198-.57-.347m-5.421 7.403h-.004a9.87 9.87 0 01-5.031-1.378l-.361-.214-3.741.982.998-3.648-.235-.374a9.86 9.86 0 01-1.51-5.26c.001-5.45 4.436-9.884 9.888-9.884 2.64 0 5.122 1.03 6.988 2.898a9.825 9.825 0 012.893 6.994c-.003 5.45-4.437 9.884-9.885 9.884m8.413-18.297A11.815 11.815 0 0012.05 0C5.495 0 .16 5.335.157 11.892c0 2.096.547 4.142 1.588 5.945L.057 24l6.305-1.654a11.882 11.882 0 005.683 1.448h.005c6.554 0 11.89-5.335 11.893-11.893a11.821 11.821 0 00-3.48-8.413z"/></svg>'''
INSTAGRAM = '<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.1" aria-hidden="true"><rect x="2" y="2" width="20" height="20" rx="5.8"/><circle cx="12" cy="12" r="4.7"/><circle cx="17.7" cy="6.3" r="1.3" fill="currentColor" stroke="none"/></svg>'
TELEFON = '<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72c.13.96.36 1.9.7 2.81a2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45c.91.34 1.85.57 2.81.7A2 2 0 0 1 22 16.92z"/></svg>'
TIKTOK = '<svg width="24" height="24" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12.525.02c1.31-.02 2.61-.01 3.91-.02.08 1.53.63 3.09 1.75 4.17 1.12 1.11 2.7 1.62 4.24 1.79v4.03c-1.44-.05-2.89-.35-4.2-.97-.57-.26-1.1-.59-1.62-.93-.01 2.92.01 5.84-.02 8.75-.08 1.4-.54 2.79-1.35 3.94-1.31 1.92-3.58 3.17-5.91 3.21-1.43.08-2.86-.31-4.08-1.03-2.02-1.19-3.44-3.37-3.65-5.71-.02-.5-.03-1-.01-1.49.18-1.9 1.12-3.72 2.58-4.96 1.66-1.44 3.98-2.13 6.15-1.72.02 1.48-.04 2.96-.04 4.44-.99-.32-2.15-.23-3.02.37-.63.41-1.11 1.04-1.36 1.75-.21.51-.15 1.07-.14 1.61.24 1.64 1.82 3.02 3.5 2.87 1.12-.01 2.19-.66 2.77-1.61.19-.33.4-.67.41-1.06.1-1.79.06-3.57.07-5.36.01-4.03-.01-8.05.02-12.07z"/></svg>'
netz = "".join(f'<a href="{u}" target="_blank" rel="noopener" aria-label="{n}">{s}</a>' for n, u, s in [("WhatsApp", "https://wa.me/4917664605068", WA), ("Instagram", "https://www.instagram.com/hcautokosmetik/", INSTAGRAM), ("TikTok", "https://www.tiktok.com/@hc.autokosmetik", TIKTOK)])
t = (W / "vorlage.html").read_text(encoding="utf8")
for k, v in {"{{NAV}}": nav, "{{MOBIL}}": mobil, "{{INDEX}}": index, "{{ORTE}}": orte, "{{SZENEN}}": szenen, "{{PUNKTE}}": punkte, "{{BEREICHE}}": wahl, "{{TAFELN}}": tafeln, "{{NETZ}}": netz, "{{WA}}": WA, "{{TEL}}": TELEFON, "{{ANZAHL}}": str(BEWERTUNGEN), "{{STAND}}": STAND}.items():
    assert k in t; t = t.replace(k, v)
t = re.sub(r'data-l="(.+?)"', lambda m: ziel(m[1]), t)

# Unterseiten: Datei in seiten/, Titel, Beschreibung, Brotkrumen, Überschrift und Satz am Formular
SEITEN = {
 "felgenaufbereitung/": ("felgenaufbereitung", "Felgenaufbereitung: 4 Schäden, klare Lösung | HC", "Bordsteinschaden, Kratzer, alter Lack oder milchige Glanzfläche: So finden Sie die passende Felgenaufbereitung, auch mit Abholservice.",
  ["Felgenaufbereitung"], "Felgenaufbereitung", "Felge <em>zeigen</em>", "Schicken Sie uns zwei Fotos Ihrer Felge per WhatsApp oder über das Formular. Wir sagen Ihnen, welche Leistung passt, und schlagen einen Termin vor."),
 "felgenaufbereitung/cnc-glanzdrehen/": ("cnc-glanzdrehen", "CNC-Glanzdrehen für Felgen: Ablauf und Preis in 5 Schritten", "CNC-Glanzdrehen bei Kratzern oder milchigen Stellen: So läuft das Verfahren ab, davon hängt der Preis ab und das gilt im Straßenverkehr.",
  ["Felgenaufbereitung", "CNC-Glanzdrehen"], "CNC-Glanzdrehen", "Glanzdrehen <em>anfragen</em>", "Schicken Sie uns zwei Fotos Ihrer Felge per WhatsApp oder über das Formular. Sie bekommen eine Einschätzung und einen Terminvorschlag für die Werkstatt in Oppau."),
 "felgenaufbereitung/mannheim/": ("mannheim", "Felgenaufbereitung Mannheim: 5 Schritte, bequem abgeholt", "Bordsteinschaden, Kratzer oder stumpfer Lack? Felgenaufbereitung für Mannheim in der Werkstatt Oppau, mit Abholservice und Einschätzung per Foto.",
  ["Felgenaufbereitung", "Mannheim"], "Felgenaufbereitung für Mannheim", "Felgen aus Mannheim <em>anfragen</em>", "Schreiben Sie uns Stadtteil und Radgröße und schicken Sie zwei Fotos mit. Wir melden uns mit einer Einschätzung und klären, ob Sie bringen oder wir abholen."),
}
ALLGEMEIN = {
 "Übersicht Felgenveredelung": ("Felgenveredelung: 5 Oberflächen im Vergleich | HC", "Felgenveredelung in Schwarz, Chromoptik, Candy-Rot, Candy-Blau oder Bronze: Vergleichen Sie fünf Oberflächen an derselben Felge.",
  ["Felgenveredelung"], "Felgenveredelung", "Oberfläche <em>anfragen</em>", "Schreiben Sie uns Zollgröße und Wunschfarbe und schicken Sie ein Foto der Räder mit. Wir sagen Ihnen, welche Verfahren möglich sind, und schlagen einen Termin vor."),
 "Übersicht Fahrzeugaufbereitung": ("Fahrzeugaufbereitung: 21 Leistungen, klarer Überblick | HC", "Lack, Innenraum, Scheiben, Dellen: Gehen Sie einmal um das Auto und finden Sie unter 21 Leistungen die passende Fahrzeugaufbereitung.",
  ["Fahrzeugaufbereitung"], "Fahrzeugaufbereitung", "Ihr Auto <em>anmelden</em>", "Schreiben Sie uns Modell und Baujahr und was gemacht werden soll. Mit zwei oder drei Fotos bekommen Sie eine Einschätzung und einen Terminvorschlag."),
 "Über uns": ("HC-Autokosmetik: Über uns, Werkstatt im Nordring 48", "HC-Autokosmetik in Ludwigshafen-Oppau: Lack, Innenraum und Felgen in einer Werkstatt. So arbeiten wir, das sagen Kunden auf Google.",
  ["Über uns"], "HC-Autokosmetik", "Lernen Sie uns <em>kennen</em>", "Schreiben Sie uns, worum es geht, oder rufen Sie an. Wir vereinbaren einen Termin in Oppau und sehen uns Auto oder Felgen gemeinsam mit Ihnen an."),
 "Kontakt": ("HC-Autokosmetik: Kontakt zur Werkstatt, Nordring 48", "Kontakt zu HC-Autokosmetik: Telefon, WhatsApp, Formular und Anfahrt zum Nordring 48 in Ludwigshafen-Oppau. Einschätzung mit Foto.",
  ["Kontakt"], "", "Kontakt", "Am schnellsten geht es mit einem Foto per WhatsApp. Sie können uns auch anrufen oder das Formular nutzen. Wir melden uns mit einer Einschätzung und einem Vorschlag für den Termin."),
 "Impressum": ("Impressum | HC-Autokosmetik Ludwigshafen", "Impressum von HC-Autokosmetik, Nordring 48 in Ludwigshafen-Oppau: Anbieter, Kontakt und Bildnachweis.", ["Impressum"], "", "", ""),
 "Datenschutz": ("Datenschutzerklärung | HC-Autokosmetik", "Welche Daten HC-Autokosmetik bei Webseite, Formular, Telefon und WhatsApp verarbeitet und welche Rechte Sie haben.", ["Datenschutz"], "", "", ""),
 "404": ("Seite nicht gefunden | HC-Autokosmetik", "Diese Adresse gibt es nicht. Hier geht es zu Fahrzeugaufbereitung, Felgenaufbereitung, Felgenveredelung und Kontakt.", ["404"], "", "", ""),
}
# Ohne Anfrageformular, „Termin anfragen“ führt dort zur Kontaktseite
OHNE_FORMULAR = {"impressum/", "datenschutz/", "404.html"}
# Die Fehlerseite erscheint unter jeder falschen Adresse und braucht feste Pfade. Auf der eigenen Domain: "/"
WURZEL = "/" if LIVE else "/HC-Autokosmetik/"
for k, v in ALLGEMEIN.items(): SEITEN[ZIEL[k]] = ("ueber-uns" if k == "Über uns" else ZIEL[k].strip("/").removesuffix(".html"), *v)
# Wert im Anfrageformular: beim Fahrzeug der Bereich aus AUTO, sonst Felgen, Veredelung oder Teile
def formularwert(name):
    x = next((k for k in ORTSSEITEN if any(name == f"{k} {o}" for o in ORTSSEITEN[k])), name)
    for k, a in AUTO.items():
        if x in (LANG.get(y, y) for y in a[4]): return k
    if x in (LANG.get(y, y) for y in L["Felgenveredelung"]): return "Teile" if "Motorrad" in x or "Kleinteile" in x else "Veredelung"
    return "Felgen"
# Ortsseiten zu CNC, Pulver und Keramik liegen kurz im Hauptordner, damit die ganze Adresse unter 75 Zeichen bleibt (Rank Math)
KURZ = {"cnc-glanzdrehen-": "Felgenaufbereitung", "pulverbeschichtung-": "Felgenveredelung", "keramikversiegelung-": "Fahrzeugaufbereitung"}
bereich = lambda p: next((k for a, k in KURZ.items() if p.startswith(a)), None) or next(k for k in L if p.startswith(ZIEL["Übersicht " + k]))
# Fokus-Keyword für Rank Math zuerst, danach vier einzelne Wörter. Die übrigen Seiten haben sie in texte/ (Feld worte)
KEYWORDS = {"": "Fahrzeugaufbereitung, Felgenaufbereitung, Ludwigshafen, Dellenentfernung, Lackaufbereitung",
 "felgenaufbereitung/": "Felgenaufbereitung, Bordsteinschaden, Felgeninstandsetzung, Felgenkratzer, Abholservice",
 "felgenaufbereitung/cnc-glanzdrehen/": "Glanzdrehen, CNC, Klarlack, Ludwigshafen, Aluminiumfelgen",
 "felgenaufbereitung/mannheim/": "Felgenaufbereitung, Mannheim, Abholung, Bordsteinschaden, Klarlack",
 "felgenveredelung/": "Felgenveredelung, Chromoptik, Candy, Bronze, Spiegelglanz",
 "fahrzeugaufbereitung/": "Fahrzeugaufbereitung, Autoaufbereitung, Innenraum, Politur, Leasingrückgabe",
 "ueber-uns-werkstatt/": "Werkstatt, Autokosmetik, Oppau, Handwerk, Nordring", "kontakt/": "Kontakt, Anfahrt, Werkstatt, Formular, Einschätzung"}
KEYWORDS = {k: v.split(", ") for k, v in KEYWORDS.items()} | {p: s["worte"].split(", ") for p, s in TEXTE.items()}
INHALT, FORMULAR = {}, {"ueber-uns-werkstatt/": "", "kontakt/": "", "felgenveredelung/": "Veredelung", "fahrzeugaufbereitung/": "Ganzes Auto"}
for nr, (p, s) in enumerate(TEXTE.items()):
    FORMULAR[p] = formularwert(s["name"]); INHALT[p] = SB.baue(s, nr, ziel, FORMULAR[p], WA)
    weg = [bereich(p)] + ([LANG.get("Pulverbeschichtung") if "Pulver" in s["name"] else s["name"].removesuffix(" " + s["ort"])] if "ort" in s and p.startswith(tuple(KURZ)) else []) + ["Felgen aufbereiten" if p == "felgenaufbereitung/felgen-aufbereiten/" else s.get("ort", s["name"])]
    anliegen = s["name"].removesuffix(s["ort"]) + "für " + s["ort"] if "ort" in s else s["name"]
    SEITEN[p] = ("", s["titel"], s["text"], weg, anliegen, SB.inline(s["teile"]["Kontakt"][0][0], ziel), SB.inline(" ".join(s["teile"]["Kontakt"][1]), ziel))
    assert len(s["worte"].split(", ")) == 5 and " " not in "".join(s["worte"].split(", ")).replace("Smart Repair", ""), p
    assert 5 <= len(re.findall(r"[\w\-]+", s["h1"])) <= 10, (p, s["h1"])
assert set(SEITEN) == set(ZIEL.values()), set(SEITEN) ^ set(ZIEL.values())
for i in (1, 2): x = [s[i] for s in SEITEN.values()]; assert len(x) == len(set(x)), "Titel oder Beschreibung doppelt"
# Cans Wortspannen je Abschnitt (Leistungs- und Ortsseiten)
WORTE = {"Einleitung": (35, 60), "Beschreibung": (115, 170), "Vorteile": (85, 130), "Ablauf": (115, 170), "Kosten": (55, 100), "Warum": (55, 85), "Einzugsgebiet": (45, 70), "Fragen": (170, 285), "Kontaktaufforderung": (20, 35)}
class Zaehler(HTMLParser):
    """Zählt Wörter je data-teil, ohne Dachzeile, Überschrift h2 und Knöpfe."""
    def __init__(self): super().__init__(); self.offen, self.zahl = [], {}
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag not in ("img", "input", "br", "meta", "link", "path", "source"): self.offen.append((tag, a.get("data-teil"), tag == "h2" or bool({"dach", "knopf"} & set((a.get("class") or "").split()))))
    def handle_startendtag(self, tag, attrs): pass  # <path …/> schließt sich selbst
    def handle_endtag(self, tag):
        while self.offen and self.offen.pop()[0] != tag: pass
    def handle_data(self, d):
        teil = next((t for _, t, _ in self.offen if t), None)
        if teil and not any(x for *_, x in self.offen): self.zahl[teil] = self.zahl.get(teil, 0) + len(re.findall(r"\w[\w\-.,]*", d))
EINFACH = {ZIEL["Übersicht Felgenaufbereitung"], *FEST.values()} # Seiten ohne Cans Abschnittsraster
def einmal(muster, neu, text):
    text, n = re.subn(muster, lambda m: neu, text, count=1, flags=re.S); assert n == 1, muster; return text
stueck = lambda von, bis: t[t.index(von):t.index(bis, t.index(von))]
halle, google = stueck('<figure class="halle">', "</figure>") + "</figure>", stueck('<div class="rand google">', "</section>")
zweifotos = f"""<div class="zwei"><p><b>Diese zwei Fotos reichen</b></p>
    <figure>{SB.stelle("rad-foto-ganz", "Beispiel: ganzes Rad mit silberner Felge")}<figcaption>Das ganze Rad</figcaption></figure>
    <figure>{SB.stelle("rad-foto-nah", "Beispiel: Schramme am Rand derselben Felge")}<figcaption>Der Schaden aus der Nähe</figcaption></figure>
    <a class="knopf gross linie" href="https://wa.me/4917664605068" target="_blank" rel="noopener">{WA}Fotos per WhatsApp schicken</a></div>"""
vierfotos = "".join(f"<figure>{SB.stelle(n, 'Beispielfoto für den Kontakt: ' + alt, *l)}<figcaption>{x}</figcaption></figure>" for n, alt, x, *l in (
    (9120441, "silbernes Auto von der Seite", "Das Auto von der Seite", 100, 100), (9120440, "vordere Ecke desselben Autos", "Die Stelle am Lack", 55, 58, 1.5),
    ("rad-foto-ganz", "ganzes Rad mit silberner Felge", "Das ganze Rad"), ("rad-foto-nah", "Schramme am Rand derselben Felge", "Der Schaden aus der Nähe")))
SPALTENBILD = {"Felgenaufbereitung": (5661690, "Dunkle Felgen im Regal"), "Felgenveredelung": (36202185, "Felgen in verschiedenen Farben an einer Wand"), "Fahrzeugaufbereitung": (32692329, "Grüner Metalliclack im Streiflicht")}
def ortsindex(o, pfad, bilder=True):
    wort = KEYWORDS[pfad][0]; hier = "" if pfad in FEST.values() else bereich(pfad)
    zeile = lambda x: f'<li><a {ziel(x + " " + o)}>{x} {o}</a></li>' if o in ORTSSEITEN.get(x, []) else f"<li><a {ziel(x)}>{html.escape(x)}</a></li>"
    return "".join(f'<details open><summary><h3>{k}</h3></summary>{f'<img loading="lazy" src="{foto(SPALTENBILD[k][0], 900)}" width="900" height="600" alt="{wort if k == hier else k}, Beispielbild: {SPALTENBILD[k][1]}">' if bilder else ''}<ul>{"".join(zeile(LANG.get(x, x)) for x in v)}</ul></details>' for k, v in L.items()) + '<p class="hinweis">Beispielbilder</p>' * bilder
rundgang = stueck('<section class="rundgang"', '<div class="trenner">')
rundgang = einmal(r'<p class="dach">.*?</h2>', '{{WEG}}<h1>Fahrzeugaufbereitung: <em>Was braucht Ihr Auto?</em></h1><p class="ein" data-teil="Einleitung">Tippen Sie auf eine Stelle am Auto oder wählen Sie einen Bereich. Sie sehen, was wir dort machen, und kommen mit einem Klick zur passenden Leistung. Alle 21 Leistungen stehen darunter in einer Liste. Gearbeitet wird in unserer Werkstatt in Oppau.</p>', rundgang)
fehler = []
# Inhaltsverzeichnis „Auf dieser Seite“. Die Klasse wp-block-rank-math-toc-block erkennt Rank Math als Inhaltsverzeichnis
PUNKT = {"Beschreibung": ("leistung", "Leistung"), "Ablauf": ("ablauf", "Ablauf"), "Vorteile": ("vorteile", "Vorteile"), "Kosten": ("kosten", "Kosten"), "Warum": ("werkstatt", "Werkstatt"), "Einzugsgebiet": ("einzugsgebiet", "Einzugsgebiet"), "Fragen": ("fragen", "Fragen")}
def verzeichnis(inhalt):
    vorn, *teile = re.split(r"(?=<section )", inhalt); punkte = []
    for i, x in enumerate(teile):
        eigen = re.search(r' data-punkt="(.+?)"', x); arten = [a for a in re.findall(r'data-teil="(.+?)"', x) if a in PUNKT]
        if eigen: kennung, name = re.sub(r"[^a-z0-9]+", "-", eigen[1].lower()), eigen[1]; x = x.replace(eigen[0], "", 1)
        elif arten: kennung, name = PUNKT["Kosten" if "Kosten" in arten else arten[0]]; name = "Vorteile und Kosten" if {"Kosten", "Vorteile"} <= set(arten) else name
        elif x.startswith('<section class="fragen'): kennung, name = PUNKT["Fragen"]
        else: continue
        assert " id=" not in x[:x.index(">")]; teile[i] = x.replace("<section ", f'<section id="{kennung}" ', 1); punkte.append((kennung, name))
    assert len({k for k, _ in punkte}) == len(punkte) >= 2, punkte
    if 'id="kontakt"' not in inhalt: punkte.append(("kontakt", "Anfragen"))
    liste = "".join(f'<li><a href="#{k}">{n}</a></li>' for k, n in punkte)
    return vorn + teile[0] + f'<nav class="wp-block-rank-math-toc-block ueberblick" aria-label="Auf dieser Seite"><div class="rand"><b>Auf dieser Seite</b><ul>{liste}</ul></div></nav>\n\n' + "".join(teile[1:])
# Strukturierte Daten für Google und KI-Suchen. Nur belegte Angaben, keine Bewertungssterne, Öffnungszeiten erst nach Bestätigung
ohne = lambda x: html.unescape(re.sub(r"<[^>]+>", "", x)).replace("\u00ad", "").strip()
FIRMA = {"@type": "AutomotiveBusiness", "@id": DOMAIN + "#betrieb", "name": "HC-Autokosmetik", "url": DOMAIN, "telephone": "+49 176 64605068", "email": "info@hc-autokosmetik.de", "image": DOMAIN + "bilder/vorschau.jpg", "logo": DOMAIN + "wp-content/uploads/2026/12/weiss-rot-scaled.png",
 "description": "Fahrzeugaufbereitung, Felgenaufbereitung und Felgenveredelung in Ludwigshafen-Oppau.", "address": {"@type": "PostalAddress", "streetAddress": "Nordring 48", "postalCode": "67069", "addressLocality": "Ludwigshafen-Oppau", "addressRegion": "Rheinland-Pfalz", "addressCountry": "DE"},
 "hasMap": "https://www.google.com/maps?cid=16977670567434882055", "areaServed": [{"@type": "City", "name": o} for o in ORTE], "sameAs": ["https://www.instagram.com/hcautokosmetik/", "https://www.tiktok.com/@hc.autokosmetik"], "knowsAbout": [LANG.get(x, x) for v in L.values() for x in v]}
def daten(pfad, titel, text, inhalt, weg, leistung, ort):
    u = DOMAIN + pfad; fragen = [(ohne(f), ohne(a)) for f, a in re.findall(r"<details><summary>(.+?)</summary><p>(.+?)</p></details>", inhalt, re.S) if "[ERGÄNZEN" not in a]
    g = [FIRMA, {"@type": "WebSite", "@id": DOMAIN + "#webseite", "url": DOMAIN, "name": "HC-Autokosmetik", "inLanguage": "de-DE", "publisher": {"@id": DOMAIN + "#betrieb"}},
         {"@type": {"ueber-uns-werkstatt/": "AboutPage", "kontakt/": "ContactPage"}.get(pfad, "WebPage"), "@id": u + "#seite", "url": u, "name": titel, "description": text, "inLanguage": "de-DE", "isPartOf": {"@id": DOMAIN + "#webseite"}, "about": {"@id": u + "#leistung" if leistung else DOMAIN + "#betrieb"}}]
    if weg: g.append({"@type": "BreadcrumbList", "@id": u + "#pfad", "itemListElement": [{"@type": "ListItem", "position": i, "name": n, "item": DOMAIN + a} for i, (n, a) in enumerate([("Startseite", ""), *weg], 1)]}); g[2]["breadcrumb"] = {"@id": u + "#pfad"}
    if leistung: g.append({"@type": "Service", "@id": u + "#leistung", "name": leistung, "serviceType": leistung.removesuffix(f" für {ort}"), "description": text, "url": u, "provider": {"@id": DOMAIN + "#betrieb"}, "areaServed": [{"@type": "City", "name": o} for o in ([ort] if ort else ORTE)]})
    if fragen: g.append({"@type": "FAQPage", "@id": u + "#fragen", "mainEntity": [{"@type": "Question", "name": f, "acceptedAnswer": {"@type": "Answer", "text": a}} for f, a in fragen]})
    j = json.dumps({"@context": "https://schema.org", "@graph": g}, ensure_ascii=False, separators=(",", ":")); assert "[ERGÄNZEN" not in j + titel + text and "</" not in j, pfad
    zeilen = {"og:type": "website", "og:locale": "de_DE", "og:site_name": "HC-Autokosmetik", "og:title": titel, "og:description": text, "og:url": u, "og:image": DOMAIN + "bilder/vorschau.jpg", "og:image:width": "1200", "og:image:height": "630"}
    return f'<link rel="canonical" href="{u}">\n' + "\n".join(f'<meta property="{k}" content="{html.escape(v)}">' for k, v in zeilen.items()) + f'\n<meta name="twitter:card" content="summary_large_image">\n<script type="application/ld+json">{j}</script>'
SICHTBAR = "index, follow, max-image-preview:large, max-snippet:-1"
OHNE_SUCHE = {"impressum/", "datenschutz/", "404.html"}
robots = lambda p: ("noindex, follow" if p in OHNE_SUCHE else SICHTBAR) if LIVE else "noindex, nofollow"
def pruefe(pfad, titel, text, s):
    """Regeln aus dem Rank-Math-Test, die ohne WordPress prüfbar sind. Punkte misst rankmath.mjs"""
    if not KEYWORDS.get(pfad): return
    m = s[s.index("<main"):s.index("</main>")]; wort = KEYWORDS[pfad][0].lower(); alles = ohne(re.sub(r"<form.*?</form>", "", m, flags=re.S)).lower()
    for was, ok in {"Titel": wort in titel.lower()[:30 + len(wort)], "Beschreibung": wort in text.lower(), "Zwischenüberschrift": any(wort in ohne(h).lower() for h in re.findall(r"<h[2-6].*?</h[2-6]>", m, re.S)), "Bildtext": any(wort in a.lower() for a in re.findall(r'alt="(.*?)"', m)), "Adresse bis 75 Zeichen": len(DOMAIN + pfad) <= 75, "Zahl im Titel": not pfad or bool(re.search(r"\d", titel))}.items():
        if not ok: fehler.append(f"/{pfad} {wort}: fehlt in {was}")
    fehler.extend(f"/{pfad} Keyword {w} fehlt im Text" for w in KEYWORDS[pfad] if w.lower() not in alles)
for pfad, (datei, titel, text, weg, anliegen, frage, satz) in SEITEN.items():
    assert len(titel) <= 60 and len(text) <= 160, (pfad, len(titel), len(text))
    kopf, kontakt, fuss = t[:t.index("<main")], stueck('<section class="kontakt"', "</main>"), t[t.index("</main>"):]
    kopf = einmal(r"<title>.*?</title>", f"<title>{titel}</title>", kopf)
    kopf = einmal(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{text}">', kopf)
    kopf = einmal(r"<!-- Ladeanimation.*?</script>\n", "", kopf); kopf = einmal(r'<div class="lader".*?(?=<a class="sprung")', "", kopf)
    kontakt = "" if pfad in OHNE_FORMULAR else einmal(r"<h2>.*?</h2>\s*<p>.*?</p>", f'<h2>{frage}</h2>\n    <p data-teil="Kontaktaufforderung">{satz}</p>', kontakt)
    inhalt = INHALT.get(pfad) or (W / "seiten" / f"{datei}.html").read_text(encoding="utf8")
    krumen = "".join(f'<li><a {ziel(w if i else "Übersicht " + w)}>{w}</a></li>' if i < len(weg) - 1 else f'<li aria-current="page">{w}</li>' for i, w in enumerate(weg))
    for k, v in {"{{RUNDGANG}}": rundgang, "{{WAND}}": wand, "{{INSTA}}": INSTAGRAM, "{{VIERFOTOS}}": vierfotos, "{{WEG}}": f'<nav class="krumen" aria-label="Pfad"><ol><li><a href="./">Startseite</a></li>{krumen}</ol></nav>', "{{HALLE}}": halle, "{{GOOGLE}}": google, "{{ZWEIFOTOS}}": zweifotos, "{{WA}}": WA, "{{KARTE}}": SB.karte(ORTE, True)}.items(): inhalt = inhalt.replace(k, v)
    inhalt = re.sub(r"\{\{ORTSLISTE:(.*?)\}\}", lambda m: ortsindex(m[1], pfad, False), inhalt)
    inhalt = re.sub(r"\{\{INDEX:(.*?)\}\}", lambda m: ortsindex(m[1], pfad), inhalt)
    inhalt = re.sub(r"\{\{ORTSLINKS:(.+?)\}\}", lambda m: "".join(f'<a {ziel(m[1] + " " + o)} aria-label="{m[1]} {o}">{o}</a>' for o in ORTSSEITEN[m[1]]), inhalt)
    inhalt = re.sub(r'data-l="(.+?)"', lambda m: ziel(m[1]), inhalt); assert "{{" not in inhalt, pfad
    if pfad == "kontakt/": # hier steht das Formular oben und trägt die Hauptüberschrift
        inhalt, kontakt = einmal(r'<p class="dach">.*?</h2>', f'<nav class="krumen" aria-label="Pfad"><ol><li><a href="./">Startseite</a></li>{krumen}</ol></nav><h1><strong>Kontakt zu <em>HC-Autokosmetik</em> in Ludwigshafen-Oppau</strong></h1>', kontakt.replace("<h3>Kurz anfragen</h3>", "<h2>Kurz anfragen</h2>")), inhalt
    if pfad == "kontakt/": inhalt, kontakt = verzeichnis(f"{inhalt}\n{kontakt}"), ""
    elif pfad not in OHNE_FORMULAR: inhalt = verzeichnis(inhalt)
    adressen = [(w, ZIEL[w if i else "Übersicht " + w]) if i < len(weg) - 1 else (w, pfad) for i, w in enumerate(weg)]
    kopf = kopf.replace("{{SEO}}", "" if pfad == "404.html" else daten(pfad, titel, text, inhalt, adressen, anliegen if pfad in TEXTE or datei in ("cnc-glanzdrehen", "mannheim") else "", TEXTE.get(pfad, {}).get("ort", "Mannheim" if datei == "mannheim" else ""))).replace("{{ROBOTS}}", robots(pfad))
    s = f'{kopf}<main id="inhalt" data-leistung="{FORMULAR.get(pfad, "Felgen")}" data-anliegen="{anliegen}">\n{inhalt}\n{kontakt}{fuss}'
    if pfad in OHNE_FORMULAR: s = s.replace('href="#kontakt"', 'href="kontakt/#kontakt"')
    z = Zaehler(); z.feed(s)
    fehler += [f"{pfad} {k}: {w} Wörter, soll {WORTE[k]}" for k, w in z.zahl.items() if not WORTE[k][0] <= w <= WORTE[k][1]]
    if pfad not in EINFACH and not (z.zahl.keys() == WORTE.keys() and 770 <= sum(z.zahl.values()) <= 1230): fehler.append(f"{pfad} zusammen {sum(z.zahl.values())}, fehlt {WORTE.keys() - z.zahl.keys()}")
    pruefe(pfad, titel, text, s)
    # Links zur Startseite und alle eigenen Dateien relativ, damit die Seite auch in einem Unterordner läuft
    hoch = WURZEL if pfad == "404.html" else "../" * pfad.count("/")
    s = s.replace(f'href="{pfad}"', f'href="{pfad}" aria-current="page"')
    s = re.sub(r'(href|src)="(?=(?:bilder|css|js|schrift|felgenaufbereitung|felgenveredelung|fahrzeugaufbereitung|cnc-glanzdrehen-[a-z]+|pulverbeschichtung-[a-z]+|keramikversiegelung-[a-z]+|ueber-uns-werkstatt|kontakt|impressum|datenschutz)/)', rf'\1="{hoch}', s); s = re.sub(r'(srcset="|webp \d+w, )bilder/', rf'\1{hoch}bilder/', s); s = re.sub(r'href="\./(?=[#"])', f'href="{hoch}', s)
    datei = W.parent / (pfad if pfad == "404.html" else pfad + "index.html"); datei.parent.mkdir(parents=True, exist_ok=True); datei.write_text(s, encoding="utf8", newline="\n")
# Startseite
titel, text = html.unescape(re.search(r"<title>(.*?)</title>", t)[1]), re.search(r'<meta name="description" content="([^"]*)">', t)[1]; assert len(titel) <= 60 and len(text) <= 160
start = t.replace("{{SEO}}", daten("", titel, text, t[t.index("<main"):], [], "", "")).replace("{{ROBOTS}}", robots("")); pruefe("", titel, text, start); assert "{{" not in start
(W.parent / "index.html").write_text(start, encoding="utf8", newline="\n")
# Sitemap, robots.txt und llms.txt gelten für die eigene Domain und wirken erst dort
offen = [""] + [p for p in SEITEN if p not in OHNE_SUCHE]
schreib = lambda n, x: (W.parent / n).write_text(x, encoding="utf8", newline="\n")
schreib("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"<url><loc>{DOMAIN}{p}</loc></url>\n" for p in offen) + "</urlset>\n")
KI = "GPTBot OAI-SearchBot ChatGPT-User ClaudeBot Claude-User Claude-SearchBot PerplexityBot Perplexity-User Google-Extended Applebot-Extended CCBot meta-externalagent Bingbot Googlebot".split()
schreib("robots.txt", "# Suchmaschinen und KI-Suchen dürfen alles lesen\n" + "".join(f"User-agent: {b}\n" for b in ["*", *KI]) + f"Allow: /\nDisallow: /werkzeug/\n\nSitemap: {DOMAIN}sitemap.xml\n")
def abschnitt(name, pfade): return f"\n## {name}\n\n" + "".join(f"- [{'Übersicht ' * (p in [ZIEL['Übersicht ' + k] for k in L]) + (SEITEN[p][4] or SEITEN[p][3][-1])}]({DOMAIN}{p}): {SEITEN[p][2]}\n" for p in pfade)
ortsseiten = [p for p in SEITEN if "ort" in TEXTE.get(p, {})] + [ZIEL["Felgenaufbereitung Mannheim"]]
schreib("llms.txt", f"""# HC-Autokosmetik

> Werkstatt für Fahrzeugaufbereitung, Felgenaufbereitung und Felgenveredelung im Nordring 48, 67069 Ludwigshafen-Oppau.

- Telefon und WhatsApp: 0176 64605068
- E-Mail: info@hc-autokosmetik.de
- Einzugsgebiet: {", ".join(ORTE)}
- Abmontierte Felgen werden abgeholt, Fahrzeuge bringen Kunden in die Werkstatt.
- Preise: Einschätzung nach Foto, festes Angebot nach Besichtigung.
""" + "".join(abschnitt(k, [p for p in SEITEN if p not in FEST.values() and p not in ortsseiten and bereich(p) == k and p != ZIEL["Übersicht " + k]] + [ZIEL["Übersicht " + k]]) for k in L) + abschnitt("Seiten für einzelne Orte", ortsseiten) + abschnitt("Betrieb", [ZIEL["Über uns"], ZIEL["Kontakt"]]))
assert "[ERGÄNZEN" not in (W.parent / "llms.txt").read_text(encoding="utf8")
# Ordner von Seiten, die es unter dieser Adresse nicht mehr gibt
for d in [x for k in ("felgenaufbereitung", "felgenveredelung", "fahrzeugaufbereitung", "ueber-uns", "cnc-*", "pulver*", "keramik*") for w in W.parent.glob(k) for x in w.rglob("index.html")]:
    if d.parent.relative_to(W.parent).as_posix() + "/" not in SEITEN: d.unlink(); [x.rmdir() for x in (d.parent, d.parent.parent) if x != W.parent and not any(x.iterdir())]
assert not fehler, "\n" + "\n".join(fehler)
(W / "seiten.json").write_text(json.dumps({p: {"anliegen": s[4], "leistung": FORMULAR.get(p, "Felgen"), "weg": len(s[3]) + 1, "raster": p not in EINFACH, "worte": KEYWORDS.get(p, [])} for p, s in SEITEN.items()} | {"": {"worte": KEYWORDS[""]}}, ensure_ascii=False, indent=1), encoding="utf8", newline="\n")
print("Startseite und", len(SEITEN), "Unterseiten gebaut", f"| größte Ähnlichkeit {SB.aehnlich(TEXTE):.1%}")
