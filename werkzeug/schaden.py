"""Erzeugt aus felge-glanzgedreht.webp dieselbe Felge mit vier typischen Schäden (Beispieldarstellung).
Aufruf: python werkzeug/schaden.py"""
import pathlib
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
B = pathlib.Path(__file__).parent.parent / "bilder"
X, Y, R = 474, 484, 432  # Nabe und Radius wie in lader.py
z = np.random.default_rng(7)
g = np.asarray(Image.open(B / "felge-glanzgedreht.webp").convert("L"), float) / 255
S = g.shape[0]
yy, xx = np.mgrid[0:S, 0:S]
r = np.hypot(xx - X, yy - Y); w = np.degrees(np.arctan2(yy - Y, xx - X)) % 360  # 0 Grad rechts, im Uhrzeigersinn

def weich(a, s): return np.asarray(Image.fromarray((np.clip(a, 0, 1) * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(s)), float) / 255
def rauschen(*stufen):
    a = sum(np.asarray(Image.fromarray((z.random((S // n + 2, S // n + 2)) * 255).astype("uint8")).resize((S, S), Image.BICUBIC), float) / 255 * n ** .5 for n in stufen)
    return (a - a.min()) / (a.max() - a.min())
def bogen(von, bis, rand=6):  # weicher Winkelbereich
    m = ((von + bis) / 2) % 360; halb = ((bis - von) % 360) / 2
    return np.clip((halb - np.abs((w - m + 180) % 360 - 180)) / rand, 0, 1)

metall = weich((g > .2) * 1., 1.2) * (r < R + 3) * (r > 105)  # Vorderseite ohne Nabe und Schrauben
wolken, korn = rauschen(90, 40, 18), rauschen(3, 2)
# überall: Glanz stumpf, Bremsstaub in den Ecken, Nabe matt
g = np.where((r < 118) & (r > 52), np.minimum(g, .46), g)
o = g * (1 - metall) + metall * (np.minimum(g, .34 + .3 * g) * (.62 + .3 * wolken) + (korn - .5) * .05)
farbe = np.stack([o * 1.0, o * .965, o * .91], -1)

def mische(ziel, deckung):
    global farbe
    farbe = farbe * (1 - deckung[..., None]) + np.asarray(ziel, float) * deckung[..., None]

# 1. Bordstein: Felgenhorn unten aufgeraut, Riefen laufen entlang des Rands
b = bogen(62, 128, 9)
quer = np.asarray(Image.fromarray((z.random((70, 90)) * 255).astype("uint8")).resize((1440, 70), Image.BICUBIC), float) / 255
riefen = quer[np.clip((R + 4 - r) / 34 * 69, 0, 69).astype(int), (w * 4).astype(int) % 1440]
riefen = weich(riefen, 1.1); tief = 6 + 17 * rauschen(44, 20, 9) ** 1.4
kante = b * np.clip((r - (R - tief)) / 4, 0, 1) * np.clip((R + 3 - r) / 2, 0, 1)
hell = np.clip(-.35 + 1.75 * riefen + (weich(korn, .7) - .5) * .7, .05, .9)
mische(np.stack([hell, hell * .99, hell * .97], -1), kante * .96)
schatten = b * np.clip(1 - np.abs(r - (R - tief - 1)) / 2.2, 0, 1); mische([.02, .02, .02], schatten * .75)

# 2. Kratzer: gebündelte Linien quer über zwei Speichen links
k = Image.new("L", (S * 2, S * 2)); d = ImageDraw.Draw(k)
for _ in range(22):
    x, y = z.normal(168, 34), z.normal(430, 46); l, n = z.uniform(26, 92), np.radians(z.normal(62, 13))
    p = [(2 * (x + t * l * np.cos(n) + 5 * np.sin(3 * t)), 2 * (y + t * l * np.sin(n))) for t in np.linspace(-.5, .5, 9)]
    d.line(p, fill=int(z.uniform(130, 255)), width=int(z.integers(1, 4)))
k = np.asarray(k.resize((S, S), Image.LANCZOS), float) / 255
mische([.03, .03, .03], np.roll(k, (1, 1), (0, 1)) * metall * .8); mische([.93, .93, .92], k * metall * .92)

# 3. Alter Lack: Blasen und Abplatzer oben rechts, darunter graues Metall mit dunklem Rand
fleck = rauschen(34, 16, 7) * bogen(283, 332, 10) * (r > 150)
loch = np.clip((fleck - .53) * 22, 0, 1) * metall; rand = np.clip(1 - np.abs(fleck - .52) * 34, 0, 1) * metall * (fleck > .3)
mische(np.stack([.34 + .2 * korn, .33 + .2 * korn, .31 + .19 * korn], -1), loch * .95); mische([.9, .89, .86], rand * .55)
mische([.02, .02, .02], np.roll(rand, (2, 2), (0, 1)) * metall * .55)

# 4. Milchige Fäden unter dem Klarlack rechts
feld = rauschen(26, 13, 6); faden = np.clip(1 - np.abs(feld - .5) * 30, 0, 1) * bogen(-15, 40, 9) * metall * (r > 130)
mische([.82, .84, .84], weich(faden, .8) * .75); mische([.66, .68, .68], weich(faden, 5) * .5)

Image.fromarray((np.clip(farbe, 0, 1) * 255).astype("uint8")).save(B / "felge-schaden.webp", quality=88)
print("felge-schaden.webp", (B / "felge-schaden.webp").stat().st_size // 1024, "KB")
