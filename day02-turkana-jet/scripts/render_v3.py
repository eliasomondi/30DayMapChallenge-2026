"""Day 2 #30DayMapChallenge (Lines): The Turkana jet.
ERA5 100 m wind (via Open-Meteo archive), July 2025, 00 UTC (03:00 East Africa Time) mean,
traced as evenly spaced streamlines over shaded terrain (AWS Terrain Tiles, terrarium z8).
"""
import json, math, sys
import numpy as np, pandas as pd, geopandas as gpd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from matplotlib.collections import LineCollection
import matplotlib.patheffects as pe
from matplotlib.colors import LinearSegmentedColormap, to_rgb
from PIL import Image
from pyproj import Transformer
from scipy.interpolate import RectBivariateSpline
from scipy.ndimage import map_coordinates, gaussian_filter
import rasterio
from rasterio.transform import from_bounds
from rasterio.warp import reproject, Resampling

D = "/home/claude/day2"
STYLE = "night"
MODE = sys.argv[1] if len(sys.argv) > 1 else "static"  # static | base
WIND = "/mnt/user-data/uploads/Downloads/day2_era5_wind100m_july2025_grid.csv"
DEMPNG = "/mnt/user-data/uploads/Downloads/day2_terrain_z8.png"
HOUR = "00"  # 00 UTC = 03:00 EAT
rng = np.random.default_rng(7)

for f in ["CG-SemiBold", "CG-Medium", "CG-MediumItalic"]:
    fm.fontManager.addfont(f"{D}/fonts/{f}.ttf")
for f in ["Regular", "Medium", "SemiBold", "Light"]:
    fm.fontManager.addfont(f"{D}/fonts/BarlowCondensed-{f}.ttf")
SERIF = "Cormorant SemiBold"; SERIF_M = "Cormorant Medium"; SERIF_I = "Cormorant Medium Italic"; SANS = "Barlow Condensed"

NIGHT = STYLE == "night"
PAPER = "#141619" if NIGHT else "#EFE6D2"; INK = "#F1E9DA" if NIGHT else "#2B1E14"; EMBER = "#C8553D"; JADE = ("#2E6F6A" if STYLE=="night" else "#4FA59B"); LAKE = ("#26353A" if STYLE=="night" else "#A9C4C2"); SEA = ("#1C2830" if STYLE=="night" else "#BFD1D1")
W, H, DPI = 2400, 3000, 300
UTM = "EPSG:32637"
to_utm = Transformer.from_crs("EPSG:4326", UTM, always_xy=True)
to_geo = Transformer.from_crs(UTM, "EPSG:4326", always_xy=True)

# ---------- map frame ----------
MAP_TOP = 0.855                      # top of the map as a fraction of canvas height (title band above)
BOTTOM = 0.042                        # paper band for the credit line
map_w_px, map_h_px = W, int(H * (MAP_TOP - BOTTOM))
cx, cy = to_utm.transform(37.9, 3.9)
width_m = 1_350_000
height_m = width_m * map_h_px / map_w_px
X0, X1 = cx - width_m / 2, cx + width_m / 2
Y0, Y1 = cy - height_m / 2, cy + height_m / 2

