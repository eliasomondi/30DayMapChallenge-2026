"""Day 1 #30DayMapChallenge (Points): Africa's fire season as a moving belt.
NASA FIRMS VIIRS S-NPP 375 m detections, 2025, vegetation fires only (type 0, nominal and high confidence),
played day by day. Each detection flares bright on its day, then cools to an ember over about a week.
Usage: python3 fire_motion.py test   (a few stills)   |   python3 fire_motion.py   (full video)
"""
import sys, os, subprocess, json
import numpy as np, pandas as pd, geopandas as gpd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from matplotlib.colors import to_rgb
from pyproj import Transformer
from PIL import Image
from scipy.ndimage import gaussian_filter
import io

D = "/home/claude/day1"; OUT = f"{D}/out"; FR = f"{OUT}/fframes"
TEST = len(sys.argv) > 1 and sys.argv[1] == "test"
OW, OH, DPI = 1080, 1350, 200
FPD = 2                      # frames per day
HOLD = 45                    # frames held at the end
for f in ["SemiBold", "Regular", "Medium", "Light"]:
    fm.fontManager.addfont(f"/home/claude/day2/fonts/BarlowCondensed-{f}.ttf")
for f in ["CG-SemiBold", "CG-Medium", "CG-MediumItalic"]:
    fm.fontManager.addfont(f"/home/claude/day2/fonts/{f}.ttf")
SANS = "Barlow Condensed"; SERIF = "Cormorant SemiBold"; SERIF_I = "Cormorant Medium Italic"
BG = "#07080B"; LAND = "#15161A"; EDGE = "#2C2E35"; INK = "#F4EFE6"; SUB = "#B9B4AA"; DIM = "#7E7A72"
CRS = "+proj=laea +lat_0=3 +lon_0=20 +datum=WGS84 +units=m +no_defs"
tr = Transformer.from_crs("EPSG:4326", CRS, always_xy=True)

# ---------- frame geometry ----------
MAP_TOP, MAP_BOT = 262, OH - 70           # pixel rows for the map
ne = gpd.read_file(f"{D}/data/ne_10m_admin_0_countries.geojson")
af = ne[ne["CONTINENT"] == "Africa"].to_crs(CRS); land = af.dissolve()
minx, miny, maxx, maxy = land.total_bounds
mh, mw = MAP_BOT - MAP_TOP, OW
s_ = max((maxx - minx) * 1.04 / mw, (maxy - miny) * 1.04 / mh)
cx, cy = (minx + maxx) / 2, (miny + maxy) / 2
X0, X1 = cx - s_ * mw / 2, cx + s_ * mw / 2; Y0, Y1 = cy - s_ * mh / 2, cy + s_ * mh / 2

# ---------- data ----------
df = pd.read_parquet(f"{OUT}/firms_viirs_snpp_africa_2025_clean.parquet", columns=["latitude", "longitude", "day_of_year"])
x, y = tr.transform(df["longitude"].values, df["latitude"].values)
col = ((x - X0) / s_).astype(np.int32); row = (MAP_TOP + (Y1 - y) / s_).astype(np.int32)
ok = (col >= 0) & (col < OW) & (row >= 0) & (row < OH)
day = df["day_of_year"].values[ok]; idx = (row[ok] * OW + col[ok]).astype(np.int64)
order = np.argsort(day, kind="stable"); day, idx = day[order], idx[order]
bounds = np.searchsorted(day, np.arange(1, 367))
lat = df["latitude"].values
north = np.bincount(df["day_of_year"].values[lat > 0], minlength=367)[1:366].astype(float)
south = np.bincount(df["day_of_year"].values[lat <= 0], minlength=367)[1:366].astype(float)
def smooth(v): return np.convolve(np.r_[v[-3:], v, v[:3]], np.ones(7) / 7, "valid")
north_s, south_s = smooth(north), smooth(south)
print("points", len(day), "peak north", int(north.max()), "peak south", int(south.max()))

