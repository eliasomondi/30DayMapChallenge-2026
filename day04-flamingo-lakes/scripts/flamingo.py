"""Day 4 #30DayMapChallenge (Clusters): the flamingo lakes.
13,225 GBIF records of lesser flamingo (Phoeniconaias minor), East Africa 1990 to 2025, clustered with DBSCAN
(sightings within 7 km of each other, at least 20 per cluster)."""
import json, math, os
import numpy as np, pandas as pd, geopandas as gpd
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy.ndimage import map_coordinates, gaussian_filter

OW, OH, SS = 1080, 1350, 2
W, H = OW * SS, OH * SS
LON0, LON1, LAT0, LAT1 = 34.25, 40.45, -4.35, 1.0
MAPT, MAPB = 300, 1250                                    # map rows (output px)
# simple equirectangular with cos(lat) correction, fitted to the frame width
k = math.cos(math.radians((LAT0 + LAT1) / 2))
sx = W / ((LON1 - LON0) * k)
def P(lon, lat):
    return (np.asarray(lon) - LON0) * k * sx, MAPT * SS + (LAT1 - np.asarray(lat)) * sx
MAPH = int(round((LAT1 - LAT0) * sx))

df = pd.read_csv("flamingo_clustered.csv")
NAMES = {0: "Nakuru and Elementaita", 5: "Ngorongoro Crater", 6: "Amboseli", 10: "Momella Lakes", 8: "Sabaki estuary",
         13: "Lake Ndutu", 3: "Lake Bogoria", 1: "Lake Naivasha", 7: "Lake Manyara", 2: "Lake Magadi", 23: "Seronera",
         12: "Engaruka", 4: "Lake Baringo", 11: "Lake Natron", 20: "Empakaai Crater", 14: "Mida Creek"}
OUTSIDE = {9: "Queen Elizabeth NP, Uganda", 15: "Lakes Abijatta and Shalla, Ethiopia", 16: "Bishoftu crater lakes, Ethiopia"}
g = df[df.cl >= 0].groupby("cl").agg(n=("lat", "size"), lat=("lat", "median"), lon=("lon", "median"),
                                     flock=("count", lambda s: float(s[s > 0].median()) if (s > 0).any() else 0))
PINKS = ["#F25C8A", "#FF8BA7", "#E0457B", "#F79AB3", "#D93A6E", "#FF6F96", "#F27BA0", "#C9306A", "#FFA3BC", "#EB5F8F"]
order = g.sort_values("n", ascending=False).index.tolist()
COL = {c: tuple(int(PINKS[i % len(PINKS)][j:j + 2], 16) for j in (1, 3, 5)) for i, c in enumerate(order)}

# ---------- terrain (ETOPO1, 0.03 deg, true scale) ----------
et = np.load("/home/claude/day4m/etopo.npy").astype(np.float32)   # lon 17..47, lat 18..-19
xs = np.arange(W); ys = np.arange(MAPH)
lon = LON0 + (xs + 0.5) / sx / k; lat = LAT1 - (ys + 0.5) / sx
LO, LA = np.meshgrid(lon, lat)
z = map_coordinates(et, [(18 - LA) / 0.03 - 0.5, (LO - 17) / 0.03 - 0.5], order=3, mode="nearest")
z = gaussian_filter(z, 2.0)
mpp = 111320 / sx
gy_, gx_ = np.gradient(z, mpp)
slope = np.arctan(np.hypot(gx_, -gy_)); asp = np.arctan2(-gx_, gy_)
alt, az = math.radians(38), math.radians(315)
rel = (np.sin(alt) * np.cos(slope) + np.cos(alt) * np.sin(slope) * np.cos(az - asp)) / math.sin(alt)
def ramp(stops, v):
    t = np.array([s[0] for s in stops], np.float32); c = np.array([s[1] for s in stops], np.float32) / 255
    return np.stack([np.interp(v, t, c[:, i]) for i in range(3)], -1)
