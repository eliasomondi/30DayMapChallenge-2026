"""Day 11 #30DayMapChallenge (Sound): the Hunga Tonga pressure wave going around the world."""
import sys, math, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from hunga import front_angle, front_km, lap, passages, TONGA, T0_UTC

W, H = 1080, 1350
FPS = 30
LAND = np.load("land01.npy")
F = {k: f"fonts/{v}.ttf" for k, v in dict(ser="CG-SemiBold", seri="CG-MediumItalic", sans="Barlow-Regular",
                                            sansl="Barlow-Light", sansm="Barlow-Medium", sansb="Barlow-SemiBold").items()}
def font(k, s): return ImageFont.truetype(F[k], s)

BG = np.array([7, 9, 14]) / 255
OCEAN = np.array([16, 24, 38]) / 255
LANDC = np.array([46, 56, 72]) / 255
WAVE = np.array([255, 214, 150]) / 255
INK = (240, 234, 222); SUB = (160, 156, 148); DIM = (110, 108, 104); GOLD = (255, 200, 120)

# ---------------- timeline (video seconds -> hours after eruption) ----------------
INTRO, ERUPT = 2.0, 2.0          # globe on Tonga, then eruption
LAP1_END_S, LAP1_END_H = 30.0, 36.0
LAPS_END_S, LAPS_END_H = 41.0, 128.0
OUTRO_END = 48.0
NFR = int(OUTRO_END * FPS)

def hours_at(sec):
    if sec < ERUPT: return 0.0
    if sec < LAP1_END_S:  # ease-in so the first minutes are visible
        u = (sec - ERUPT) / (LAP1_END_S - ERUPT)
        return LAP1_END_H * (0.35 * u ** 2 + 0.65 * u) if u < 1 else LAP1_END_H
    if sec < LAPS_END_S:
        u = (sec - LAP1_END_S) / (LAPS_END_S - LAP1_END_S)
        u = u * u * (3 - 2 * u)
        return LAP1_END_H + (LAPS_END_H - LAP1_END_H) * u
    return LAPS_END_H

# ---------------- camera ----------------
def slerp(a, b, u):
    (lo1, la1), (lo2, la2) = a, b
    p1 = np.array([math.cos(math.radians(la1)) * math.cos(math.radians(lo1)), math.cos(math.radians(la1)) * math.sin(math.radians(lo1)), math.sin(math.radians(la1))])
    p2 = np.array([math.cos(math.radians(la2)) * math.cos(math.radians(lo2)), math.cos(math.radians(la2)) * math.sin(math.radians(lo2)), math.sin(math.radians(la2))])
    om = math.acos(np.clip(p1 @ p2, -1, 1))
    if om < 1e-6: return a
    p = (math.sin((1 - u) * om) * p1 + math.sin(u * om) * p2) / math.sin(om)
    return (math.degrees(math.atan2(p[1], p[0])), math.degrees(math.asin(np.clip(p[2], -1, 1))))

# keyframes: (hour, (lon, lat)) the camera looks at
CAM = [(0, (-175.4, -12.0)), (4, (-150.0, 5.0)), (9, (-95.0, 15.0)), (13.9, (25.0, 8.0)), (17.6, (8.0, 18.0)),
       (24, (60.0, 10.0)), (36, (-170.0, -10.0)), (60, (-40.0, 10.0)), (90, (60.0, 5.0)), (128, (150.0, -5.0))]
def camera(h):
    for (h1, c1), (h2, c2) in zip(CAM[:-1], CAM[1:]):
        if h <= h2:
            u = (h - h1) / (h2 - h1); u = u * u * (3 - 2 * u)
            return slerp(c1, c2, u)
    return CAM[-1][1]

# ---------------- globe geometry ----------------
GR = 470                         # globe radius in px
GCX, GCY = W // 2, 690
yy, xx = np.mgrid[0:H, 0:W]
X = (xx - GCX) / GR; Y = -(yy - GCY) / GR
RHO = np.sqrt(X ** 2 + Y ** 2)
DISC = RHO <= 1.0
Xd, Yd, Rd = X[DISC], Y[DISC], RHO[DISC]
Cc = np.arcsin(np.clip(Rd, 0, 1)); SINC, COSC = np.sin(Cc), np.cos(Cc)
LT, LNT = math.radians(TONGA[1]), math.radians(TONGA[0])
# stars and atmosphere glow (static)
rng = np.random.default_rng(3)
STARS = np.zeros((H, W)); n = 900
sx, sy = rng.integers(0, W, n), rng.integers(0, H, n); STARS[sy, sx] = rng.random(n) ** 3 * 0.7
STARS[DISC] = 0
HALO = np.clip(1 - (RHO - 1) / 0.06, 0, 1) * (RHO > 1) * 0.35