# ---------- static layers: base (land) and overlay (text, borders, chart frame) ----------
def grab(fig, transparent=False):
    b = io.BytesIO(); fig.savefig(b, dpi=DPI, format="png", transparent=transparent, facecolor=(None if transparent else BG)); b.seek(0)
    plt.close(fig); return np.asarray(Image.open(b).convert("RGBA")).astype("float32") / 255
def canvas(transparent):
    fig = plt.figure(figsize=(OW / DPI, OH / DPI), dpi=DPI)
    if transparent: fig.patch.set_alpha(0)
    else: fig.patch.set_facecolor(BG)
    ax = fig.add_axes([0, 1 - MAP_BOT / OH, 1, mh / OH]); ax.set_xlim(X0, X1); ax.set_ylim(Y0, Y1); ax.axis("off")
    if transparent: ax.patch.set_alpha(0)
    return fig, ax
fig, ax = canvas(False)
land.plot(ax=ax, color=LAND, linewidth=0)
base = grab(fig)[..., :3]

fig, ax = canvas(True)
af.boundary.plot(ax=ax, color=EDGE, linewidth=0.35, alpha=0.9)
land.boundary.plot(ax=ax, color="#3A3C44", linewidth=0.5)
ex = np.linspace(-20, 52, 300); qx, qy = tr.transform(ex, np.zeros_like(ex))
ax.plot(qx, qy, color="#6E6A62", lw=0.6, ls=(0, (1.5, 3)), alpha=0.9)
qx0, qy0 = tr.transform(-17.5, 0.0)
ax.text(qx0, qy0 + 60_000, "Equator", fontfamily=SANS, fontsize=6.5, color=DIM, va="bottom")
fig.text(0.055, 1 - 38 / OH, "The fire belt", fontfamily=SERIF, fontsize=27, color=INK, va="top")
fig.text(0.057, 1 - 128 / OH, "Fires seen from space across Africa in 2025, one day at a time", fontfamily=SERIF_I, fontsize=11, color=SUB, va="top")
fig.text(0.057, 1 - 168 / OH, "Most are set on purpose in the dry season, to clear fields and bring up fresh grass.", fontfamily=SANS, fontsize=8.2, color=DIM, va="top")
fig.text(0.057, 1 - 190 / OH, "The burning follows the dry season north of the equator, then south of it.", fontfamily=SANS, fontsize=8.2, color=DIM, va="top")
fig.text(0.055, 34 / OH, "Data from NASA FIRMS, VIIRS S-NPP 375 m, vegetation fires only (8.4 million detections).", fontfamily=SANS, fontsize=6.2, color=DIM, va="bottom")
fig.text(0.055, 14 / OH, "© Elias Omondi, 2026", fontfamily=SANS, fontsize=6.2, color=DIM, va="bottom")
overlay = grab(fig, True)

# chart geometry (pixels), over the Atlantic, lower left
CH_X0, CH_X1, CH_MID, CH_AMP = 60, 330, 1095, 62
MON = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
MS = ["J", "F", "M", "A", "M", "J", "J", "A", "S", "O", "N", "D"]
cum = np.cumsum([0, 31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31])
vmax = max(north_s.max(), south_s.max())
def chart_layer(dpos):
    """dpos: fractional day index 0..365"""
    fig = plt.figure(figsize=(OW / DPI, OH / DPI), dpi=DPI); fig.patch.set_alpha(0)
    a = fig.add_axes([0, 0, 1, 1]); a.set_xlim(0, OW); a.set_ylim(OH, 0); a.axis("off"); a.patch.set_alpha(0)
    xs = CH_X0 + (CH_X1 - CH_X0) * np.arange(365) / 364
    k = int(min(364, max(0, dpos)))
    a.fill_between(xs, CH_MID, CH_MID - CH_AMP * north_s / vmax, color="#3A3630", lw=0)
    a.fill_between(xs, CH_MID, CH_MID + CH_AMP * south_s / vmax, color="#3A3630", lw=0)
    a.fill_between(xs[:k + 1], CH_MID, CH_MID - CH_AMP * north_s[:k + 1] / vmax, color="#F2B04A", lw=0, alpha=0.95)
    a.fill_between(xs[:k + 1], CH_MID, CH_MID + CH_AMP * south_s[:k + 1] / vmax, color="#E0582C", lw=0, alpha=0.95)
    a.plot([CH_X0, CH_X1], [CH_MID, CH_MID], color="#5A564F", lw=0.5)
    a.plot([xs[k], xs[k]], [CH_MID - CH_AMP - 6, CH_MID + CH_AMP + 6], color=INK, lw=0.7)
    for m in range(12):
        xm = CH_X0 + (CH_X1 - CH_X0) * (cum[m] + cum[m + 1]) / 2 / 364
        a.text(xm, CH_MID + CH_AMP + 18, MS[m], fontfamily=SANS, fontsize=6, color=DIM, ha="center", va="center")
    a.text(CH_X0, CH_MID - CH_AMP - 10, "north of the equator", fontfamily=SANS, fontsize=6.2, color="#F2B04A", va="bottom")
    a.text(CH_X0, CH_MID + CH_AMP + 34, "south of the equator", fontfamily=SANS, fontsize=6.2, color="#E0582C", va="top")
    m = int(np.searchsorted(cum, k + 1) - 1)
    a.text(CH_X0, CH_MID - CH_AMP - 40, MON[m], fontfamily=SERIF, fontsize=17, color=INK, va="bottom")
    return grab(fig, True)