landc = ramp([(0, (247, 243, 238)), (600, (244, 238, 232)), (1200, (236, 226, 219)), (1800, (224, 209, 202)), (2600, (208, 190, 184)), (4500, (190, 170, 166))], z)
seac = np.array([222, 229, 233], np.float32) / 255
terr = np.where((z > 0)[..., None], landc * np.clip(0.80 + 0.20 * rel, 0.68, 1.10)[..., None], seac)
PAPER = (248, 243, 239)
img = np.zeros((H, W, 3), np.float32); img[:] = np.array(PAPER) / 255
img[MAPT * SS:MAPT * SS + MAPH] = terr[:H - MAPT * SS]
im = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)).convert("RGBA")
bd = ImageDraw.Draw(im, "RGBA")
for path, kw in [("/home/claude/day4m/data/ne_50m_admin_0_boundary_lines_land.geojson", dict(fill=(170, 150, 150, 170), width=2)),
                 ("/home/claude/day4m/data/ne_50m_coastline.geojson", dict(fill=(160, 170, 178, 255), width=2))]:
    gg = gpd.read_file(path).cx[LON0 - 1:LON1 + 1, LAT0 - 1:LAT1 + 1]
    for geom in gg.geometry:
        for part in getattr(geom, "geoms", [geom]):
            a = np.asarray(part.coords); x, y = P(a[:, 0], a[:, 1]); bd.line(list(zip(x, y)), **kw)

# ---------- glow per cluster ----------
glow = np.zeros((H, W, 3), np.float32); dens = np.zeros((H, W), np.float32)
x, y = P(df.lon.values, df.lat.values)
inside = (x >= 0) & (x < W) & (y >= MAPT * SS) & (y < MAPT * SS + MAPH)
for c in order:
    m = inside & (df.cl.values == c)
    if not m.any(): continue
    d = np.zeros((H, W), np.float32)
    np.add.at(d, (y[m].astype(int), x[m].astype(int)), 1.0)
    d = gaussian_filter(d, 14 * SS / 2)
    glow += d[..., None] * (np.array(COL[c]) / 255)[None, None]; dens += d
a = np.clip(dens / (dens.max() * 0.02 + 1e-9), 0, 1) ** 0.6 * 0.55
colg = glow / np.maximum(dens, 1e-9)[..., None]
base = np.asarray(im.convert("RGB")).astype(np.float32) / 255
base = base * (1 - a[..., None]) + colg * a[..., None]
im = Image.fromarray((np.clip(base, 0, 1) * 255).astype(np.uint8)).convert("RGBA")
lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay, "RGBA")
# dots: one per sighting location, sized by sightings there
q2 = df[inside].assign(la=lambda t: (t.lat / 0.02).round() * 0.02, lo=lambda t: (t.lon / 0.02).round() * 0.02)
loc = q2.groupby(["la", "lo", "cl"]).agg(k=("lat", "size"), lat=("lat", "mean"), lon=("lon", "mean")).reset_index()
for r_ in loc.itertuples():
    px_, py_ = P(r_.lon, r_.lat)
    rad = (1.8 + 2.1 * math.log1p(r_.k)) * SS
    col = COL[r_.cl] if r_.cl >= 0 else (190, 170, 175)
    d.ellipse([px_ - rad, py_ - rad, px_ + rad, py_ + rad], fill=col + (200 if r_.cl >= 0 else 120,), outline=(255, 255, 255, 90) if r_.cl >= 0 else None)
im = Image.alpha_composite(im, lay); d = ImageDraw.Draw(im, "RGBA")
d.rectangle([0, 0, W, MAPT * SS], fill=PAPER + (255,))

F = "/home/claude/fonts/"
def font(n, s, v=None):
    f = ImageFont.truetype(F + n, s * SS)
    if v: f.set_variation_by_name(v)
    return f
