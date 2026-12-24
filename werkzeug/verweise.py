"""Prüft alle gebauten Seiten ohne Netz: tote Verweise, Sprungmarken, fehlende Dateien, doppelte IDs, leere Knöpfe. Aufruf: python werkzeug/verweise.py"""
import re, sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urldefrag

W = Path(__file__).resolve().parents[1]
class Seite(HTMLParser):
    def __init__(s): super().__init__(); s.ids, s.ziele, s.offen, s.leer = [], [], [], []
    def handle_starttag(s, tag, a):
        a = dict(a)
        if "id" in a: s.ids.append(a["id"])
        s.ziele += [a[k] for k in ("href", "src", "poster") if a.get(k) is not None]
        s.ziele += [x.split()[0] for x in (a.get("srcset") or "").split(", ") if x]
        if tag in ("a", "button"): s.offen.append([tag, bool(a.get("aria-label")), a.get("href", "")])
        if tag == "img" and s.offen and a.get("alt"): s.offen[-1][1] = True
    def handle_data(s, t):
        if s.offen and t.strip(): s.offen[-1][1] = True
    def handle_endtag(s, tag):
        if s.offen and s.offen[-1][0] == tag:
            _, name, ziel = s.offen.pop()
            if not name: s.leer.append(ziel or tag)
seiten = {}
for f in [W / "index.html", *W.glob("*/index.html"), *W.glob("*/*/index.html")]:
    if {"werkzeug", "wordpress"} & set(f.relative_to(W).parts): continue
    s = Seite(); s.feed(f.read_text(encoding="utf8")); seiten[f] = s
fehler = []
for f, s in seiten.items():
    basis = re.search(r'<base href="(.*?)"', f.read_text(encoding="utf8")); wo = f.parent if not basis else W
    n = f.relative_to(W).parent.as_posix()
    fehler += [f"{n}: doppelte ID {i}" for i in {i for i in s.ids if s.ids.count(i) > 1}] + [f"{n}: Verweis ohne Namen {z}" for z in s.leer]
    for z in set(s.ziele):
        if re.match(r"[a-z]+:|//", z): continue
        pfad, marke = urldefrag(z); pfad = unquote(pfad.split("?")[0]); d = (wo / pfad).resolve() if pfad else f
        if d.is_dir(): d /= "index.html"
        if not d.exists(): fehler.append(f"{n}: tot {z}")
        elif marke and d in seiten and marke not in seiten[d].ids: fehler.append(f"{n}: Sprungmarke fehlt {z}")
print(len(seiten), "Seiten,", sum(len(s.ziele) for s in seiten.values()), "Verweise geprüft,", len(fehler), "Fehler"); print("\n".join(sorted(fehler)[:40])); sys.exit(bool(fehler))
