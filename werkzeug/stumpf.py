"""Erzeugt aus felge-glanzgedreht.webp dieselbe Felge matt und verstaubt, ohne aufgemalte Schäden (Beispieldarstellung).
Aufruf: python werkzeug/stumpf.py"""
import pathlib
import numpy as np
from PIL import Image, ImageFilter
B = pathlib.Path(__file__).parent.parent / "bilder"
X, Y, R = 474, 484, 432  # Nabe und Radius wie in lader.py
z = np.random.default_rng(7)
g = np.asarray(Image.open(B / "felge-glanzgedreht.webp").convert("L"), float) / 255
S = g.shape[0]
yy, xx = np.mgrid[0:S, 0:S]
r = np.hypot(xx - X, yy - Y)

def weich(a, s): return np.asarray(Image.fromarray((np.clip(a, 0, 1) * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(s)), float) / 255
def rauschen(*stufen):
    a = sum(np.asarray(Image.fromarray((z.random((S // n + 2, S // n + 2)) * 255).astype("uint8")).resize((S, S), Image.BICUBIC), float) / 255 * n ** .5 for n in stufen)
    return (a - a.min()) / (a.max() - a.min())

metall = weich((g > .2) * 1., 1.2) * (r < R + 3) * (r > 105)  # Vorderseite ohne Nabe und Schrauben
wolken, korn = rauschen(90, 40, 18), rauschen(3, 2)
# überall: Glanz stumpf, Bremsstaub in den Ecken, Nabe matt
g = np.where((r < 118) & (r > 52), np.minimum(g, .46), g)
o = g * (1 - metall) + metall * (np.minimum(g, .34 + .3 * g) * (.62 + .3 * wolken) + (korn - .5) * .05)
farbe = np.stack([o * 1.0, o * .965, o * .91], -1)
Image.fromarray((np.clip(farbe, 0, 1) * 255).astype("uint8")).save(B / "felge-stumpf.webp", quality=88)
