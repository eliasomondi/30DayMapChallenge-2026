"""Day 9 #30DayMapChallenge (Urban-rural): No countryside in between."""
import json, numpy as np, geopandas as gpd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from pyproj import Transformer
from scipy.ndimage import gaussian_filter
for f in ["CG-SemiBold","CG-Medium","CG-MediumItalic","Barlow-Light","Barlow-Regular","Barlow-Medium","Barlow-SemiBold"]:
    fm.fontManager.addfont(f"fonts/{f}.ttf")
SER, SERI, SANS = "Cormorant SemiBold", "Cormorant Medium Italic", "Barlow"
BG = "#0D0F13"; INK = "#F1ECE2"; SUB = "#A8A39A"; GOLD = np.array([1.0, 0.70, 0.32]); DUST = np.array([0.55, 0.62, 0.75])
W, H, DPI = 4800, 6000, 600
frac = np.load("frac2km.npy"); lab = np.load("lab_t10_c1.npy", mmap_mode="r")
x0, y0, dx, dy, GW, GH = np.load("grid2km.npy"); GW, GH = int(GW), int(GH)
corr = {c["id"]: c for c in json.load(open("corr_t10_c1.json"))}

def find(lon, lat):
    best = min(corr.values(), key=lambda c: (c["centre"][0] - lon) ** 2 + (c["centre"][1] - lat) ** 2)
    return best
SPEC = [  # name, lon, lat of corridor centre (from the analysis)
    ("Shanghai to Nanjing", 120.54, 31.39), ("Beijing to Xingtai", 116.0, 38.98), ("Pearl River Delta", 113.52, 22.88),
    ("Greater Tokyo", 139.7, 35.93), ("Jakarta, Serang to Karawang", 106.83, -6.31), ("Cairo and the Nile Delta", 31.26, 30.48),
    ("Lille to Amsterdam", 4.53, 51.24), ("New York, Jersey Shore to Springfield", -73.74, 40.85), ("Los Angeles, Ventura to Redlands", -117.94, 33.96),
    ("São Paulo to Campinas", -46.77, -23.36), ("Johannesburg to Pretoria", 28.09, -26.07), ("Onitsha to Umuahia", 7.04, 5.83)]
spec = [(n, find(lo, la)) for n, lo, la in SPEC]
ids = [c["id"] for _, c in spec]
EXTRA = [("Lagos", 3.33, 6.61), ("Delhi", 77.21, 28.6), ("Dhaka", 90.39, 23.86), ("Buenos Aires", -58.52, -34.67)]

# ---------- world map (Equal Earth) ----------
tr = Transformer.from_crs(4326, "+proj=eqearth", always_xy=True)
rr, cc = np.nonzero(frac >= 10)
lon = x0 + (cc + 0.5) * dx; lat = y0 + (rr + 0.5) * dy
X, Y = tr.transform(lon, lat)
isc = np.isin(np.asarray(lab[rr, cc]), ids)
MW, MH = 4800, 2340
xmin, xmax = -17243959, 17243959; ymin, ymax = -6500000, 8400000
sx = MW / (xmax - xmin); sy = MH / (ymax - ymin); s = min(sx, sy)
px = ((X - xmin) * s + (MW - (xmax - xmin) * s) / 2).astype(int); py = ((ymax - Y) * s).astype(int)
ok = (px >= 0) & (px < MW) & (py >= 0) & (py < MH)
dust = np.zeros((MH, MW), np.float32); hot = np.zeros((MH, MW), np.float32)
np.add.at(dust, (py[ok & ~isc], px[ok & ~isc]), 1); np.add.at(hot, (py[ok & isc], px[ok & isc]), 1)
cty = gpd.read_file("/home/claude/day8/data/ne_10m_admin_0_countries.geojson")
fig = plt.figure(figsize=(W / DPI, H / DPI), dpi=DPI, facecolor=BG)
mtop = 0.905; mh = MH / H
ax = fig.add_axes([0, mtop - mh, 1, mh]); ax.axis("off"); ax.set_xlim(0, MW); ax.set_ylim(MH, 0)
def proj_xy(xy):
    x_, y_ = tr.transform(xy[:, 0], xy[:, 1]); return (np.asarray(x_) - xmin) * s + (MW - (xmax - xmin) * s) / 2, (ymax - np.asarray(y_)) * s
for g in cty.geometry:
    for p in (g.geoms if g.geom_type == "MultiPolygon" else [g]):
        a = np.asarray(p.exterior.coords)
        if (a[:, 1] < -60).all(): continue
        xx, yy = proj_xy(a); ax.fill(xx, yy, facecolor="#151921", edgecolor="#1E2430", lw=0.15, zorder=1)