# ---------- wind grid ----------
w = pd.read_csv(WIND)
# Open-Meteo snaps each request to the nearest ERA5 cell (within 0.25 deg); rows come back in request order,
# so restore the requested 0.5 deg grid coordinates (lat -4..12, lon 30..46, lon varying fastest)
assert len(w) == 33 * 33
w["lat_returned"], w["lon_returned"] = w["lat"], w["lon"]
w["lat"] = -4 + 0.5 * (np.arange(len(w)) // 33)
w["lon"] = 30 + 0.5 * (np.arange(len(w)) % 33)
assert (abs(w.lat - w.lat_returned) <= 0.26).all() and (abs(w.lon - w.lon_returned) <= 0.26).all()
lats = np.sort(w["lat"].unique()); lons = np.sort(w["lon"].unique())
def grid(col):
    g = w.pivot(index="lat", columns="lon", values=col).reindex(index=lats, columns=lons)
    return g.values
U, V, S = grid(f"u{HOUR}"), grid(f"v{HOUR}"), grid(f"spd{HOUR}")
U12, V12, S12 = grid("u12"), grid("v12"), grid("spd12")
assert not np.isnan(U).any(), "missing wind grid cells"
fu = RectBivariateSpline(lats, lons, U, kx=3, ky=3)
fv = RectBivariateSpline(lats, lons, V, kx=3, ky=3)
fs = RectBivariateSpline(lats, lons, S, kx=3, ky=3)

RES = 3000.0  # 3 km working grid for the vector field
gx = np.arange(X0, X1 + RES, RES); gy = np.arange(Y0, Y1 + RES, RES)
GX, GY = np.meshgrid(gx, gy)
LON, LAT = to_geo.transform(GX, GY)
u = fu.ev(LAT.ravel(), LON.ravel()).reshape(GX.shape)
v = fv.ev(LAT.ravel(), LON.ravel()).reshape(GX.shape)
spd = fs.ev(LAT.ravel(), LON.ravel()).reshape(GX.shape)
# rotate geographic (east, north) components into UTM grid directions
eps = 1e-3
ex, ey = to_utm.transform(LON + eps, LAT); nx_, ny_ = to_utm.transform(LON, LAT + eps)
ex, ey = ex - GX, ey - GY; nx_, ny_ = nx_ - GX, ny_ - GY
en = np.hypot(ex, ey); nn = np.hypot(nx_, ny_)
ux = u * ex / en + v * nx_ / nn
uy = u * ey / en + v * ny_ / nn
mag = np.hypot(ux, uy)

def sample(arr, x, y):
    c = (x - X0) / RES; r = (y - Y0) / RES
    return map_coordinates(arr, [np.atleast_1d(r), np.atleast_1d(c)], order=1, mode="nearest")

# ---------- evenly spaced streamlines ----------
DSEP = 5_500.0; DTEST = 0.55 * DSEP; STEP = 1_200.0; MAXSTEPS = 900; MINSPD = 0.6
cell = DSEP
occ = {}
def near(x, y, own_id):
    i, j = int((x - X0) // cell), int((y - Y0) // cell)
    for di in (-1, 0, 1):
        for dj in (-1, 0, 1):
            for (px, py, lid) in occ.get((i + di, j + dj), ()):
                if lid != own_id and (px - x) ** 2 + (py - y) ** 2 < DTEST ** 2:
                    return True
    return False
def add(pts, lid):
    for x, y in pts:
        occ.setdefault((int((x - X0) // cell), int((y - Y0) // cell)), []).append((x, y, lid))

def vel(x, y):
    a = sample(ux, x, y)[0]; b = sample(uy, x, y)[0]; m = math.hypot(a, b)
    return (a / m, b / m, m) if m > 1e-6 else (0, 0, 0)

def trace(x, y, sign, lid):
    pts = []
    for _ in range(MAXSTEPS):
        a, b, m = vel(x, y)
        if m < MINSPD: break
        mx, my = x + sign * a * STEP / 2, y + sign * b * STEP / 2      # RK2 midpoint
        a2, b2, m2 = vel(mx, my)
        if m2 < MINSPD: break
        x, y = x + sign * a2 * STEP, y + sign * b2 * STEP
        if not (X0 < x < X1 and Y0 < y < Y1): break
        if near(x, y, lid): break
        if len(pts) > 20 and (pts[-20][0] - x) ** 2 + (pts[-20][1] - y) ** 2 < (STEP * 2) ** 2: break  # stalled loop
        pts.append((x, y))
    return pts

seeds_x = np.arange(X0 + DSEP / 2, X1, DSEP / 1.6); seeds_y = np.arange(Y0 + DSEP / 2, Y1, DSEP / 1.6)
SX, SY = np.meshgrid(seeds_x, seeds_y)
seeds = np.c_[SX.ravel() + rng.uniform(-DSEP / 3, DSEP / 3, SX.size), SY.ravel() + rng.uniform(-DSEP / 3, DSEP / 3, SY.size)]
rng.shuffle(seeds)
lines = []
for lid, (sx, sy) in enumerate(seeds):
    if near(sx, sy, -1): continue
    if sample(mag, sx, sy)[0] < MINSPD: continue
    back = trace(sx, sy, -1, lid)[::-1]; fwd = trace(sx, sy, +1, lid)
    pts = back + [(sx, sy)] + fwd
    if len(pts) < 14: continue
    add(pts, lid); lines.append(np.array(pts))
print("streamlines:", len(lines))

# ---------- terrain ----------
img = np.asarray(Image.open(DEMPNG).convert("RGB")).astype("float64")
dem_merc = img[..., 0] * 256 + img[..., 1] + img[..., 2] / 256 - 32768
Z, TX0, TX1, TY0, TY1 = 8, 149, 160, 119, 130
def tile2merc(tx, ty, z):
    n = 2 ** z; R = 20037508.342789244
    return tx / n * 2 * R - R, R - ty / n * 2 * R
mx0, my1 = tile2merc(TX0, TY0, Z); mx1, my0 = tile2merc(TX1 + 1, TY1 + 1, Z)
src_tr = from_bounds(mx0, my0, mx1, my1, dem_merc.shape[1], dem_merc.shape[0])
DRES = 600.0
dw, dh = int((X1 - X0) / DRES), int((Y1 - Y0) / DRES)
dem = np.full((dh, dw), np.nan, "float32")
reproject(dem_merc.astype("float32"), dem, src_transform=src_tr, src_crs="EPSG:3857",
          dst_transform=from_bounds(X0, Y0, X1, Y1, dw, dh), dst_crs=UTM, resampling=Resampling.bilinear)
dem = np.nan_to_num(dem, nan=0.0)
def hillshade(z, az, alt, res):
    gy_, gx_ = np.gradient(z, res)
    slope = np.arctan(np.hypot(gx_, -gy_))   # true scale, no vertical exaggeration
    aspect = np.arctan2(-gx_, gy_)
    a, h = math.radians(az), math.radians(alt)
    return np.clip(np.sin(h) * np.cos(slope) + np.cos(h) * np.sin(slope) * np.cos(a - aspect), 0, 1)
ALT = 22 if NIGHT else 35
hs = 0.6 * hillshade(dem, 315, ALT, DRES) + 0.4 * hillshade(dem, 290, ALT + 8, DRES)
flat = 0.6 * math.sin(math.radians(ALT)) + 0.4 * math.sin(math.radians(ALT + 8))
rel = gaussian_filter(hs / flat, 0.5)                    # 1 on flat ground, below 1 in shadow, above 1 on lit slopes
def ramp(stops, v):
    t = np.array([q[0] for q in stops]); c = np.array([to_rgb(q[1]) for q in stops])
    return np.stack([np.interp(v, t, c[:, i]) for i in range(3)], -1)
if NIGHT:
    tint = ramp([(0, "#2A2622"), (600, "#332C25"), (1500, "#3E332A"), (2500, "#4A3C30"), (4200, "#5A4A3C")], dem)
    terrain = np.clip(tint * 0.72 * (0.55 + 0.75 * np.clip(rel, 0, 2) ** 1.4)[..., None], 0, 1)
else:
    tint = ramp([(0, "#EADBB8"), (400, "#E2CB98"), (1000, "#D3AE74"), (1800, "#B98552"), (2600, "#94603A"), (4200, "#6A4128")], dem)
    terrain = np.clip(tint * (0.62 + 0.42 * np.clip(rel, 0, 2) ** 1.3)[..., None], 0, 1)
# ---------- reference layers ----------
def load(n):
    g = gpd.read_file(f"{D}/data/{n}.geojson")
    g = gpd.clip(g, (26, -9, 50, 16))          # clip in lon/lat before projecting
    return g[~g.is_empty].to_crs(UTM)
ocean = load("ne_10m_ocean"); lakes = load("ne_10m_lakes"); coast = load("ne_10m_coastline")
turk = lakes[lakes["name"].fillna("").str.contains("Turkana")]
others = lakes[~lakes.index.isin(turk.index)]

# ---------- draw ----------
fig = plt.figure(figsize=(W / DPI, H / DPI), dpi=DPI, facecolor=PAPER)
ax = fig.add_axes([0, BOTTOM, 1, MAP_TOP - BOTTOM]); ax.set_facecolor(PAPER)
ax.imshow(terrain, extent=(X0, X1, Y0, Y1), origin="upper", interpolation="bilinear", zorder=0)
ocean.plot(ax=ax, color=SEA, linewidth=0, zorder=1)
others.plot(ax=ax, color=LAKE, linewidth=0, zorder=1)
turk.plot(ax=ax, color=JADE, linewidth=0, zorder=1)
coast.plot(ax=ax, color="#9AA59F", linewidth=0.25, zorder=1)
# country borders: only the shared edges between neighbouring countries (Natural Earth admin 0)
ctry = gpd.read_file(f"{D}/data/ne_10m_admin_0_countries.geojson")[["ADMIN", "geometry"]]
ctry = gpd.clip(ctry, (26, -9, 50, 16)); ctry = ctry[~ctry.is_empty].reset_index(drop=True)
from shapely.ops import unary_union
edges = []
for i in range(len(ctry)):
    for j in range(i + 1, len(ctry)):
        gi, gj = ctry.geometry[i], ctry.geometry[j]
        if gi.touches(gj) or gi.intersects(gj):
            e = gi.boundary.intersection(gj.boundary)
            if not e.is_empty: edges.append(e)
borders = gpd.GeoSeries([unary_union(edges)], crs="EPSG:4326").to_crs(UTM)


cmap = LinearSegmentedColormap.from_list("jet", ["#9C7A45", "#FFB648", "#FFF7E2"]) if NIGHT else LinearSegmentedColormap.from_list("jet", ["#FFF8EA", "#F3C9A0", "#B8361E"])
allspd = np.concatenate([sample(spd, L[:, 0], L[:, 1]) for L in lines])
s_lo, s_hi = np.percentile(allspd, 3), np.percentile(allspd, 99.7)
PX = 72 / DPI  # points per pixel
segs, widths, colors = [], [], []
for L in lines:
    sp = sample(spd, L[:, 0], L[:, 1])
    t = np.clip((sp - s_lo) / (s_hi - s_lo), 0, 1)
    n = len(L); k = np.arange(n - 1)
    pos = (k + 0.5) / (n - 1)
    taper = np.minimum(1, np.minimum(pos, 1 - pos) / 0.18) ** 0.8
    tt = (t[:-1] + t[1:]) / 2
    wpx = (0.35 + 3.4 * tt ** 1.6) * (0.25 + 0.75 * taper)
    segs.extend(np.stack([L[:-1], L[1:]], axis=1)); widths.extend(wpx * PX)
    c = cmap(tt); c[:, 3] = (0.45 + 0.55 * tt ** 0.7) * (0.35 + 0.65 * taper); colors.extend(c)
LINEFIG = None
if MODE == "static":
    LINEFIG = plt.figure(figsize=(W / DPI, H / DPI), dpi=DPI); LINEFIG.patch.set_alpha(0)
    lax = LINEFIG.add_axes([0, BOTTOM, 1, MAP_TOP - BOTTOM]); lax.patch.set_alpha(0)
    lax.add_collection(LineCollection(segs, linewidths=widths, colors=colors, capstyle="round", joinstyle="round"))
    lax.set_xlim(X0, X1); lax.set_ylim(Y0, Y1); lax.axis("off")
ax.set_xlim(X0, X1); ax.set_ylim(Y0, Y1); ax.axis("off")

# labels (own transparent layer so they sit above lines and glow)
LABFIG = plt.figure(figsize=(W / DPI, H / DPI), dpi=DPI); LABFIG.patch.set_alpha(0)
tax = LABFIG.add_axes([0, BOTTOM, 1, MAP_TOP - BOTTOM]); tax.patch.set_alpha(0); tax.set_xlim(X0, X1); tax.set_ylim(Y0, Y1); tax.axis("off")
def P(lon, lat): return to_utm.transform(lon, lat)
borders.plot(ax=tax, color="#0E0D0C", linewidth=1.5, alpha=0.45, zorder=1)
borders.plot(ax=tax, color="#E6DAC4", linewidth=0.55, alpha=0.7, linestyle=(0, (5, 2.5)), zorder=2)
tax.set_xlim(X0, X1); tax.set_ylim(Y0, Y1)
def lab(lon, lat, s, size=9, style="i", color="#3B3A36", ha="center", **kw):
    x, y = P(lon, lat)
    if NIGHT: color = {"#1F5E57": "#8FD3C9", "#7A2E22": "#FFD08A", "#4A5A57": "#9FB3B8"}.get(color, "#D8CCB8")
    fam = SERIF_I if style == "i" else SERIF_M
    t = tax.text(x, y, s, fontfamily=fam, fontsize=size, color=color, ha=ha, va="center", zorder=6, **kw)
    t.set_path_effects([pe.withStroke(linewidth=2.2, foreground=("#1A1714" if NIGHT else "#F3EADA"), alpha=0.85)])
lab(35.55, 3.75, "Lake\nTurkana", 10, color="#1F5E57", ha="right", linespacing=0.9)
lab(38.6, 8.6, "E T H I O P I A N   H I G H L A N D S", 9, style="m", color="#5A544A")
lab(37.31, -0.40, "Mt Kenya", 8.5)
lab(37.99, 2.05, "Marsabit", 8.5)
lab(34.55, 1.30, "Mt Elgon", 8.5)
lab(33.2, -1.6, "Lake Victoria", 9, color="#4A5A57")
lab(43.0, -2.0, "Indian\nOcean", 9, color="#4A5A57", linespacing=0.9)
lab(33.0, 7.7, "S O U T H   S U D A N\nL O W L A N D S", 8, style="m", color="#6A6357", linespacing=1.4)
lab(42.6, 6.3, "Somali\nlow-level jet", 9.5, color="#7A2E22", linespacing=0.9)
lab(37.35, 3.55, "Turkana\ngap", 10, color="#7A2E22", ha="left", linespacing=0.9)

# title block
LABFIG.text(0.06, 0.968, "The Turkana jet", fontfamily=SERIF, fontsize=34, color=INK, va="top")
LABFIG.text(0.062, 0.913, "Mean wind 100 m above the ground at 3 a.m., July 2025", fontfamily=SERIF_I, fontsize=12.5, color=("#D8CCB8" if NIGHT else "#3B3A36"), va="top")
LABFIG.text(0.062, 0.889, "At night the air squeezes through the gap between two highlands.", fontfamily=SANS, fontsize=9.5, color=("#A89C88" if NIGHT else "#6A6357"), va="top")
LABFIG.text(0.062, 0.872, ("The thick bright lines show where it runs fastest." if NIGHT else "The thick red lines show where it runs fastest."), fontfamily=SANS, fontsize=9.5, color=("#A89C88" if NIGHT else "#6A6357"), va="top")

# speed key
kax = LABFIG.add_axes([0.70, 0.895, 0.25, 0.07]); kax.set_xlim(0, 1); kax.set_ylim(0, 1); kax.axis("off")
for i, sv in enumerate(np.linspace(s_lo, s_hi, 4)):
    tv = (sv - s_lo) / (s_hi - s_lo)
    y = 0.85 - i * 0.24
    xs = np.linspace(0.02, 0.55, 30); pos = np.linspace(0, 1, 30)
    tap = np.minimum(1, np.minimum(pos, 1 - pos) / 0.18) ** 0.8
    for a in range(29):
        kax.plot(xs[a:a + 2], [y, y], color=cmap(tv), lw=(0.35 + 3.4 * tv ** 1.6) * (0.25 + 0.75 * tap[a]) * PX * 1.4, solid_capstyle="round",
                 alpha=min(1, (0.30 + 0.78 * tv ** 0.9) * (0.35 + 0.65 * tap[a])))
    kax.text(0.62, y, f"{sv:.0f} m/s", fontfamily=SANS, fontsize=8.5, color=("#D8CCB8" if NIGHT else "#3B3A36"), va="center")

LABFIG.text(0.06, 0.022, "Data from ERA5 (Copernicus C3S) through Open-Meteo, AWS Terrain Tiles and Natural Earth. Terrain shaded at true scale, no vertical exaggeration.", fontfamily=SANS, fontsize=7.2, color=("#A89C88" if NIGHT else "#6A6357"), va="bottom")
LABFIG.text(0.06, 0.008, "\u00a9 Elias Omondi, 2026", fontfamily=SANS, fontsize=7.2, color=("#A89C88" if NIGHT else "#6A6357"), va="bottom")
import io
def grab(f, transparent=False):
    b = io.BytesIO(); f.savefig(b, dpi=DPI, format="png", transparent=transparent, facecolor=(None if transparent else PAPER)); b.seek(0)
    return np.asarray(Image.open(b).convert("RGBA")).astype("float32") / 255
base = grab(fig)
np.save(f"{D}/out/v3_meta.npy", np.array([X0, X1, Y0, Y1, W, H, BOTTOM, MAP_TOP]))
TOP = grab(LABFIG, True)
if MODE == "base":
    Image.fromarray((base * 255).astype("uint8")).save(f"{D}/out/v3_base.png")
    Image.fromarray((TOP * 255).astype("uint8")).save(f"{D}/out/v3_labels.png")
    np.save(f"{D}/out/v3_field.npy", np.stack([ux, uy, spd])); np.save(f"{D}/out/v3_grid.npy", np.array([X0, Y0, RES]))
else:
    L = grab(LINEFIG, True); a = L[..., 3:4]; rgb = L[..., :3]
    out = base[..., :3] * (1 - a) + rgb * a
    from PIL import ImageFilter
    def blur(x, r): return np.asarray(Image.fromarray((np.clip(x, 0, 1) * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(r))).astype("float32") / 255
    em = rgb * a * (a ** 1.5)          # brightest, thickest lines glow most
    glow = 0.7 * blur(em, 3) + 0.3 * blur(em, 12)
    out = 1 - (1 - out) * (1 - np.clip(glow * 0.55, 0, 1))   # screen
    ta = TOP[..., 3:4]; out = out * (1 - ta) + TOP[..., :3] * ta
    Image.fromarray((np.clip(out, 0, 1) * 255).astype("uint8")).save(f"{D}/out/day02_turkana_jet_night_v3.png")

# ---------- numbers for the caption ----------
rep = {"grid_points": int(len(w)), "nights_per_point_min": int(w[f"n{HOUR}"].min()), "streamlines": len(lines)}
i = np.unravel_index(np.nanargmax(S), S.shape)
rep["peak_3am_mean_speed_ms"] = round(float(S[i]), 2); rep["peak_location"] = {"lat": float(lats[i[0]]), "lon": float(lons[i[1]])}
rep["same_point_3pm_mean_speed_ms"] = round(float(S12[i]), 2)
# Turkana gap box: 2-5N, 35.5-38.5E
m = (w.lat.between(2, 5)) & (w.lon.between(35.5, 38.5))
rep["turkana_gap_mean_3am_ms"] = round(float(w.loc[m, f"spd{HOUR}"].mean()), 2)
rep["turkana_gap_mean_3pm_ms"] = round(float(w.loc[m, "spd12"].mean()), 2)
mm = w.loc[m].sort_values(f"spd{HOUR}", ascending=False).iloc[0]
rep["turkana_gap_peak_3am"] = {"ms": round(float(mm[f"spd{HOUR}"]), 2), "ms_3pm": round(float(mm["spd12"]), 2), "lat": float(mm.lat), "lon": float(mm.lon)}
rep["domain_median_3am_ms"] = round(float(np.median(S)), 2)
rep["speed_key_range_ms"] = [round(float(s_lo), 2), round(float(s_hi), 2)]

