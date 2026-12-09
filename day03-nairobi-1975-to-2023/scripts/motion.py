"""Day 3 #30DayMapChallenge (Polygons): Nairobi 1975 to 2023 as a motion map.
2.1 million Google Open Buildings footprints, each dated by when its ground was first built on
(Google 2.5D Temporal from 2017, DLR WSF Evolution 1986 to 2015, GHSL epochs before that).
The camera plays the whole city, then flies into Lang'ata and into Utawala and Ruai.
Usage: python3 motion.py test  |  python3 motion.py
"""
import sys, json, math, subprocess
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
from pyproj import Transformer

TEST = len(sys.argv) > 1 and sys.argv[1] == "test"
OW, OH, FPS = 1080, 1350, 30
MAPY0, MAPS = 175, 1080                       # map viewport: rows 175..1255, square
BG = np.array([15, 17, 19], np.float32) / 255
COL = ["#E9E2D3", "#F4CF86", "#F39A4C", "#EC5F45", "#FF2E63", "#C13BFF", "#4E5560"]
rgbc = np.array([[int(c[i:i + 2], 16) for i in (1, 3, 5)] for c in COL], np.float32) / 255
X0, X1, Y0, Y1 = 232900.0, 288620.0, 9834060.0, 9883920.0
Y4 = np.load("year4.npy", mmap_mode="r")
H32 = np.load("hist32.npy")
SITES = json.load(open("sites.json"))
Y1M = {k: np.load(f"year1_{k}.npy", mmap_mode="r") for k in SITES}
YEARS = np.arange(1975, 2024)
HCACHE = {}

def period(y):
    return 0 if y <= 1975 else 1 if y <= 1985 else 2 if y <= 1995 else 3 if y <= 2005 else 4 if y <= 2016 else 5

def weights(t):
    w = np.clip(t - YEARS + 1, 0, 1).astype(np.float32)
    age = t - YEARS
    flash = np.where((age >= 0) & (age < 1.5), 0.55 * (1 - age / 1.5), 0).astype(np.float32)
    # 1976 to 1985: the satellite record only says "built by 1985", so this decade fades in as one, with no flash
    dec = (YEARS > 1975) & (YEARS <= 1985)
    w[dec] = np.clip((t - 1975) / 10, 0, 1); flash[dec] = 0
    col = np.array([rgbc[period(y)] for y in YEARS], np.float32)
    col = col * (1 - flash[:, None]) + flash[:, None]
    return w, col

def lut(t):
    """256-entry RGBA (premultiplied) table for raster values (year - 1970, 255 unknown)."""
    w, col = weights(t)
    L = np.zeros((256, 4), np.float32)
    for k, y in enumerate(YEARS):
        L[y - 1970, :3] = col[k] * w[k]; L[y - 1970, 3] = w[k]
    for v in range(1, 5): L[v] = L[5]          # safety, years before 1975 already clamped
    L[255, :3] = rgbc[6] * 0.8; L[255, 3] = 0.8
    return (L * 255).astype(np.uint8)

def crop(arr, ox, oy, res, vx0, vx1, vy0, vy1):
    """arr's top-left at (ox, oy); returns the source window and its fractional offsets."""
    sx0, sx1 = (vx0 - ox) / res, (vx1 - ox) / res
    sy0, sy1 = (oy - vy1) / res, (oy - vy0) / res
    i0, i1, j0, j1 = int(math.floor(sx0)), int(math.ceil(sx1)), int(math.floor(sy0)), int(math.ceil(sy1))
    H, W = arr.shape[-2:]
    a0, a1, b0, b1 = max(i0, 0), min(i1, W), max(j0, 0), min(j1, H)
    shp = arr.shape[:-2] + (j1 - j0, i1 - i0)
    out = np.zeros(shp, arr.dtype)
    if a1 > a0 and b1 > b0:
        out[..., b0 - j0:b1 - j0, a0 - i0:a1 - i0] = arr[..., b0:b1, a0:a1]
    return out, (sx0 - i0, sy0 - j0, sx1 - sx0, sy1 - sy0)

def fit(img, off):
    """resize the window so the view maps exactly onto MAPS x MAPS."""
    fx, fy, ww, hh = off
    sc = MAPS / ww
    nw, nh = max(1, int(round(img.shape[1] * sc))), max(1, int(round(img.shape[0] * sc)))
    interp = cv2.INTER_AREA if sc < 1 else cv2.INTER_LINEAR
    r = cv2.resize(img, (nw, nh), interpolation=interp)
    x0, y0 = int(round(fx * sc)), int(round(fy * sc))
    r = r[y0:y0 + MAPS, x0:x0 + MAPS]
    if r.shape[0] < MAPS or r.shape[1] < MAPS:
        r = np.pad(r, ((0, MAPS - r.shape[0]), (0, MAPS - r.shape[1])) + ((0, 0),) * (r.ndim - 2))
    return r

