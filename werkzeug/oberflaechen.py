"""Rendert die Felge aus dem Beispielfilm in allen Oberflächen nach bilder/felge-*.webp.
Aufruf: python werkzeug/oberflaechen.py"""
import pathlib, subprocess, tempfile
from PIL import Image, ImageDraw, ImageFilter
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
        im.paste(k, (x, y))
        k.save(ziel / f"felge-{n}.webp", quality=86)
    im.resize((1910, 955)).save(ziel.parent / "werkzeug" / "uebersicht.png")