TITLE = font("CG.ttf", 58, "SemiBold"); SUB = font("CGI.ttf", 23, "Medium Italic"); LAB = font("Barlow-SemiBold.ttf", 16)
LABS = font("Barlow-Regular.ttf", 13); SANS = font("Barlow-Regular.ttf", 15); SANSM = font("Barlow-Medium.ttf", 15); SANSL = font("Barlow-Light.ttf", 12)
INK = (52, 30, 40); DIM = (120, 96, 104); FAINT = (150, 132, 136)
OFF = {0: (18, -6), 3: (16, 0), 4: (16, 0), 1: (16, 8), 2: (16, 0), 11: (16, -4), 12: (16, 6), 20: (-16, -10), 5: (-18, 0), 13: (-16, 0),
       23: (-16, 0), 7: (16, 6), 10: (16, 0), 6: (18, 0), 8: (-16, -14), 14: (-16, 8)}
for c, name in NAMES.items():
    if c not in g.index: continue
    lx, ly = P(g.lon[c], g.lat[c]); ox, oy = OFF.get(c, (16, 0)); right = ox < 0
    tx, ty = lx + ox * SS, ly + oy * SS
    dk = tuple(int(v * 0.55) for v in COL[c])
    d.text((tx, ty), name, font=LAB, fill=dk, anchor="rm" if right else "lm", stroke_width=3, stroke_fill=PAPER)
    d.text((tx, ty + 17 * SS), f"{int(g.n[c]):,} sightings", font=LABS, fill=DIM, anchor="rm" if right else "lm", stroke_width=3, stroke_fill=PAPER)

L = 52 * SS
d.text((L, 44 * SS), "The flamingo lakes", font=TITLE, fill=INK)
d.text((L, 116 * SS), "13,225 sightings of lesser flamingos, 1990 to 2025, clustered into the places they gather", font=SUB, fill=DIM)
d.text((L, 160 * SS), "Each dot is a spot where people logged lesser flamingos, larger where they were logged more often.", font=SANS, fill=DIM)
d.text((L, 181 * SS), "Sightings within 7 km of each other form a cluster, and each cluster gets its own shade of pink.", font=SANS, fill=DIM)
# typical flock size panel
top = g.loc[[c for c in order if c in NAMES]].head(8)
d.text((L, 220 * SS), "Typical flock logged", font=SANSM, fill=INK)
for i, (c, r_) in enumerate(top.sort_values("flock", ascending=False).iterrows()):
    xx = L + (i % 4) * 250 * SS; yy = (244 + (i // 4) * 22) * SS
    d.text((xx, yy), f"{NAMES[c]}  ", font=SANSL, fill=DIM)
    tw = d.textlength(f"{NAMES[c]}  ", font=SANSL)
    d.text((xx + tw, yy), f"{int(r_.flock):,}", font=SANSM, fill=tuple(int(v * 0.6) for v in COL[c]))
out_txt = "Outside this view: " + ", ".join(f"{OUTSIDE[c]} ({int(g.n[c]):,})" for c in OUTSIDE if c in g.index)
d.rectangle([0, (MAPB) * SS, W, H], fill=PAPER + (255,))
d.text((L, (MAPB + 18) * SS), out_txt, font=SANSL, fill=DIM)
d.text((L, (MAPB + 40) * SS), "Data from GBIF (mostly eBird), lesser flamingo records 1990 to 2025. Clusters by DBSCAN. Terrain from NOAA ETOPO1, borders from Natural Earth.", font=SANSL, fill=FAINT)
d.text((L, (MAPB + 60) * SS), "Sightings follow where birdwatchers go, so busy park lakes show more than remote ones.", font=SANSL, fill=FAINT)
d.text((W - L, (MAPB + 60) * SS), "© Elias Omondi, 2026", font=SANSL, fill=FAINT, anchor="ra")
im.convert("RGB").resize((OW, OH), Image.LANCZOS).save("day04_flamingo_lakes.png")
json.dump({"clusters": int(len(g)), "noise_pct": round(100 * float((df.cl < 0).mean()), 1),
           "table": {NAMES.get(c, OUTSIDE.get(c, str(c))): {"n": int(r.n), "typical_flock": r.flock} for c, r in g.sort_values("n", ascending=False).iterrows()}},
          open("report.json", "w"), indent=1)
print("ok")