img = np.zeros((MH, MW, 4), np.float32)
d = np.clip(dust, 0, 3); h = np.clip(hot, 0, 3)
ld = d * 0.35 + gaussian_filter(d, 1.5) * 0.9
lh = h * 0.9 + gaussian_filter(h, 1.2) * 1.8 + gaussian_filter(h, 5) * 2.5
rgb = ld[..., None] * DUST + lh[..., None] * GOLD
a_ = np.clip(np.maximum(ld * 1.2, lh * 1.2), 0, 1)
img[..., :3] = np.clip(rgb, 0, 1); img[..., 3] = a_
ax.imshow(img, extent=(0, MW, MH, 0), zorder=3, interpolation="lanczos")
# labels on the world map
OFF = {"Lille to Amsterdam": (-40, -60, "right"), "Beijing to Xingtai": (-30, -40, "right"), "Greater Tokyo": (30, -10, "left"), "Shanghai to Nanjing": (40, 20, "left"), "Pearl River Delta": (30, 20, "left"), "Cairo and the Nile Delta": (-30, -20, "right")}
def wlabel(name, lo, la, big):
    xx, yy = proj_xy(np.array([[lo, la]])); ox_, oy_, ha_ = OFF.get(name, (18, -10, "left"))
    ax.text(xx[0] + ox_, yy[0] + oy_, name, fontfamily=SANS, fontweight="medium" if big else "regular", fontsize=5.6 if big else 5.0,
            color="#FFD7A0" if big else "#9FB0C8", ha=ha_, va="bottom", zorder=5)
for n, c in spec:
    wlabel(n.split(",")[0].replace(" to ", " to "), c["centre"][0], c["centre"][1], True)
for n, lo, la in EXTRA: wlabel(n, lo, la, False)

# ---------- specimens, all at one scale ----------
WIN_KM = 600; cols, rows = 4, 3
gx0, gy0, gw, gh = 0.045, 0.072, 0.91, 0.42
cw = gw / cols; chh = gh / rows
fig.text(0.05, gy0 + gh + 0.006, "Twelve of the longest, all drawn at the same scale", fontfamily=SANS, fontweight="medium", fontsize=8.5, color=INK, va="bottom")
for k, (n, c) in enumerate(spec):
    i, j = k % cols, k // cols
    axs = fig.add_axes([gx0 + i * cw + 0.008, gy0 + (rows - 1 - j) * chh + 0.03, cw - 0.016, chh - 0.036]); axs.set_facecolor(BG); axs.axis("off")
    lo0, la0 = (c["end_a"][0] + c["end_b"][0]) / 2, (c["end_a"][1] + c["end_b"][1]) / 2; kx = 111.32 * np.cos(np.radians(la0)); ky = 110.57
    aspect = (chh - 0.036) * H / ((cw - 0.016) * W); hw = WIN_KM / 2; hh = hw * aspect
    c0 = int((lo0 - hw / kx - x0) / dx); c1 = int((lo0 + hw / kx - x0) / dx); r0 = int((la0 + hh / ky - y0) / dy); r1 = int((la0 - hh / ky - y0) / dy)
    sub = np.asarray(lab[r0:r1, c0:c1]); f = frac[r0:r1, c0:c1].astype(float)
    me = (sub == c["id"]).astype(float); other = ((f >= 10) & (sub != c["id"])).astype(float)
    rgbs = np.zeros(sub.shape + (3,))
    rgbs += (other * 0.35)[..., None] * DUST
    rgbs += (me * (0.55 + 0.45 * np.clip(f / 60, 0, 1)))[..., None] * GOLD + gaussian_filter(me, 1.0)[..., None] * GOLD * 0.25
    base = np.array(matplotlib.colors.to_rgb(BG))
    axs.imshow(np.clip(base + rgbs, 0, 1), extent=(-hw, hw, -hh, hh), interpolation="nearest")
    axs.set_xlim(-hw, hw); axs.set_ylim(-hh, hh)
    fig.text(gx0 + i * cw + 0.008, gy0 + (rows - 1 - j) * chh + 0.022, n, fontfamily=SANS, fontweight="medium", fontsize=6.4, color=INK, va="top")
    fig.text(gx0 + i * cw + 0.008, gy0 + (rows - 1 - j) * chh + 0.010, f"{c['len_km']} km end to end, {c['pop_m']:.0f} million people", fontfamily=SANS, fontweight="light", fontsize=5.8, color=SUB, va="top")
# scale bar under the specimens
sbx, sby = 0.955, gy0 + gh + 0.009
L100 = 100 / WIN_KM * (cw - 0.016)
fig.lines.append(plt.Line2D([sbx - L100, sbx], [sby, sby], transform=fig.transFigure, color=INK, lw=0.8))
fig.text(sbx - L100 / 2, sby + 0.004, "100 km", fontfamily=SANS, fontsize=6, color=INK, ha="center", va="bottom")

# ---------- title, notes, credits ----------
fig.text(0.05, 0.965, "No countryside in between", fontfamily=SER, fontsize=34, color=INK, va="top")
fig.text(0.05, 0.048, "A corridor is one unbroken stretch of built-up land: 2 km cells with\nbuildings on at least 10% of the ground, gaps of up to 2 km bridged.\nLength is the farthest distance between two of its edges.",
         fontfamily=SANS, fontweight="light", fontsize=5.8, color="#7F7B74", va="top", linespacing=1.45)
fig.text(0.95, 0.048, "Data from GHSL built-up surface 2020 and population 2025 (European Commission JRC) and Natural Earth",
         fontfamily=SANS, fontweight="light", fontsize=5.8, color="#7F7B74", ha="right", va="top", linespacing=1.45)
fig.text(0.95, 0.036, "© Elias Omondi, 2026", fontfamily=SANS, fontweight="light", fontsize=5.8, color="#7F7B74", ha="right", va="top")
fig.savefig("day09_urban_rural_no_countryside_in_between.png", dpi=DPI, facecolor=BG)
print("saved")
