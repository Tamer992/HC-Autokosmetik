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
 "Wäsche": (28995189, "50% 50%", "46% 71%", "Schmutz lösen wir von Hand. Trockeneis reinigt auch dort, wo kein Wasser hin darf.", ["Handwäsche und Außenreinigung","Trockeneisreinigung"]),
 "Lack": (32692329, "50% 60%", "71% 61%", "Stumpfer Lack und feine Kratzer werden maschinell auspoliert. Danach spiegelt die Fläche wieder.", ["Lackaufbereitung","Fahrzeugpolitur","Lackkratzerentfernung"]),
 "Versiegelung": (17216297, "50% 50%", "78% 61%", "Eine Schutzschicht auf dem Lack. Wasser perlt ab, Schmutz haftet schlechter.", ["Lackversiegelung","Keramikversiegelung","Neuwagenversiegelung"]),
 "Dellen und Kratzer": (6873177, "50% 50%", "22% 61%", "Unter Lichtstreifen wird jede Delle sichtbar. Kleine Schäden beheben wir gezielt an der Stelle.", ["Smart Repair","Dellenentfernung"]),
 "Scheiben": (20036216, "50% 40%", "34.5% 54.6%", "Folie an den hinteren Scheiben hält Sonne und Blicke ab.", ["Scheibenfolierung und Tönung"]),
 "Innenraum": (17791133, "50% 50%", "47% 54%", "Polster, Teppich, Lüftung und jede Fuge. Auch um Tierhaare und Gerüche kümmern wir uns.", ["Innenraumreinigung","Polster- und Sitzreinigung","Tierhaarentfernung","Geruchsbeseitigung und Ozon","Dampfreinigung","Klimaanlagenreinigung"]),
 "Leder": (10316820, "50% 40%", "50% 55%", "Leder wird gereinigt und gepflegt, damit es sauber, matt und weich bleibt.", ["Lederreinigung und Lederpflege"]),
}
assert sorted(x for a in AUTO.values() for x in a[4]) == sorted(L["Fahrzeugaufbereitung"])
li = lambda v: "".join(f'<li><a href="#" data-folgt>{html.escape(x)}</a></li>' for x in v)
SPALTEN = [("Ganzes Auto", "Wäsche"), ("Lack", "Versiegelung"), ("Dellen und Kratzer", "Scheiben", "Leder"), ("Innenraum",)]
assert sorted(sum(SPALTEN, ())) == sorted(AUTO)
gruppen = "".join("<div>" + "".join(f"<b>{k}</b><ul>{li(AUTO[k][4])}</ul>" for k in s) + "</div>" for s in SPALTEN)
nav = "".join(f'<li class="hat"><a href="#" data-folgt aria-haspopup="true">{k}</a><div class="klapp{" breit" if len(v) > 10 else ""}">{gruppen if len(v) > 10 else f"<ul>{li(v)}</ul>"}</div></li>' for k, v in L.items())
foto = lambda n, b: f"https://images.pexels.com/photos/{n}/pexels-photo-{n}.jpeg?auto=compress&cs=tinysrgb&w={b}"
szenen = "".join(f'<img class="szene" data-b="{k}" src="{foto(a[0], 1920)}" srcset="{foto(a[0], 1100)} 1100w, {foto(a[0], 1920)} 1920w" sizes="100vw" style="object-position:{a[1]}" alt="" loading="lazy">' for k, a in AUTO.items() if a[0])
punkte = "".join(f'<label for="b{i}" style="left:{a[2].split()[0]};top:{a[2].split()[1]}"><span>{k}</span></label>' for i, (k, a) in enumerate(AUTO.items()) if k in ("Wäsche", "Lack", "Scheiben", "Innenraum", "Dellen und Kratzer"))
wahl = "".join(f'<label><input type="radio" name="b" id="b{i}" value="{k}" data-ziel="{a[2]}" data-text="{a[3]}" data-leistungen="{"|".join(a[4])}"{" checked" if not i else ""}><span>{k}</span></label>' for i, (k, a) in enumerate(AUTO.items()))
mobil = "".join(f'<details name="m"><summary>{k}</summary><ul>{li(v)}</ul></details>' for k, v in L.items())
index = "".join(f'<details open><summary><h3>{k}</h3></summary><ul>{li(v)}</ul></details>' for k, v in L.items())
# Stand des Google-Profils, vor dem Live-Gang prüfen. Note, „alle mit fünf Sternen“ und Themen stehen in vorlage.html
BEWERTUNGEN, STAND = 20, "24. Dezember 2026"
WA = '''<svg width="24" height="24" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M17.472 14.382c-.297-.149-1.758-.867-2.03-.967-.273-.099-.471-.148-.67.15-.197.297-.767.966-.94 1.164-.173.199-.347.223-.644.075-.297-.15-1.255-.463-2.39-1.475-.883-.788-1.48-1.761-1.653-2.059-.173-.297-.018-.458.13-.606.134-.133.298-.347.446-.52.149-.174.198-.298.298-.497.099-.198.05-.371-.025-.52-.075-.149-.669-1.612-.916-2.207-.242-.579-.487-.5-.669-.51-.173-.008-.371-.01-.57-.01-.198 0-.52.074-.792.372-.272.297-1.04 1.016-1.04 2.479 0 1.462 1.065 2.875 1.213 3.074.149.198 2.096 3.2 5.077 4.487.709.306 1.262.489 1.694.625.712.227 1.36.195 1.871.118.571-.085 1.758-.719 2.006-1.413.248-.694.248-1.289.173-1.413-.074-.124-.272-.198-.57-.347m-5.421 7.403h-.004a9.87 9.87 0 01-5.031-1.378l-.361-.214-3.741.982.998-3.648-.235-.374a9.86 9.86 0 01-1.51-5.26c.001-5.45 4.436-9.884 9.888-9.884 2.64 0 5.122 1.03 6.988 2.898a9.825 9.825 0 012.893 6.994c-.003 5.45-4.437 9.884-9.885 9.884m8.413-18.297A11.815 11.815 0 0012.05 0C5.495 0 .16 5.335.157 11.892c0 2.096.547 4.142 1.588 5.945L.057 24l6.305-1.654a11.882 11.882 0 005.683 1.448h.005c6.554 0 11.89-5.335 11.893-11.893a11.821 11.821 0 00-3.48-8.413z"/></svg>'''
INSTAGRAM = '<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.1" aria-hidden="true"><rect x="2" y="2" width="20" height="20" rx="5.8"/><circle cx="12" cy="12" r="4.7"/><circle cx="17.7" cy="6.3" r="1.3" fill="currentColor" stroke="none"/></svg>'
TELEFON = '<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72c.13.96.36 1.9.7 2.81a2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45c.91.34 1.85.57 2.81.7A2 2 0 0 1 22 16.92z"/></svg>'
TIKTOK = '<svg width="24" height="24" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12.525.02c1.31-.02 2.61-.01 3.91-.02.08 1.53.63 3.09 1.75 4.17 1.12 1.11 2.7 1.62 4.24 1.79v4.03c-1.44-.05-2.89-.35-4.2-.97-.57-.26-1.1-.59-1.62-.93-.01 2.92.01 5.84-.02 8.75-.08 1.4-.54 2.79-1.35 3.94-1.31 1.92-3.58 3.17-5.91 3.21-1.43.08-2.86-.31-4.08-1.03-2.02-1.19-3.44-3.37-3.65-5.71-.02-.5-.03-1-.01-1.49.18-1.9 1.12-3.72 2.58-4.96 1.66-1.44 3.98-2.13 6.15-1.72.02 1.48-.04 2.96-.04 4.44-.99-.32-2.15-.23-3.02.37-.63.41-1.11 1.04-1.36 1.75-.21.51-.15 1.07-.14 1.61.24 1.64 1.82 3.02 3.5 2.87 1.12-.01 2.19-.66 2.77-1.61.19-.33.4-.67.41-1.06.1-1.79.06-3.57.07-5.36.01-4.03-.01-8.05.02-12.07z"/></svg>'
netz = "".join(f'<a href="{u}" target="_blank" rel="noopener" aria-label="{n}">{s}</a>' for n, u, s in [("WhatsApp", "https://wa.me/4917664605068", WA), ("Instagram", "https://www.instagram.com/hcautokosmetik/", INSTAGRAM), ("TikTok", "https://www.tiktok.com/@hc.autokosmetik", TIKTOK)])
t = (W / "vorlage.html").read_text(encoding="utf8")
for k, v in {"{{NAV}}": nav, "{{MOBIL}}": mobil, "{{INDEX}}": index, "{{SZENEN}}": szenen, "{{PUNKTE}}": punkte, "{{BEREICHE}}": wahl, "{{NETZ}}": netz, "{{WA}}": WA, "{{TEL}}": TELEFON, "{{ANZAHL}}": str(BEWERTUNGEN), "{{STAND}}": STAND}.items():
    assert k in t; t = t.replace(k, v)
(W.parent / "index.html").write_text(t, encoding="utf8", newline="\n")
print("index.html gebaut")