def project(lon0, lat0):
    p0 = math.radians(lat0)
    lat = np.arcsin(COSC * math.sin(p0) + np.where(Rd > 0, Yd * SINC * math.cos(p0) / np.maximum(Rd, 1e-9), 0))
    lon = math.radians(lon0) + np.arctan2(Xd * SINC, Rd * COSC * math.cos(p0) - Yd * SINC * math.sin(p0))
    return lat, lon

def to_screen(lon, lat, lon0, lat0):
    p, l = math.radians(lat), math.radians(lon); p0, l0 = math.radians(lat0), math.radians(lon0)
    cosc = math.sin(p0) * math.sin(p) + math.cos(p0) * math.cos(p) * math.cos(l - l0)
    x = math.cos(p) * math.sin(l - l0); y = math.cos(p0) * math.sin(p) - math.sin(p0) * math.cos(p) * math.cos(l - l0)
    return GCX + x * GR, GCY - y * GR, cosc

def ring_field(theta, h):
    """Brightness of the wave at angular distance theta (radians) from Tonga at hour h."""
    if h <= 0: return np.zeros_like(theta)
    tf = float(front_angle(h)); km = float(front_km(h))
    d = (theta - tf) * 6371.0                                     # km relative to the front
    going_out = (km / 6371.0) % (2 * np.pi) <= np.pi
    behind = -d if going_out else d                               # positive = already passed
    core = np.exp(-(d / 140.0) ** 2)
    trail = np.where(behind > 0, np.exp(-behind / 650.0) * (0.5 + 0.5 * np.cos(behind / 320.0 * 2 * np.pi)) * 0.28, 0)
    amp = math.exp(-h / 75.0) * 0.8 + 0.2
    focus = 1 / math.sqrt(max(math.sin(tf), 0.18))               # brighter where the ring closes in
    return np.clip((core + trail) * amp * min(focus, 2.2) * 0.9, 0, 1.6)

CITIES = [("Nairobi", 36.82, -1.29, 3, True), ("London", -0.13, 51.51, 0, False), ("Anchorage", -149.9, 61.22, -9, False),
          ("Tokyo", 139.69, 35.69, 9, False), ("Sydney", 151.21, -33.87, 11, False), ("Los Angeles", -118.24, 34.05, -8, False),
          ("São Paulo", -46.63, -23.55, -3, False), ("Cape Town", 18.42, -33.92, 2, False), ("Delhi", 77.21, 28.61, 5.5, False),
          ("Cairo", 31.24, 30.04, 2, False)]
CITY_T = {c[0]: passages(c[1], c[2]) for c in CITIES}

def local_time(h, off):
    m = int(round(((T0_UTC + h + off) % 24) * 60)); return f"{m // 60:02d}:{m % 60:02d}"

