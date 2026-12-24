"""Erzeugt das HC-Zeichen für die Nabe der Ladeanimation (die Felge dazu, lader-rad.webp, ist ein entzerrtes Foto der polierten Felge).
Aufruf: python werkzeug/lader.py <Logo als PNG, 2560 x 333>"""
import pathlib, sys
from PIL import Image
B = pathlib.Path(__file__).parent.parent / "bilder"
Image.open(sys.argv[1]).convert("RGBA").crop((0, 0, 640, 333)).resize((192, 100), Image.LANCZOS).save(B / "lader-hc.webp", quality=88)
