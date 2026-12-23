"""Rendert die Felge aus dem Beispielfilm in allen Oberflächen nach bilder/felge-*.webp.
Aufruf: python werkzeug/oberflaechen.py"""
import math, pathlib, random, subprocess, tempfile
from PIL import Image, ImageChops, ImageDraw, ImageFilter
FILM = "https://videos.pexels.com/video-files/13643108/13643108-hd_1920_1080_24fps.mp4"
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
S = 955  # Quadrat um die Nabe in Filmpixeln
# Helligkeit 0 bis 1 in fünf Stufen auf Farbe abgebildet, je Kanal
F = {
 "glanzgedreht": ["0 .16 .48 .82 1"]*2+["0 .17 .5 .84 1"],
 "schwarz":      ["0 .03 .07 .17 .8"]*2+["0 .035 .08 .19 .82"],
 "chrom":        ["0 .34 .92 .7 1","0 .37 .95 .76 1","0 .42 .99 .83 1"],
 "candy-rot":    ["0 .25 .62 .9 1","0 0 .02 .09 .7","0 .01 .04 .1 .68"],
 "candy-blau":   ["0 0 .02 .12 .72","0 .05 .19 .42 .86","0 .24 .62 .92 1"],
 "stumpf":       ["0 .23 .5 .68 .82","0 .205 .45 .61 .74","0 .17 .375 .51 .625"],
 "entlackt":     ["0 .2 .43 .56 .66","0 .205 .44 .575 .675","0 .215 .455 .595 .7"],
 "bronze":       ["0 .15 .42 .7 1","0 .1 .29 .52 .92","0 .06 .18 .35 .8"],
}
# Bremsscheibe, Schrauben und Nabendeckel bleiben neutral, nur die Felge bekommt Farbe
SCHEIBE = [[(423,228),(491,217),(466,310)], [(342,267),(357,257),(385,323)], [(292,314),(341,378),(340,396),(332,407),(249,393),(266,346)],
           [(237,433),(303,451),(314,463),(308,476),(234,477)], [(235,519),(313,523),(322,533),(320,543),(261,604),(243,563)]]
KREISE = [(456,385,28),(379,472,28),(560,434,28),(546,550,28),(432,574,28),(474,482,53)]
def maske(flaechen, kreise=()):
    m = Image.new("L", (S*3, S*3)); d = ImageDraw.Draw(m)
    for f in flaechen: d.polygon([(x*3, y*3) for x, y in f], fill=255)
    for x, y, r in kreise: d.ellipse([(x-r)*3, (y-r)*3, (x+r)*3, (y+r)*3], fill=255)
    return m.resize((S, S)).filter(ImageFilter.GaussianBlur(1))
def gebraucht(k):
    """Bremsstaub und Bordsteinkratzer am Felgenrand, immer gleich verteilt"""
    z = random.Random(48)
    staub = Image.new("L", (60, 60)); staub.putdata([z.randint(120, 255) for _ in range(3600)])
    k = ImageChops.multiply(k, Image.merge("RGB", [staub.resize((S, S), Image.BICUBIC)]*3))
    d = ImageDraw.Draw(k)
    for von, bis, n in [(20, 75, 90), (195, 232, 60), (300, 318, 26)]:
        for _ in range(n):
            w, r0 = math.radians(z.uniform(von, bis)), z.uniform(417, 432); l = z.uniform(.01, .05); h = z.randint(120, 215)
            d.line([(474+r0*math.cos(w), 484+r0*math.sin(w)), (474+(r0+z.uniform(-5, 4))*math.cos(w+l), 484+(r0+z.uniform(-5, 4))*math.sin(w+l))], fill=(h, h-6, h-14), width=z.choice([1, 1, 2]))
    return k
filt = "".join(f'<filter id="{n}" color-interpolation-filters="sRGB"><feColorMatrix type="matrix" values=".3 .59 .11 0 0 .3 .59 .11 0 0 .3 .59 .11 0 0 0 0 0 1 0"/><feComponentTransfer>'
  + "".join(f'<feFunc{k} type="table" tableValues="{w}"/>' for k, w in zip("RGB", t)) + "</feComponentTransfer></filter>" for n, t in F.items())
html = f"""<body style="margin:0;background:#000"><svg width=0 height=0 style="position:absolute">{filt}</svg><script>
{list(F)!r}.forEach((n,i)=>{{const d=document.createElement('div');d.style.cssText=`position:absolute;overflow:hidden;width:{S}px;height:{S}px;left:${{i%4*{S}}}px;top:${{(i>>2)*{S}}}px`;
const v=document.createElement('video');v.muted=true;v.preload='auto';v.src='{FILM}';v.style.cssText=`position:absolute;left:-456px;top:-125px;width:1920px;height:1080px;filter:url(#${{n}})`;
v.onloadedmetadata=()=>v.currentTime=9;d.append(v);document.body.append(d)}})</script>"""
ziel = pathlib.Path(__file__).parent.parent / "bilder"
with tempfile.TemporaryDirectory() as t:
    h, b = pathlib.Path(t, "o.html"), pathlib.Path(t, "o.png")
    h.write_text(html, encoding="utf8")
    subprocess.run([CHROME, "--headless=new", "--hide-scrollbars", f"--window-size={4*S},{2*S}", "--timeout=30000", f"--screenshot={b}", h.as_uri()], check=True, capture_output=True)
    im = Image.open(b).convert("RGB")
    neutral = im.crop((0, 0, S, S))
    matt = neutral.point(lambda v: int(v * .42))
    for i, n in enumerate(F):
        x, y = i % 4 * S, i // 4 * S
        k = im.crop((x, y, x+S, y+S))
        assert max(k.convert("L").getextrema()) > 100, f"{n} ist leer, Film nicht geladen"
        k.paste(neutral, mask=maske([], KREISE)); k.paste(matt, mask=maske(SCHEIBE))
        if n == "stumpf": k = gebraucht(k)
        im.paste(k, (x, y))
        k.save(ziel / f"felge-{n}.webp", quality=86)
    im.resize((1910, 955)).save(ziel.parent / "werkzeug" / "uebersicht.png")
