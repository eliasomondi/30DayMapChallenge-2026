"""Day 5 #30DayMapChallenge (Sight): Africa's sea lights flashing at their real rhythms."""
import json, math, os, sys
import numpy as np, geopandas as gpd
from pyproj import Transformer
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from shapely.geometry import box

OW, OH, SS = 1080, 1350, 2
W, H = OW * SS, OH * SS
PAPER = (247, 242, 233); LAND = (234, 225, 209); COAST = (150, 132, 110); INK = (44, 36, 30); DIM = (112, 98, 86); FAINT = (150, 136, 122)
PAL = {"W": (232, 160, 20), "R": (222, 56, 52), "G": (20, 150, 110), "Y": (196, 196, 20), "B": (60, 90, 200)}
CORE = {"W": (176, 96, 0), "R": (150, 22, 26), "G": (6, 96, 70), "Y": (130, 130, 0), "B": (30, 50, 140)}
F = "/home/claude/fonts/"
def font(n, s, v=None):
    f = ImageFont.truetype(F + n, int(s * SS))
    if v: f.set_variation_by_name(v)
    return f
TITLE = font("CG.ttf", 56, "SemiBold"); SUB = font("CGI.ttf", 25, "Medium Italic")
SANS = font("Barlow-Regular.ttf", 15); SANSM = font("Barlow-Medium.ttf", 15); SANSL = font("Barlow-Light.ttf", 12.5); LAB = font("Barlow-Medium.ttf", 14); LABS = font("Barlow-Regular.ttf", 12.5); KEY = font("Barlow-Medium.ttf", 18.5)
TITLE_TEXT = os.environ.get("TITLE", "The Lighthouses of Africa")

tr = Transformer.from_crs(4326, "+proj=laea +lat_0=1 +lon_0=17 +datum=WGS84", always_xy=True)
c = gpd.read_file("ne_50m_admin_0_countries.geojson")
lakes = gpd.read_file("ne_50m_lakes.geojson")
CROP = box(-26, -38, 64, 40)
c = c.clip(CROP)
PRJ = "+proj=laea +lat_0=1 +lon_0=17 +datum=WGS84"
cp = c.to_crs(PRJ); lp = lakes.clip(CROP).to_crs(PRJ)
af = cp[c.CONTINENT.isin(["Africa"]) | c.ADMIN.isin(["Madagascar", "Mauritius", "Seychelles", "Cabo Verde", "Comoros"])]
other = cp[~cp.index.isin(af.index)]
x0, y0, x1, y1 = af.total_bounds
MT, MB, ML, MR = 175, 1295, 40, 1040
sc = min((MR - ML) * SS / (x1 - x0), (MB - MT) * SS / (y1 - y0))
ox = ML * SS + ((MR - ML) * SS - (x1 - x0) * sc) / 2 + 30 * SS; oy = MT * SS + ((MB - MT) * SS - (y1 - y0) * sc) / 2
def P(x, y): return (np.asarray(x) - x0) * sc + ox, (y1 - np.asarray(y)) * sc + oy

def poly(d, geom, **kw):
    for g in getattr(geom, "geoms", [geom]):
        if g.is_empty: continue
        ex = np.asarray(g.exterior.coords); X, Y = P(ex[:, 0], ex[:, 1]); d.polygon(list(zip(X, Y)), **kw)
        for it in g.interiors:
            a = np.asarray(it.coords); X, Y = P(a[:, 0], a[:, 1]); d.polygon(list(zip(X, Y)), fill=PAPER)

base = Image.new("RGB", (W, H), PAPER); bd = ImageDraw.Draw(base)
for g in other.geometry: poly(bd, g, fill=(240, 234, 224))
for g in af.geometry: poly(bd, g, fill=LAND)
for g in lp.geometry: poly(bd, g, fill=PAPER)
for g in af.geometry.boundary:
    for part in getattr(g, "geoms", [g]):
        a = np.asarray(part.coords); X, Y = P(a[:, 0], a[:, 1]); bd.line(list(zip(X, Y)), fill=(222, 210, 192), width=1 * SS)
for g in af.dissolve().geometry.boundary:
    for part in getattr(g, "geoms", [g]):
        a = np.asarray(part.coords); X, Y = P(a[:, 0], a[:, 1]); bd.line(list(zip(X, Y)), fill=COAST, width=int(1.2 * SS))

LI = json.load(open("lights.json"))
for o in LI:
    X, Y = tr.transform(o["lon"], o["lat"]); o["x"], o["y"] = P(X, Y)
    if o["seq"]:
        o["T"] = sum(a + b for a, b in o["seq"])
LI = [o for o in LI if 0 < o["x"] < W and 0 < o["y"] < H]
NM = 1.852
def bright(o, t):
    if not o["c"]: return None
    if not o["seq"]: return 0.55   # fixed light
    T = o["T"]; u = (t + o["phase"] * T) % T; acc = 0
    for on, off in o["seq"]:
        if u < acc + on + 0.25:
            if u >= acc - 0.12:
                # smooth rise and fall like a rotating lens
                a = min(1, (u - acc + 0.12) / 0.14); b = min(1, (acc + on + 0.25 - u) / 0.25)
                return max(0.0, min(a, b))
            return 0.0
        acc += on + off
    return 0.0

