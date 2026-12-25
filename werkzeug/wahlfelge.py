"""Berechnet die Felge von vorn (Quelle: bilder/rad-blank.webp) in sieben Zuständen für Wähler, Übersichten und Unterseiten.
Aufruf: python werkzeug/wahlfelge.py  ->  bilder/wahl-*.webp"""
import pathlib, sys
import cv2, numpy as np
from PIL import Image
B = pathlib.Path(__file__).parent.parent / "bilder"
S, M = 1400, 700  # Arbeitsgröße, Mitte
quelle = Image.open(B / "rad-blank.webp").convert("L"); k = quelle.width / 1024
X, Y, R = 512 * k, 515 * k, 392 * k  # Nabe und Radius in der Quelle
q = np.asarray(quelle.crop((round(X-R), round(Y-R), round(X+R), round(Y+R))).resize((S, S), Image.LANCZOS), np.float32) / 255
def dreh(a, w): return cv2.warpAffine(a, cv2.getRotationMatrix2D((M-.5, M-.5), w, 1), (S, S), flags=cv2.INTER_CUBIC)
# Die Felge ist fünffach drehbar und spiegelbar: Der Median aus zehn Lagen nimmt Rauschen und Seitenlicht heraus
m = np.median([dreh(a, 72 * i) for i in range(5) for a in (q, q[:, ::-1])], 0).astype(np.float32)
weich = lambda a, s: cv2.GaussianBlur(a, (0, 0), s)
licht = np.clip(weich(q, 22) / (weich(m, 22) + .02), .7, 1.35)  # das echte Licht, ohne Rauschen

# Taschen zwischen den Speichen, von Hand auf dem Median gezeichnet (Maß 1000 x 1000), der Rest ist die Vorderfläche
bolzen = [(500 + 31 * np.sin(np.radians(w)), 389 - 31 * np.cos(np.radians(w))) for w in range(95, 181, 12)]
T1 = [(500, 14.5), (541, 16), (547, 24), (548, 60), (549, 120), (549.5, 200), (549.5, 240), (548, 270), (545, 300), (541, 330), (536, 360), (531, 386)] + bolzen
T2 = [(566, 19), (600, 26.5), (650, 41), (700, 61), (722, 72), (726, 80), (718, 97), (700, 118), (668, 160), (633, 204), (603, 241), (586, 261), (574, 261), (570, 240), (567, 180), (564, 120), (562, 60), (561, 25)]
T3 = [(772, 101), (746, 82), (739, 85), (724, 106), (696, 143), (668, 180), (643, 214), (624, 242), (611, 259), (600, 275), (590, 293), (581, 312), (573, 333), (566, 354), (559, 378), (554, 396), (554, 411), (560, 419), (569, 421)]
def spiegel(p, w): c, s = np.cos(2 * w), np.sin(2 * w); return [(500 + (x-500) * c + (y-500) * s, 500 + (x-500) * s - (y-500) * c) for x, y in p]
alle = [T1 + spiegel(T1, np.pi / 2)[::-1], T2, spiegel(T2, np.pi / 2), T3 + spiegel(T3, np.radians(-54))[::-1]]
vorn = np.zeros((S, S), np.uint8); G = 16
def flaeche(p, farbe): cv2.fillPoly(vorn, [np.int32(np.round((np.array(p) * S / 1000 - .5) * G))], farbe, cv2.LINE_AA, 4)
cv2.circle(vorn, (int((M-.5) * G), int((M-.5) * G)), int((M-3) * G), 255, -1, cv2.LINE_AA, 4)
for w in range(5):
    c, s = np.cos(np.radians(72 * w)), np.sin(np.radians(72 * w))
    for p in alle: flaeche([(500 + (x-500) * c - (y-500) * s, 500 + (x-500) * s + (y-500) * c) for x, y in p], 0)
vorn = weich(vorn.astype(np.float32) / 255, .8)
if "maske" in sys.argv:  # zur Kontrolle: Taschen rot über dem Median
    o = np.stack([m, m, m], -1); o[..., 0] += (1 - vorn) * .35; Image.fromarray((np.clip(o, 0, 1) * 255).astype("uint8")).save(sys.argv[2]); sys.exit()

