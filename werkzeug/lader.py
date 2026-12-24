"""Erzeugt die zwei Bilder der Ladeanimation: freigestellte Felge und HC-Zeichen für die Nabe.
Aufruf: python werkzeug/lader.py <Logo als PNG, 2560 x 333>"""
import pathlib, sys
from PIL import Image, ImageDraw
B = pathlib.Path(__file__).parent.parent / "bilder"
X, Y, R = 474, 484, 436  # Nabe und Radius in felge-glanzgedreht.webp
f = Image.open(B / "felge-glanzgedreht.webp").convert("L")
# Bremsscheibe und Bremssattel schwärzen, sie dürfen sich nicht mitdrehen
d = ImageDraw.Draw(f)
for v in [[(418,226),(494,214),(466,316)], [(338,264),(359,254),(388,326)], [(292,310),(344,380),(342,398),(332,409),(246,395),(262,342)],
          [(233,431),(303,449),(316,463),(308,478),(230,479)], [(230,517),(313,521),(324,533),(322,545),(258,608),(238,563)],
          [(640,238),(700,238),(735,330),(640,362)], [(655,395),(745,372),(745,425),(655,440)], [(640,470),(770,470),(770,590),(650,540)]]:
    d.polygon(v, fill=0)
alpha = f.point(lambda v: max(0, min(255, int((v - 62) * 1.45))))
rund = Image.new("L", f.size); ImageDraw.Draw(rund).ellipse((X-R, Y-R, X+R, Y+R), fill=255)
alpha.paste(0, mask=rund.point(lambda v: 255 - v))
# einzelne Lichtpunkte der Bremse entfernen, nur große zusammenhängende Metallflächen bleiben
px = alpha.load(); offen = {(x, y) for x in range(f.width) for y in range(f.height) if px[x, y]}
while offen:
    teil = [offen.pop()]
    for x, y in teil:  # wächst beim Durchlaufen
        for q in ((x+1, y), (x-1, y), (x, y+1), (x, y-1)):
            if q in offen: offen.remove(q); teil.append(q)
    if len(teil) < 250:
        for q in teil: px[q] = 0
felge = Image.new("RGBA", f.size, (232, 236, 240, 0)); felge.putalpha(alpha)
felge.crop((X-R, Y-R, X+R, Y+R)).resize((640, 640), Image.LANCZOS).save(B / "lader-felge.webp", quality=60, alpha_quality=60, method=6)
Image.open(sys.argv[1]).convert("RGBA").crop((0, 0, 640, 333)).resize((192, 100), Image.LANCZOS).save(B / "lader-hc.webp", quality=88)
