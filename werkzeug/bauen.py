"""Baut index.html aus den Leistungslisten. Aufruf: python werkzeug/bauen.py"""
import pathlib, html
W = pathlib.Path(__file__).parent
L = {
 "Felgenaufbereitung": ["Felgenaufbereitung","Felgeninstandsetzung","Bordsteinschäden","CNC-Glanzdrehen","Felgenkratzer entfernen","Felgen entlacken","Felgen-Abholservice"],
 "Felgenveredelung": ["Pulverbeschichtung","Chromoptik","Candy-Farben","Hochglanzverdichtung","Keramikversiegelung für Felgen","Pulverbeschichtung von Motorradteilen","Pulverbeschichtung von Kleinteilen","Entlackung von Teilen bis 1 m²"],
 "Fahrzeugaufbereitung": ["Fahrzeugaufbereitung","Lackaufbereitung","Fahrzeugpolitur","Lackkratzerentfernung","Lackversiegelung","Keramikversiegelung","Innenraumreinigung","Lederreinigung und Lederpflege","Polster- und Sitzreinigung","Tierhaarentfernung","Geruchsbeseitigung und Ozon","Trockeneisreinigung","Dampfreinigung","Handwäsche und Außenreinigung","Klimaanlagenreinigung","Smart Repair","Dellenentfernung","Scheibenfolierung und Tönung","Leasingrückgabe","Neuwagenversiegelung","Autohäuser und Gewerbekunden"],
}
assert [len(v) for v in L.values()] == [7, 8, 21]
li = lambda v: "".join(f'<li><a href="#" data-folgt>{html.escape(x)}</a></li>' for x in v)
nav = "".join(f'<li class="hat"><a href="#" data-folgt aria-haspopup="true">{k}</a><div class="klapp{" breit" if len(v) > 10 else ""}"><ul>{li(v)}</ul></div></li>' for k, v in L.items())
mobil = "".join(f'<details name="m"><summary>{k}</summary><ul>{li(v)}</ul></details>' for k, v in L.items())
index = "".join(f'<details open><summary><h3>{k}</h3></summary><ul>{li(v)}</ul></details>' for k, v in L.items())
raeder = "".join(f'<div class="rad3d" style="--i:{i}">{"<i></i>"*7}<img src="bilder/felge-{f}.webp" width="955" height="955" alt="" loading="lazy"></div>' for i, f in enumerate(["stumpf", "entlackt", "glanzgedreht", "candy-rot"]))
t = (W / "vorlage.html").read_text(encoding="utf8")
for k, v in {"{{NAV}}": nav, "{{MOBIL}}": mobil, "{{INDEX}}": index, "{{RAEDER}}": raeder}.items():
    assert k in t; t = t.replace(k, v)
(W.parent / "index.html").write_text(t, encoding="utf8", newline="\n")
print("index.html gebaut")
