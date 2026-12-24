# Baut das Bild „Ganzes Auto“ (Pexels 33345485) mit rotem statt grünem Lack. Aufruf: python werkzeug/auto.py <Originalfoto, 2880 px breit>
import sys, pathlib
import numpy as np
from PIL import Image
b = np.asarray(Image.open(sys.argv[1]).convert("RGB")).astype(float) / 255
r, g, bl = b[..., 0], b[..., 1], b[..., 2]
mx, mn = b.max(-1), b.min(-1); bunt = mx - mn
gruen = np.where(g >= r, np.clip((g - np.maximum(r, bl * .92)) / (mx + .02) * 3.2, 0, 1), 0)[..., None]
rot = np.stack([mn + bunt * 1.12, mn * .92 + bunt * .03, mn * .92 + bunt * .07], -1)
# Türkise Reste in den Lichtkanten werden neutral
tuerkis = np.clip((np.minimum(g, bl) - r) / (mx + .02) * 5 - .25, 0, 1)[..., None]
neutral = np.repeat((mn * .45 + mx * .55)[..., None], 3, -1) * [1.03, .99, .98]
o = b * (1 - tuerkis) + neutral * tuerkis
o = Image.fromarray((np.clip(o * (1 - gruen) + rot * gruen, 0, 1) * 255).round().astype("uint8"))
for w in (2400, 1600):
    z = pathlib.Path(__file__).parent.parent / f"bilder/auto-rot-{w}.webp"
    o.resize((w, w * 9 // 16), Image.LANCZOS).save(z, quality=84, method=6); print(z.name, z.stat().st_size // 1024, "KB")