def map_layer(cx, cy, w, t):
    mpp = w / MAPS; vx0, vx1, vy0, vy1 = cx - w / 2, cx + w / 2, cy - w / 2, cy + w / 2
    src = None
    for k, s in SITES.items():
        h = s["half"]
        if mpp < 3.6 and vx0 >= s["cx"] - h and vx1 <= s["cx"] + h and vy0 >= s["cy"] - h and vy1 <= s["cy"] + h:
            src = (Y1M[k], s["cx"] - h, s["cy"] + h, 1.0)
    if src is None and mpp < 26: src = (Y4, X0, Y1, 4.0)
    if src is not None:
        arr, ox, oy, res = src
        win, off = crop(arr, ox, oy, res, vx0, vx1, vy0, vy1)
        rgba = lut(t)[win]                         # uint8 premultiplied
        r = fit(rgba, off).astype(np.float32) / 255
        prem, cov = r[..., :3], r[..., 3]
    else:
        key = (round(cx), round(cy), round(w))
        if key not in HCACHE:
            HCACHE.clear()
            win, off = crop(H32, X0, Y1, 32.0, vx0, vx1, vy0, vy1)
            HCACHE[key] = np.stack([fit(win[b].astype(np.float32) / 64.0, off) for b in range(win.shape[0])]).reshape(win.shape[0], -1)
        hw = HCACHE[key]
        w8, col = weights(t)
        cov = (w8 @ hw[:-1] + 0.8 * hw[-1]).reshape(MAPS, MAPS)
        prem = ((col * w8[:, None]).T @ hw[:-1] + np.outer(rgbc[6] * 0.64, hw[-1])).reshape(3, MAPS, MAPS)
        prem = np.moveaxis(prem, 0, -1)
    K = float(np.interp(math.log(mpp), [math.log(3), math.log(15), math.log(50)], [1.2, 1.8, 2.4]))
    a = np.clip(cov * K, 0, 1)[..., None]
    colr = prem / np.maximum(cov, 1e-4)[..., None]
    return np.clip(BG * (1 - a) + colr * a, 0, 1)

# ---------- text ----------
F = "/home/claude/fonts/"
def font(name, size, var=None):
    f = ImageFont.truetype(F + name, size)
    if var: f.set_variation_by_name(var)
    return f
TITLE = font("CG.ttf", 62, "SemiBold"); SUBT = font("CGI.ttf", 25, "Medium Italic"); YEARF = font("CG.ttf", 84, "SemiBold"); DECF = font("CG.ttf", 54, "SemiBold")
SANS = font("Barlow-Regular.ttf", 17); SANSM = font("Barlow-Medium.ttf", 19); SANSL = font("Barlow-Light.ttf", 14)
LABF = font("Barlow-Medium.ttf", 17); SITEF = font("CGI.ttf", 30, "SemiBold Italic"); PARKF = font("CGI.ttf", 21, "Medium Italic")
INK = (243, 238, 228); DIM = (169, 164, 154); FAINT = (142, 138, 130)
tr = Transformer.from_crs(4326, 32737, always_xy=True)
osm = json.load(open("/mnt/user-data/uploads/Downloads/day9_osm_nairobi2.json"))["elements"]
places = {e["tags"]["name"]: (e["lon"], e["lat"]) for e in osm if e["type"] == "node" and "name" in e.get("tags", {})}
NAMES = ["Thika", "Juja", "Ruiru", "Kiambu", "Limuru", "Kikuyu", "Ngong", "Kitengela", "Athi River", "Ongata Rongai", "Ruaka",
         "Githurai", "Syokimau", "Utawala", "Ruai", "Tatu City", "Karen", "Kamulu", "Mlolongo", "Kibera", "Eastleigh", "Westlands", "Kasarani"]
PL = {n: tr.transform(*places[n]) for n in NAMES if n in places}
PL["CBD"] = tr.transform(36.8219, -1.2864)
PARKS = {"Nairobi National Park": tr.transform(36.84, -1.36), "Karura": tr.transform(36.835, -1.237)}