yy, xx = np.mgrid[0:S, 0:S].astype(np.float32); xx -= M - .5; yy -= M - .5
r, w = np.hypot(xx, yy), np.degrees(np.arctan2(xx, -yy))  # Winkel ab oben im Uhrzeigersinn
def schein(mitte, breite): return np.exp(-(((w - mitte + 180) % 360 - 180) / breite) ** 2)
rand = np.clip((weich(vorn, 1.2) * (1 - weich(vorn, 1.2)) * 4), 0, 1) ** 2  # feine Kante zwischen Front und Tasche
rillen = weich(np.random.default_rng(4).normal(0, 1, (1, S)).astype(np.float32), .9)[0]; rillen = np.interp(r, np.arange(S), rillen)
form = np.clip(m / .68, 0, 1.25) * licht  # Schattierung der echten Felge, Vorderfläche um 1
kurve = lambda a, *y: np.interp(a, np.linspace(0, 1.3, len(y)), y).astype(np.float32)
ton = lambda a, f: a[..., None] * np.array(f, np.float32)
misch = lambda a, b, t: a * (1 - t[..., None]) + b * t[..., None]
grau = (1, 1, 1)
glanzstreif = schein(-42, 26) + .75 * schein(138, 24) + .32 * schein(48, 18) + .28 * schein(-132, 18)  # so spiegelt gedrehtes Metall
lack = kurve(form, .008, .014, .04, .1, .22, .42)  # schwarzer Lack in den Taschen
dunkel = ton(lack, (.96, .98, 1.04))
bild = {}
bild["glanzgedreht"] = misch(dunkel, ton(np.clip(.44 + .72 * glanzstreif + .02 * rillen, 0, 1.05) * np.clip(form, .55, 1.12) + .22 * rand, (.985, .995, 1.01)), vorn)
bild["schwarz"] = misch(dunkel, ton(.05 + .07 * form ** 2 + .82 * glanzstreif ** 1.8 * np.clip(form, 0, 1.1) + .42 * rand, (.97, .985, 1.03)), vorn)
b = np.clip(form, 0, 1.25) * (.62 + .5 * glanzstreif) + .16 * rand
bild["bronze"] = np.stack([kurve(b, .0, .16, .4, .66, .9, 1), kurve(b, .0, .1, .265, .455, .7, .9), kurve(b, .0, .055, .15, .27, .47, .74)], -1)
# Chrom: durchgehend hell mit weichen Lichtbahnen, dunkel nur in den Tiefen. Harte Hell-Dunkel-Wechsel auf den Speichen wirkten wie Schmutz
g = schein(-42, 30) + .85 * schein(138, 28) + .5 * schein(48, 16) + .45 * schein(-132, 16)
front = (.64 + .48 * g) * (1 - .22 * np.clip((vorn - weich(vorn, 7)) * 2, 0, 1))  # zur Kante hin leicht gewölbt
c = np.clip(np.clip(weich(form, 1.5), 0, 1.2) ** 1.35 * (.54 + .5 * g) * (1 - vorn) + front * vorn, 0, 1.3)
bild["chrom"] = np.stack([kurve(c, 0, .13, .3, .5, .72, .93, 1, 1), kurve(c, 0, .137, .312, .515, .735, .94, 1, 1), kurve(c, 0, .15, .335, .545, .765, .96, 1, 1)], -1) + ton(.42 * rand, grau)
b = np.clip(form, 0, 1.15) ** 1.5 * (.3 + .78 * glanzstreif ** 1.3) * (.42 + .58 * vorn) + .2 * rand  # Candy: farbiger Lack über Metall, in den Tiefen fast schwarz
bild["candy-rot"] = np.stack([kurve(b, 0, .25, .62, .9, 1), kurve(b, 0, 0, .02, .09, .7), kurve(b, 0, .01, .04, .1, .68)], -1)
bild["candy-blau"] = np.stack([kurve(b, 0, 0, .02, .12, .72), kurve(b, 0, .05, .19, .42, .86), kurve(b, 0, .24, .62, .92, 1)], -1)
# Stumpf: Glanz weg, Bremsstaub in Wolken, keine aufgemalten Schäden
wolken = weich(np.random.default_rng(7).normal(0, 1, (S, S)).astype(np.float32), 45); wolken = (wolken - wolken.min()) / (wolken.max() - wolken.min())
staub = np.random.default_rng(8).normal(0, .018, (S, S)).astype(np.float32)
bild["stumpf"] = ton((vorn * (.1 + .3 * np.clip(form, 0, 1.15)) + (1 - vorn) * (.03 + .8 * lack)) * (.62 + .5 * wolken) + staub * vorn, (1, .965, .91))
# Durchblick zwischen den Speichen und alles außerhalb der Felge schwarz, dazu ein Nabendeckel mit dem HC-Zeichen
leer = np.clip((weich(m, 1.5) - .12) / .08, 0, 1); sauber = np.clip((weich(m, 2.2) - .2) / .1, 0, 1); aussen = np.clip(M - 4 - r, 0, 1)
deckel = np.clip(62 * S / 1000 - r, 0, 1); ring = np.exp(-((r - 59 * S / 1000) / 1.6) ** 2)
kappe = ton(.03 + .07 * np.clip(-yy / 90 + .2, 0, 1) + .4 * ring, (.97, .99, 1.03))
hc = Image.open(B / "lader-hc.webp").convert("RGBA").resize((108, 56), Image.LANCZOS)
def fertig(a, leer=leer):
    a = misch(a * leer[..., None], kappe, deckel) * aussen[..., None] + ton(1 - aussen, (.02, .024, .03))
    i = Image.fromarray((np.clip(a, 0, 1) * 255).astype("uint8")); i.paste(hc, (M - 54, M - 28), hc); return i
if __name__ == "__main__":
    # gleiche Lage wie bisher im Kreis von .rad: Mitte 49,6 % / 50,7 %, Radius 45,4 % von 1200
    N = 1200; R2 = round(.454 * N) + 1
    for n, a in bild.items():
        o = Image.new("RGB", (N, N), (5, 6, 8)); o.paste((fertig(a, sauber) if n == "chrom" else fertig(a)).resize((2 * R2, 2 * R2), Image.LANCZOS), (round(.496 * N) - R2, round(.507 * N) - R2)); o.save(B / f"wahl-{n}.webp", quality=88)
