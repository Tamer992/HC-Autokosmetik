"""Macht aus einem Standbild eine Filmszene mit langsamer, gleichmäßiger Kamerafahrt.
Aufruf: python werkzeug/filmszene.py <Bild> <Ziel.avi> <Breite> <Zoom Anfang> <Zoom Ende> <x Anfang> <x Ende> <y Anfang> <y Ende>
x und y sind die Bildmitte von 0 bis 1. Danach mit ffmpeg umrechnen:
ffmpeg -i Ziel.avi -an -c:v libx264 -preset slow -crf 21 -aq-mode 3 -pix_fmt yuv420p -g 60 -movflags +faststart Ziel.mp4"""
import sys
import cv2
import numpy as np

quelle, ziel, breite, *werte = sys.argv[1:]
b = int(breite); h = b * 9 // 16; z0, z1, x0, x1, y0, y1 = map(float, werte)
bild = cv2.imdecode(np.fromfile(quelle, np.uint8), cv2.IMREAD_COLOR); H, B = bild.shape[:2]
aus = cv2.VideoWriter(ziel, cv2.VideoWriter_fourcc(*"FFV1"), 30, (b, h)); assert aus.isOpened()
N = 195  # 6,5 Sekunden
for i in range(N):
    t = i / (N - 1); z = z0 * (z1 / z0) ** t; w = B / z; hoehe = w * 9 / 16
    x, y = (x0 + (x1 - x0) * t) * B - w / 2, (y0 + (y1 - y0) * t) * H - hoehe / 2
    assert -.5 <= x and x + w <= B + .5 and -.5 <= y and y + hoehe <= H + .5, f"Ausschnitt ragt über das Bild hinaus: {t:.2f}"
    m = 2 * b / w  # doppelt so groß rechnen, damit feine Kanten nicht flimmern
    gross = cv2.warpAffine(bild, np.float32([[m, 0, -x * m], [0, m, -y * m]]), (2 * b, 2 * h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    aus.write(cv2.resize(gross, (b, h), interpolation=cv2.INTER_AREA))
aus.release()