# static overlay: title band and legend band
static = Image.new("RGBA", (OW, OH), (0, 0, 0, 0)); d = ImageDraw.Draw(static)
d.rectangle([0, 0, OW, MAPY0], fill=(15, 17, 19, 255)); d.rectangle([0, MAPY0 + MAPS, OW, OH], fill=(15, 17, 19, 255))
d.text((52, 40), "Nairobi 1975 to 2023", font=TITLE, fill=INK)
d.text((54, 114), "2.1 million buildings, coloured by when their ground was first built on", font=SUBT, fill=DIM)
LX0, LX1, LY = 52, 1028, 1283
tf = lambda y: LX0 + (y - 1960) / (2023 - 1960) * (LX1 - LX0)
spans = [(1960, 1975), (1975, 1985), (1985, 1995), (1995, 2005), (2005, 2016), (2016, 2023)]
for k, (a, b) in enumerate(spans):
    d.rectangle([tf(a), LY, tf(b), LY + 7], fill=tuple(int(v * 255) for v in rgbc[k]) + (255,))
for y in [1975, 1985, 1995, 2005, 2016, 2023]:
    d.line([tf(y), LY + 7, tf(y), LY + 12], fill=DIM, width=1)
    d.text((tf(y), LY + 14), str(y), font=SANSL, fill=DIM, anchor="mt")
d.text((LX0, LY + 14), "earlier", font=SANSL, fill=FAINT, anchor="lt")
d.text((LX0, OH - 14), "Google Open Buildings v3 and 2.5D Temporal, DLR World Settlement Footprint Evolution, GHSL (EC JRC), OpenStreetMap", font=SANSL, fill=FAINT, anchor="ls")
d.text((LX1, OH - 14), "© Elias Omondi, 2026", font=SANSL, fill=FAINT, anchor="rs")
static = np.asarray(static).astype(np.float32) / 255