def frame(i):
    sec = i / FPS; h = hours_at(sec)
    lon0, lat0 = camera(h)
    lat, lon = project(lon0, lat0)
    li = np.clip(((90 - np.degrees(lat)) * 10).astype(int), 0, 1799)
    lj = np.clip(((np.degrees(lon) + 180) % 360 * 10).astype(int), 0, 3599)
    landm = LAND[li, lj].astype(float)
    theta = np.arccos(np.clip(np.sin(LT) * np.sin(lat) + np.cos(LT) * np.cos(lat) * np.cos(lon - LNT), -1, 1))
    shade = 0.55 + 0.45 * COSC
    base = (OCEAN[None] * (1 - landm[:, None]) + LANDC[None] * landm[:, None]) * shade[:, None]
    r = ring_field(theta, h)
    # eruption flash at Tonga
    if ERUPT <= sec < ERUPT + 1.6:
        k = 1 - (sec - ERUPT) / 1.6
        r = r + np.exp(-(theta * 6371 / 260.0) ** 2) * k * 2.0
    col = base + WAVE[None] * r[:, None] * (0.75 + 0.25 * COSC[:, None])
    img = np.zeros((H, W, 3)) + BG
    img += STARS[..., None] * np.array([0.8, 0.85, 1.0])
    img += HALO[..., None] * np.array([0.25, 0.35, 0.55])
    img[DISC] = col
    im = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8))
    glow = im.filter(ImageFilter.GaussianBlur(9))
    im = Image.blend(im, Image.fromarray(np.maximum(np.asarray(im), np.asarray(glow))), 0.6)
    dr = ImageDraw.Draw(im)
    # Tonga marker
    tx, ty, tc = to_screen(*TONGA, lon0, lat0)
    if tc > 0.05:
        dr.ellipse([tx - 4, ty - 4, tx + 4, ty + 4], outline=GOLD, width=2)
        if h < 6: dr.text((tx + 10, ty + 4), "Hunga Tonga", font=font("sansm", 22), fill=GOLD)
    # cities: dot, flash on each passage, label with local time at first passage
    for name, clo, cla, off, star in CITIES:
        cx, cy, cc = to_screen(clo, cla, lon0, lat0)
        if cc < 0.12: continue
        ts = CITY_T[name]; past = [t for t in ts if t <= h]
        dr.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=INK if past else DIM)
        for t in past:
            k = max(0.0, 1 - (h - t) / (1.2 if t < 36 else 4.0))
            if k > 0:
                rr = 6 + (1 - k) * 26
                dr.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], outline=(255, 214, 150), width=2)
        if past and h < 40 and sec < LAPS_END_S:
            lab = f"{name}  {local_time(past[0], off)}"
            dr.text((cx + 9, cy - 13), lab, font=font("sansb" if star else "sansm", 25 if star else 21),
                    fill=GOLD if star else INK)
    if sec < ERUPT + 1.0:
        a = int(255 * min(1, sec / 0.5) * (1 if sec < ERUPT else max(0, 1 - (sec - ERUPT))))
        lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
        f = font("sansm", 30); txt = "Sound on"; tw = dl.textlength(txt, font=f)
        dl.rounded_rectangle([W / 2 - tw / 2 - 26, 1188, W / 2 + tw / 2 + 26, 1240], radius=26, outline=(255, 214, 150, a), width=2)
        dl.text((W / 2 - tw / 2, 1196), txt, font=f, fill=(255, 214, 150, a))
        im = Image.alpha_composite(im.convert("RGBA"), lay).convert("RGB"); dr = ImageDraw.Draw(im)
    if sec > LAPS_END_S:
        a = min(1.0, (sec - LAPS_END_S) / 1.2)
        dark = Image.new("RGB", im.size, (7, 9, 14)); im = Image.blend(im, dark, 0.72 * a); dr = ImageDraw.Draw(im)
        lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); dl = ImageDraw.Draw(lay); A = int(255 * a)
        lines = [("ser", 54, "It went around the world", INK), ("ser", 54, "four times one way", INK), ("ser", 54, "and three times the other", INK)]
        y = 470
        for k, s_, t_, c_ in lines:
            f = font(k, s_); dl.text((W / 2 - dl.textlength(t_, font=f) / 2, y), t_, font=f, fill=c_ + (A,)); y += 68
        y += 40
        small = ["Booms were heard in Alaska, 10,000 km away.", "Barometers in Britain felt it pass eight times in five days.",
                 "It reached Nairobi about 14 hours after the eruption, around 9 pm."]
        for t_ in small:
            f = font("sans", 27); dl.text((W / 2 - dl.textlength(t_, font=f) / 2, y), t_, font=f, fill=SUB + (A,)); y += 44
        im = Image.alpha_composite(im.convert("RGBA"), lay).convert("RGB"); dr = ImageDraw.Draw(im)
    # header and clock
    dr.text((60, 52), "The loudest sound of our time", font=font("ser", 58), fill=INK)
    if h > 0:
        utc = T0_UTC + h; day = 15 + int(utc // 24); hh = utc % 24
        dr.text((62, 128), f"{day} January 2022   {int(hh):02d}:{int((hh % 1) * 60):02d} UTC", font=font("sansm", 27), fill=INK)
        dr.text((62, 164), f"{h:5.1f} hours after the eruption", font=font("sansl", 24), fill=SUB)
    else:
        dr.text((62, 128), "15 January 2022, Hunga Tonga volcano, South Pacific", font=font("sansm", 27), fill=INK)
    # footer
    dr.text((60, H - 92), "Pressure wave front from the 2022 Hunga Tonga eruption, timed at 315 m/s and checked against",
            font=font("sansl", 19), fill=DIM)
    dr.text((60, H - 68), "barometer readings in Britain. City times are local, at first passage. Data: Burt 2022, Natural Earth",
            font=font("sansl", 19), fill=DIM)
    dr.text((60, H - 40), "© Elias Omondi, 2026",
            font=font("sansl", 19), fill=DIM)
    return im

if __name__ == "__main__":
    for s in [float(x) for x in sys.argv[1:]]:
        frame(int(s * FPS)).save(f"test_{s:05.1f}.png")
        print(s, round(hours_at(s), 2))
