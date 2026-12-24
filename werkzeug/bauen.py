"""Baut index.html aus den Leistungslisten. Aufruf: python werkzeug/bauen.py"""
import pathlib, html
W = pathlib.Path(__file__).parent
L = {
 "Felgenaufbereitung": ["Felgenaufbereitung","Felgeninstandsetzung","Bordsteinschäden","CNC-Glanzdrehen","Felgenkratzer entfernen","Felgen entlacken","Felgen-Abholservice"],
 "Felgenveredelung": ["Pulverbeschichtung","Chromoptik","Candy-Farben","Hochglanzverdichtung","Keramikversiegelung für Felgen","Pulverbeschichtung von Motorradteilen","Pulverbeschichtung von Kleinteilen","Entlackung von Teilen bis 1 m²"],
 "Fahrzeugaufbereitung": ["Fahrzeugaufbereitung","Lackaufbereitung","Fahrzeugpolitur","Lackkratzerentfernung","Lackversiegelung","Keramikversiegelung","Innenraumreinigung","Lederreinigung und Lederpflege","Polster- und Sitzreinigung","Tierhaarentfernung","Geruchsbeseitigung und Ozon","Trockeneisreinigung","Dampfreinigung","Handwäsche und Außenreinigung","Klimaanlagenreinigung","Smart Repair","Dellenentfernung","Scheibenfolierung und Tönung","Leasingrückgabe","Neuwagenversiegelung","Autohäuser und Gewerbekunden"],
}
assert [len(v) for v in L.values()] == [7, 8, 21]
# Bereich: Foto, Bildmitte, Zielpunkt der Kamera am ganzen Auto, Satz, Leistungen
AUTO = {
 "Ganzes Auto": (0, "", "50% 50%", "Komplett von außen nach innen, auch vor Leasingrückgabe oder Verkauf.", ["Fahrzeugaufbereitung","Leasingrückgabe","Autohäuser und Gewerbekunden"]),
 "Wäsche": (28995189, "50% 50%", "62% 71%", "Schmutz lösen wir von Hand. Trockeneis reinigt auch dort, wo kein Wasser hin darf.", ["Handwäsche und Außenreinigung","Trockeneisreinigung"]),
 "Lack": (32692329, "50% 60%", "87% 58%", "Stumpfer Lack und feine Kratzer werden maschinell auspoliert. Danach spiegelt die Fläche wieder.", ["Lackaufbereitung","Fahrzeugpolitur","Lackkratzerentfernung"]),
 "Versiegelung": (17216297, "50% 50%", "72% 55%", "Eine Schutzschicht auf dem Lack. Wasser perlt ab, Schmutz haftet schlechter.", ["Lackversiegelung","Keramikversiegelung","Neuwagenversiegelung"]),
 "Dellen und Kratzer": (6873177, "50% 50%", "46% 62%", "Unter Lichtstreifen wird jede Delle sichtbar. Kleine Schäden beheben wir gezielt an der Stelle.", ["Smart Repair","Dellenentfernung"]),
 "Scheiben": (20036216, "50% 40%", "45% 47%", "Folie an den hinteren Scheiben hält Sonne und Blicke ab.", ["Scheibenfolierung und Tönung"]),
 "Innenraum": (17791133, "50% 50%", "56% 47%", "Polster, Teppich, Lüftung und jede Fuge. Auch um Tierhaare und Gerüche kümmern wir uns.", ["Innenraumreinigung","Polster- und Sitzreinigung","Tierhaarentfernung","Geruchsbeseitigung und Ozon","Dampfreinigung","Klimaanlagenreinigung"]),
 "Leder": (10316820, "50% 40%", "50% 48%", "Leder wird gereinigt und gepflegt, damit es sauber, matt und weich bleibt.", ["Lederreinigung und Lederpflege"]),
}
assert sorted(x for a in AUTO.values() for x in a[4]) == sorted(L["Fahrzeugaufbereitung"])
li = lambda v: "".join(f'<li><a href="#" data-folgt>{html.escape(x)}</a></li>' for x in v)
SPALTEN = [("Ganzes Auto", "Wäsche"), ("Lack", "Versiegelung"), ("Dellen und Kratzer", "Scheiben", "Leder"), ("Innenraum",)]
assert sorted(sum(SPALTEN, ())) == sorted(AUTO)
gruppen = "".join("<div>" + "".join(f"<b>{k}</b><ul>{li(AUTO[k][4])}</ul>" for k in s) + "</div>" for s in SPALTEN)
nav = "".join(f'<li class="hat"><a href="#" data-folgt aria-haspopup="true">{k}</a><div class="klapp{" breit" if len(v) > 10 else ""}">{gruppen if len(v) > 10 else f"<ul>{li(v)}</ul>"}</div></li>' for k, v in L.items())
foto = lambda n, b: f"https://images.pexels.com/photos/{n}/pexels-photo-{n}.jpeg?auto=compress&cs=tinysrgb&w={b}"
szenen = "".join(f'<img class="szene" data-b="{k}" src="{foto(a[0], 1920)}" style="object-position:{a[1]}" alt="" loading="lazy">' for k, a in AUTO.items() if a[0])
punkte = "".join(f'<label for="b{i}" style="left:{a[2].split()[0]};top:{a[2].split()[1]}"><span>{k}</span></label>' for i, (k, a) in enumerate(AUTO.items()) if k in ("Wäsche", "Lack", "Scheiben", "Innenraum", "Dellen und Kratzer"))
wahl = "".join(f'<label><input type="radio" name="b" id="b{i}" value="{k}" data-ziel="{a[2]}" data-text="{a[3]}" data-leistungen="{"|".join(a[4])}"{" checked" if not i else ""}><span>{k}</span></label>' for i, (k, a) in enumerate(AUTO.items()))
mobil = "".join(f'<details name="m"><summary>{k}</summary><ul>{li(v)}</ul></details>' for k, v in L.items())
index = "".join(f'<details open><summary><h3>{k}</h3></summary><ul>{li(v)}</ul></details>' for k, v in L.items())
# Stand des Google-Profils, alle Bewertungen mit fünf Sternen. Kommt eine mit weniger dazu, stimmt die Überschrift nicht mehr
BEWERTUNGEN, STAND = 20, "24. Dezember 2026"
sterne = "".join(f'<i style="--n:{n}"></i>' for n in range(BEWERTUNGEN))
t = (W / "vorlage.html").read_text(encoding="utf8")
for k, v in {"{{NAV}}": nav, "{{MOBIL}}": mobil, "{{INDEX}}": index, "{{SZENEN}}": szenen, "{{PUNKTE}}": punkte, "{{BEREICHE}}": wahl, "{{STERNE}}": sterne, "{{ANZAHL}}": str(BEWERTUNGEN), "{{SUMME}}": str(BEWERTUNGEN * 5), "{{STAND}}": STAND}.items():
    assert k in t; t = t.replace(k, v)
(W.parent / "index.html").write_text(t, encoding="utf8", newline="\n")
print("index.html gebaut")