def overlay(img, cx, cy, w, t, site_label=None, site_alpha=0.0):
    im = Image.fromarray((img * 255).astype(np.uint8)); d = ImageDraw.Draw(im, "RGBA")
    mpp = w / MAPS
    def P(x, y): return ((x - (cx - w / 2)) / mpp, MAPY0 + ((cy + w / 2) - y) / mpp)
    la = float(np.clip((math.log(w) - math.log(14000)) / (math.log(30000) - math.log(14000)), 0, 1))
    if la > 0:
        for n, (x, y) in PL.items():
            px, py = P(x, y)
            if 30 < px < OW - 30 and MAPY0 + 15 < py < MAPY0 + MAPS - 15:
                d.text((px, py), n, font=LABF, fill=(255, 255, 255, int(235 * la)), anchor="mm", stroke_width=2, stroke_fill=(15, 17, 19, int(200 * la)))
        for n, (x, y) in PARKS.items():
            px, py = P(x, y)
            if 0 < px < OW and MAPY0 < py < MAPY0 + MAPS:
                d.text((px, py), n, font=PARKF, fill=(157, 181, 154, int(230 * la)), anchor="mm")
    if site_label and site_alpha > 0:
        a = int(255 * site_alpha)
        bb = d.textbbox((52, MAPY0 + 24), site_label, font=SITEF, anchor="lt")
        d.rounded_rectangle([bb[0] - 14, bb[1] - 10, bb[2] + 14, bb[3] + 12], radius=6, fill=(15, 17, 19, int(a * 0.78)))
        d.text((52, MAPY0 + 24), site_label, font=SITEF, fill=INK + (a,), anchor="lt", stroke_width=3, stroke_fill=(15, 17, 19, int(a * 0.8)))
    # scale bar, bottom right of the map
    for L in (100, 200, 500, 1000, 2000, 5000, 10000):
        if L / mpp >= 90: break
    bx1, by = LX1 - 10, MAPY0 + MAPS - 30; bx0 = bx1 - L / mpp
    d.line([bx0, by, bx1, by], fill=INK + (230,), width=2)
    for xx in (bx0, bx1): d.line([xx, by - 5, xx, by + 5], fill=INK + (230,), width=2)
    d.text(((bx0 + bx1) / 2, by - 9), f"{L // 1000} km" if L >= 1000 else f"{L} m", font=SANS, fill=INK + (230,), anchor="mb", stroke_width=2, stroke_fill=(15, 17, 19, 180))
    arr = np.asarray(im).astype(np.float32) / 255
    a = static[..., 3:4]; arr = arr * (1 - a) + static[..., :3] * a
    im = Image.fromarray((arr * 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    yi = int(math.floor(min(max(t, 1975), 2023)))
    if 1975.05 < t < 1985:
        d.text((LX1, 46), "1976 to 1985", font=DECF, fill=INK, anchor="rt")
        d.text((LX1, 112), "built by 1985, year not known", font=SANS, fill=DIM, anchor="rt")
    else:
        d.text((LX1, 40), str(yi), font=YEARF, fill=INK, anchor="rt")
    mx = tf(min(max(t, 1975), 2023))
    d.polygon([(mx - 6, LY - 10), (mx + 6, LY - 10), (mx, LY - 1)], fill=INK)
    return np.asarray(im)

def frame(cx, cy, w, t, label=None, la=0.0):
    img = np.empty((OH, OW, 3), np.float32); img[:] = BG
    img[MAPY0:MAPY0 + MAPS] = map_layer(cx, cy, w, t)
    return overlay(img, cx, cy, w, t, label, la)

# ---------- storyboard ----------
FULL = ((X0 + X1) / 2, (Y0 + Y1) / 2, X1 - X0)
LANG = (SITES["langata"]["cx"], SITES["langata"]["cy"], 3600.0)
EAST = (SITES["east"]["cx"], SITES["east"]["cy"], 9000.0)
def ss(u): u = min(max(u, 0), 1); return u * u * (3 - 2 * u)
def fly(a, b, u, peak=None):
    e = ss(u); c = 1 - (1 - e) ** 1.6 if peak is None else e
    lw = math.log(a[2]) + (math.log(b[2]) - math.log(a[2])) * e
    if peak: lw += (math.log(peak) - (math.log(a[2]) + math.log(b[2])) / 2) * math.sin(math.pi * e)
    return a[0] + (b[0] - a[0]) * c, a[1] + (b[1] - a[1]) * c, math.exp(lw)
LL = SITES["langata"]["label"]; EL = SITES["east"]["label"]
SEG = []   # (seconds, fn(u) -> (cx, cy, w, t, label, label_alpha))
SEG.append((1.2, lambda u: FULL + (1975, None, 0)))
SEG.append((11.0, lambda u: FULL + (1975 + 48 * ss(u) + 0.999 * ss(u), None, 0)))
SEG.append((1.5, lambda u: FULL + (2024, None, 0)))
SEG.append((2.8, lambda u: fly(FULL, LANG, u) + (2024, LL, ss((u - 0.7) / 0.3))))
SEG.append((1.4, lambda u: LANG + (2024 - 49 * ss(u), LL, 1)))
SEG.append((6.5, lambda u: LANG + (1975 + 49 * ss(u), LL, 1)))
SEG.append((1.3, lambda u: LANG + (2024, LL, 1)))
SEG.append((3.4, lambda u: fly(LANG, EAST, u, peak=26000) + (2024, LL if u < 0.5 else EL, 1 - ss(u / 0.25) if u < 0.5 else ss((u - 0.75) / 0.25))))
SEG.append((1.2, lambda u: EAST + (2024 - 39 * ss(u), EL, 1)))
SEG.append((6.5, lambda u: EAST + (1985 + 39 * ss(u), EL, 1)))
SEG.append((1.3, lambda u: EAST + (2024, EL, 1)))
SEG.append((3.0, lambda u: fly(EAST, FULL, u) + (2024, EL, 1 - ss(u / 0.3))))
SEG.append((3.0, lambda u: FULL + (2024, None, 0)))

if TEST:
    shots = {"full1975": FULL + (1975, None, 0), "full2000": FULL + (1980, None, 0), "full2023": FULL + (2024, None, 0),
             "mid": fly(FULL, LANG, 0.5) + (2024, None, 0), "lang1990": LANG + (1990, LL, 1), "lang2023": LANG + (2024, LL, 1),
             "east2005": EAST + (2005, EL, 1), "east2023": EAST + (2024, EL, 1)}
    for k, v in shots.items(): Image.fromarray(frame(*v)).save(f"test_{k}.png")
    sys.exit()

out = "day03_nairobi_motion.mp4"
p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{OW}x{OH}", "-r", str(FPS), "-i", "-",
                      "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", "-preset", "slow", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
n = 0
for sec, fn in SEG:
    N = int(round(sec * FPS))
    for i in range(N):
        p.stdin.write(frame(*fn(i / max(N - 1, 1))).tobytes()); n += 1
        if n % 60 == 0: print(n, flush=True)
p.stdin.close(); p.wait(); print("frames", n)