def sprite(r):
    n = int(r * 3) | 1; yy, xx = np.mgrid[:n, :n] - n // 2
    return np.exp(-(xx ** 2 + yy ** 2) / (2 * (r / 1.6) ** 2)).astype(np.float32)
SPR = {}

baseA = np.asarray(base).astype(np.float32) / 255

def frame(t, overlay=None):
    img = baseA.copy()
    lay_a = np.zeros((H, W), np.float32); lay_c = np.zeros((H, W, 3), np.float32)
    dots = []
    for o in LI:
        b = bright(o, t)
        if b is None:
            dots.append((o, None)); continue
        rng = o["range"] or (18 if o["major"] else 6)
        r = (6 + 2.2 * math.sqrt(rng)) * SS * (0.55 + 0.45 * b)
        r = int(r)
        if r not in SPR: SPR[r] = sprite(r)
        s = SPR[r] * (0.08 + 0.92 * b) * 0.9; n = s.shape[0]; h = n // 2
        xi, yi = int(o["x"]), int(o["y"])
        a0, a1, b0, b1 = max(0, yi - h), min(H, yi + h + 1), max(0, xi - h), min(W, xi + h + 1)
        if a0 >= a1 or b0 >= b1: continue
        ss = s[a0 - (yi - h):a1 - (yi - h), b0 - (xi - h):b1 - (xi - h)]
        col = np.array(PAL[o["c"]], np.float32) / 255
        cur = lay_a[a0:a1, b0:b1]
        nw = np.maximum(cur, ss)
        wgt = ss / np.maximum(nw, 1e-6)
        lay_c[a0:a1, b0:b1] = lay_c[a0:a1, b0:b1] * (1 - wgt[..., None] * (ss > cur)[..., None]) + col * (wgt * (ss > cur))[..., None]
        lay_a[a0:a1, b0:b1] = nw
        dots.append((o, b))
    a = np.clip(lay_a, 0, 1)[..., None]
    img = img * (1 - a) + lay_c * a
    im = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    for o, b in dots:
        x, y = o["x"], o["y"]
        if b is None:
            rr = 1.4 * SS; d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=(170, 156, 140)); continue
        rr = (1.6 + 1.4 * b) * SS
        d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=CORE[o["c"]] if b > 0.15 else tuple(int(v * 0.8 + 50) for v in PAL[o["c"]]))
    return im

def furniture(im, t=None):
    d = ImageDraw.Draw(im); L0 = 56 * SS
    d.text((L0, 40 * SS), TITLE_TEXT, font=TITLE, fill=INK)
    # key
    ky = 120 * SS; kx = L0
    for i, (k, lab) in enumerate([("W", "white light"), ("R", "red"), ("G", "green"), ("Y", "yellow")]):
        cx = kx + 7 * SS; cy = ky + 10 * SS
        d.ellipse([cx - 7.5 * SS, cy - 7.5 * SS, cx + 7.5 * SS, cy + 7.5 * SS], fill=PAL[k]); d.ellipse([cx - 3.2 * SS, cy - 3.2 * SS, cx + 3.2 * SS, cy + 3.2 * SS], fill=CORE[k])
        d.text((cx + 15 * SS, cy), lab, font=KEY, fill=INK, anchor="lm"); kx += (30 + d.textlength(lab, font=KEY) / SS + 26) * SS
    cx = kx + 6 * SS; cy = ky + 10 * SS
    d.ellipse([cx - 2.2 * SS, cy - 2.2 * SS, cx + 2.2 * SS, cy + 2.2 * SS], fill=(170, 156, 140)); d.text((cx + 12 * SS, cy), "lighthouse, signal not recorded", font=KEY, fill=INK, anchor="lm")
    FY = (OH - 46) * SS
    d.text((L0, FY), "Light signals from OpenStreetMap (OpenSeaMap tags) and Wikidata, 2026. Gaps along the coast are gaps in the open data.", font=SANSL, fill=FAINT)
    d.text((L0, FY + 17 * SS), "Coastline from Natural Earth.", font=SANSL, fill=FAINT)
    d.text((W - L0, FY + 17 * SS), "© Elias Omondi, 2026", font=SANSL, fill=FAINT, anchor="ra")
    return im

if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "still":
        t = float(sys.argv[2]) if len(sys.argv) > 2 else 3.3
        im = furniture(frame(t)); im.resize((OW, OH), Image.LANCZOS).save("preview_still.png")
    else:
        os.makedirs("fr", exist_ok=True)
        dur = float(sys.argv[2]); fps = 30
        for i in range(int(dur * fps)):
            im = furniture(frame(i / fps)); im.resize((OW, OH), Image.LANCZOS).save(f"fr/f{i:05d}.jpg", quality=92)