# ---------- fire rendering ----------
HOT = np.array(to_rgb("#FFE9B0")); EMB = np.array(to_rgb("#FF6A1F")); DEEP = np.array(to_rgb("#9E2410"))
def render(fresh, ember, chart):
    f = (1 - np.exp(-fresh / 2.0)); e = (1 - np.exp(-ember / 4.0))
    eg = 1 - np.exp(-gaussian_filter(ember, 2.2) / 2.5)
    img = base.copy()
    ecol = DEEP[None, None] * (1 - e[..., None]) + EMB[None, None] * e[..., None]
    img = 1 - (1 - img) * (1 - ecol * (0.9 * e)[..., None])
    img = 1 - (1 - img) * (1 - EMB[None, None] * (0.35 * eg)[..., None])
    img = 1 - (1 - img) * (1 - HOT[None, None] * (0.95 * f)[..., None])
    for L in (overlay, chart):
        a = L[..., 3:4]; img = img * (1 - a) + L[..., :3] * a
    return (np.clip(img, 0, 1) * 255).astype(np.uint8)

os.makedirs(FR, exist_ok=True)
fresh = np.zeros(OW * OH, "float32"); ember = np.zeros(OW * OH, "float32")
FD, ED = 0.45, 0.90            # per-frame decay of the flare and the ember
tests = {15, 120, 225, 300}
frame = 0
for d in range(365):
    pts = idx[bounds[d]:bounds[d + 1]]
    add = np.bincount(pts, minlength=OW * OH).astype("float32") / FPD
    for k in range(FPD):
        fresh *= FD; ember *= ED
        fresh += add; ember += add
        if TEST and d not in tests: continue
        img = render(fresh.reshape(OH, OW), ember.reshape(OH, OW), chart_layer(d + k / FPD))
        Image.fromarray(img).save(f"{FR}/f{frame:04d}.png" if not TEST else f"{OUT}/test_d{d:03d}.png")
        frame += 1
if TEST: sys.exit()
last = f"{FR}/f{frame - 1:04d}.png"
for h in range(HOLD):
    os.link(last, f"{FR}/f{frame:04d}.png") if not os.path.exists(f"{FR}/f{frame:04d}.png") else None; frame += 1
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "30", "-i", f"{FR}/f%04d.png", "-c:v", "libx264",
                "-pix_fmt", "yuv420p", "-crf", "20", "-preset", "slow", "-movflags", "+faststart", f"{OUT}/day01_fire_belt.mp4"], check=True)
json.dump({"points": int(len(day)), "north_peak_day": int(np.argmax(north) + 1), "south_peak_day": int(np.argmax(south) + 1),
           "north_total": int(north.sum()), "south_total": int(south.sum())}, open(f"{OUT}/motion_report.json", "w"), indent=2)
print("frames", frame)
