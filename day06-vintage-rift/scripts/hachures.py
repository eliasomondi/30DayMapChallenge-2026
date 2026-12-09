"""Day 6 #30DayMapChallenge (Vintage): The Rift in hachures.
Copernicus GLO-30 for Naivasha to Baringo, turned into Lehmann-style hachures and set as an engraved survey sheet."""
import glob, json, math, subprocess
import numpy as np, rasterio, geopandas as gpd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from matplotlib.collections import LineCollection
import matplotlib.patheffects as pe
from pyproj import Transformer
from scipy.ndimage import gaussian_filter, map_coordinates
from skimage.measure import find_contours
from shapely.geometry import LineString, Polygon, MultiPolygon, box
from shapely.ops import polygonize, unary_union

D = "/home/claude/day6"; UP = "/mnt/user-data/uploads/Downloads"
UTM = "EPSG:32737"
for f in ["IMFeENrm28P", "IMFeENit28P_renamed", "IMFeENsc28P"]:
    fm.fontManager.addfont(f"{D}/fonts/{f}.ttf")
FELL, FELL_I, FELL_SC = "IM FELL English", "IM FELL English Italic", "IM FELL English SC"
PAPER = "#EFE3C8"; INK = "#3A2A1A"; WATER = "#6E7F86"
W, H, DPI = 2400, 3000, 300
rng = np.random.default_rng(11)
tr = Transformer.from_crs("EPSG:4326", UTM, always_xy=True); inv = Transformer.from_crs(UTM, "EPSG:4326", always_xy=True)

# ---------- frame ----------
FX0, FX1, FY0, FY1 = 150, 2250, 2850, 400          # neat line in canvas px (y from top)
LAT0, LAT1, LONC = -0.965, 0.875, 36.20
y0 = tr.transform(LONC, LAT0)[1]; y1 = tr.transform(LONC, LAT1)[1]
cx = tr.transform(LONC, 0)[0]
mh = y1 - y0; mw = mh * (FX1 - FX0) / (FY0 - FY1)
X0, X1, Y0, Y1 = cx - mw / 2, cx + mw / 2, y0, y1
mpp = mh / (FY0 - FY1)   # metres per canvas pixel

# ---------- DEM ----------
tiles = sorted(glob.glob(f"{UP}/day6_Copernicus_DSM_COG_10_*_DEM.tif"))
subprocess.run(["gdalbuildvrt", "-q", f"{D}/data/dem30.vrt", *tiles], check=True)
RES = 60.0
subprocess.run(["gdalwarp", "-q", "-overwrite", "-t_srs", UTM, "-tr", str(RES), str(RES), "-r", "average",
                "-te", str(X0 - 2000), str(Y0 - 2000), str(X1 + 2000), str(Y1 + 2000), f"{D}/data/dem30.vrt", f"{D}/data/dem60_utm.tif"], check=True)
with rasterio.open(f"{D}/data/dem60_utm.tif") as s:
    raw = s.read(1).astype("float64"); T = s.transform
z = gaussian_filter(raw, 1.5)
gy, gx = np.gradient(z, RES)               # gy is d/drow (row increases southward)
gn = -gy                                    # northward gradient
slope = np.degrees(np.arctan(np.hypot(gx, gn)))
pad = int(3000 / RES)
inner = slope.copy(); inner[:pad] = 0; inner[-pad:] = 0; inner[:, :pad] = 0; inner[:, -pad:] = 0
xs_g = T.c + (np.arange(slope.shape[1]) + .5) * RES
inner[:, xs_g > tr.transform(36.97, 0)[0]] = 0          # data ends at 37.0 E
rep = {"dem_tiles": len(tiles), "grid_m": RES, "max_slope_deg_60m_smoothed": round(float(inner.max()), 1)}
ri, ci = np.unravel_index(np.argmax(inner), inner.shape)
rep["max_slope_at"] = [round(v, 3) for v in inv.transform(T.c + (ci + .5) * RES, T.f - (ri + .5) * RES)]

def sample(a, x, y):
    return map_coordinates(a, [(T.f - y) / RES - 0.5, (x - T.c) / RES - 0.5], order=1, mode="nearest")

# ---------- hachures ----------
CI = 60.0                       # contour interval for stroke rows (m)
SPACING_PX = 3.3                # stroke spacing along a contour, canvas px
sp_m = SPACING_PX * mpp
levels = np.arange(np.floor(z.min() / CI) * CI + CI, z.max(), CI)
seeds_x, seeds_y, seeds_z = [], [], []
for li, lev in enumerate(levels):
    for c in find_contours(z, lev):
        # contour in map metres
        xs = T.c + (c[:, 1] + 0.5) * RES; ys = T.f - (c[:, 0] + 0.5) * RES
        seg = np.hypot(np.diff(xs), np.diff(ys)); L = np.concatenate([[0], np.cumsum(seg)])
        if L[-1] < sp_m: continue
        off = (0.5 * sp_m) if li % 2 else 0.0           # stagger alternate rows
        s = np.arange(off, L[-1], sp_m) + rng.uniform(-0.12, 0.12, int(np.ceil((L[-1] - off) / sp_m)))[: len(np.arange(off, L[-1], sp_m))] * sp_m
        s = s[(s >= 0) & (s <= L[-1])]
        seeds_x.append(np.interp(s, L, xs)); seeds_y.append(np.interp(s, L, ys)); seeds_z.append(np.full(len(s), lev))
sx = np.concatenate(seeds_x); sy = np.concatenate(seeds_y); sz = np.concatenate(seeds_z)
inside = (sx > X0) & (sx < X1) & (sy > Y0) & (sy < Y1)
sx, sy, sz = sx[inside], sy[inside], sz[inside]
s0 = sample(slope, sx, sy)
keep = s0 >= 3.0
sx, sy, sz, s0 = sx[keep], sy[keep], sz[keep], s0[keep]

# walk every seed downhill until it drops one contour interval or 900 m
STEP = 20.0; NMAX = int(900 / STEP)
px, py = sx.copy(), sy.copy(); alive = np.ones(len(px), bool)
paths_x = [px.copy()]; paths_y = [py.copy()]
for k in range(NMAX):
    ux = sample(gx, px, py); uy = sample(gn, px, py); m = np.hypot(ux, uy) + 1e-9
    nx_ = px - STEP * ux / m; ny_ = py - STEP * uy / m
    zz = sample(z, nx_, ny_)
    alive &= (zz > sz - CI) & (sample(slope, nx_, ny_) >= 1.5)
    px = np.where(alive, nx_, px); py = np.where(alive, ny_, py)
    paths_x.append(px.copy()); paths_y.append(py.copy())
    if not alive.any(): break
PX_ = np.stack(paths_x, 1); PY_ = np.stack(paths_y, 1)
# compress to start/end (strokes are near-straight over one interval) with a mid point for gentle curvature
end_idx = np.array([np.max(np.nonzero(np.r_[True, np.any(np.diff(np.c_[PX_[i], PY_[i]], axis=0) != 0, axis=1)])[0]) for i in range(len(PX_))])
mid_idx = end_idx // 2
seg_len = np.hypot(PX_[np.arange(len(PX_)), end_idx] - sx, PY_[np.arange(len(PX_)), end_idx] - sy)
ok = seg_len >= 1.2 * mpp
strokes = [np.array([[sx[i], sy[i]], [PX_[i, mid_idx[i]], PY_[i, mid_idx[i]]], [PX_[i, end_idx[i]], PY_[i, end_idx[i]]]]) for i in np.nonzero(ok)[0]]
sl = s0[ok]
rep["strokes"] = int(len(strokes)); rep["contour_interval_m"] = CI

# Lehmann weighting: thicker where steeper, 0.25 px at 2 deg up to 1.8 px at 35 deg and above
w_px = 0.22 + (2.5 - 0.22) * np.clip((sl - 3) / 30, 0, 1) ** 0.75
lw = w_px * 72 / DPI

# ---------- lakes ----------
osm = json.load(open(f"{UP}/day6_osm_rift_lakes.json"))
lakes = []
for e in osm["elements"]:
    nm = e.get("tags", {}).get("name", "")
    if "dam" in nm.lower(): continue
    if e["type"] == "way":
        g = [(p["lon"], p["lat"]) for p in e["geometry"]]
        if len(g) > 3: lakes.append((nm, Polygon(g)))
    else:
        lines = [LineString([(p["lon"], p["lat"]) for p in m["geometry"]]) for m in e["members"] if m.get("role") == "outer" and "geometry" in m]
        polys = list(polygonize(unary_union(lines)))
        if polys: lakes.append((nm, unary_union(polys)))
lk = gpd.GeoDataFrame({"name": [n for n, _ in lakes]}, geometry=[p.buffer(0) for _, p in lakes], crs="EPSG:4326").to_crs(UTM)
rep["lakes"] = lk.name.tolist()

# ---------- report numbers ----------
def elev_at(lon, lat): x, y = tr.transform(lon, lat); return float(sample(raw, np.array([x]), np.array([y]))[0])
mau_box = (35.70, 35.85, -0.45, -0.20)
c0_, r0_ = int((tr.transform(mau_box[0], 0)[0] - T.c) / RES), int((T.f - tr.transform(0, mau_box[3])[1]) / RES)
c1_, r1_ = int((tr.transform(mau_box[1], 0)[0] - T.c) / RES), int((T.f - tr.transform(0, mau_box[2])[1]) / RES)
mau_top = float(raw[r0_:r1_, c0_:c1_].max())
nak = lk[lk.name.str.contains("Nakuru")].geometry.iloc[0]
nak_surface = float(np.median(sample(raw, np.array([p[0] for p in nak.exterior.coords]), np.array([p[1] for p in nak.exterior.coords]))))
rep["mau_rim_max_m"] = round(mau_top); rep["lake_nakuru_shore_m"] = round(nak_surface); rep["drop_mau_to_nakuru_m"] = round(mau_top - nak_surface)

# ---------- draw ----------
fig = plt.figure(figsize=(W / DPI, H / DPI), dpi=DPI, facecolor=PAPER)
# paper texture
bg = fig.add_axes([0, 0, 1, 1]); bg.axis("off")
noise = gaussian_filter(rng.normal(0, 1, (H // 2, W // 2)), 0.8) * 0.018 + gaussian_filter(rng.normal(0, 1, (H // 2, W // 2)), 18) * 0.05
yy, xx = np.mgrid[0:H // 2, 0:W // 2]
edge = np.clip(1 - np.minimum.reduce([xx, yy, W // 2 - xx, H // 2 - yy]) / 160, 0, 1) ** 2 * 0.10
base = np.array(matplotlib.colors.to_rgb(PAPER))
tex = np.clip(base[None, None, :] * (1 + noise[..., None]) - edge[..., None] * np.array([0.35, 0.45, 0.6]), 0, 1)
bg.imshow(tex, extent=(0, 1, 0, 1), aspect="auto", interpolation="bilinear", zorder=0)

ax = fig.add_axes([FX0 / W, 1 - FY0 / H, (FX1 - FX0) / W, (FY0 - FY1) / H]); ax.set_facecolor("none")
ax.set_xlim(X0, X1); ax.set_ylim(Y0, Y1); ax.set_aspect("equal"); ax.axis("off")
alph = 0.55 + 0.42 * np.clip((sl - 3) / 20, 0, 1)
from matplotlib.colors import to_rgba
cols = np.array([to_rgba(INK, a) for a in alph])
ax.add_collection(LineCollection(strokes, linewidths=lw, colors=cols, capstyle="round", zorder=2))
# lakes: paper knock-out, then horizontal engraved ruling clipped to shape, then outline
for geom in lk.geometry:
    polys = [geom] if geom.geom_type == "Polygon" else list(geom.geoms)
    for p in polys:
        xs_, ys_ = p.exterior.xy
        patch = ax.fill(xs_, ys_, facecolor=PAPER, edgecolor="none", zorder=3)[0]
        minx, miny, maxx, maxy = p.bounds
        rule = 5 * mpp
        rl = [[(minx, yv), (maxx, yv)] for yv in np.arange(miny + rule / 2, maxy, rule)]
        lc = LineCollection(rl, colors=WATER, linewidths=0.32, zorder=4); ax.add_collection(lc); lc.set_clip_path(patch)
        ax.plot(xs_, ys_, color=INK, lw=0.55, zorder=5)
        # a second, offset shoreline line like engraved water-lining
        sh = p.buffer(-2.2 * mpp)
        for q in ([sh] if sh.geom_type == "Polygon" else list(getattr(sh, "geoms", []))):
            if not q.is_empty: ax.plot(*q.exterior.xy, color=WATER, lw=0.3, zorder=5)

def P(lon, lat): return tr.transform(lon, lat)
halo = [pe.withStroke(linewidth=2.6, foreground=PAPER, alpha=0.9)]
def place(lon, lat, name, dx=1800, ha="left", size=8.6, mark=True):
    x, y = P(lon, lat)
    if mark: ax.plot([x], [y], marker="o", markersize=2.6, markerfacecolor=PAPER, markeredgecolor=INK, markeredgewidth=0.7, zorder=8)
    ax.text(x + (dx if ha == "left" else -dx), y, name, fontfamily=FELL, fontsize=size, color=INK, ha=ha, va="center", zorder=8, path_effects=halo)
def water(lon, lat, name, size=9.5, rot=0):
    x, y = P(lon, lat)
    ax.text(x, y, name, fontfamily=FELL_I, fontsize=size, color="#2E3E45", ha="center", va="center", rotation=rot, zorder=8, path_effects=halo)
def range_(lon, lat, name, rot, size=8.4):
    x, y = P(lon, lat)
    ax.text(x, y, "  ".join(name.upper()), fontfamily=FELL_I, fontsize=size, color=INK, ha="center", va="center", rotation=rot, zorder=8, path_effects=halo)

place(36.433, -0.717, "Naivasha"); place(36.320, -0.500, "Gilgil"); place(36.070, -0.303, "Nakuru", ha="right")
place(35.743, 0.492, "Kabarnet", ha="right"); place(35.975, 0.468, "Marigat")
x_, y_ = P(36.450, -0.914); ax.plot([x_], [y_], marker="^", markersize=4, markerfacecolor="none", markeredgecolor=INK, markeredgewidth=0.7, zorder=8)
ax.text(x_ + 1800, y_ - 400, "Longonot", fontfamily=FELL_I, fontsize=8.2, color=INK, va="center", zorder=8, path_effects=halo)
x_, y_ = P(36.072, -0.205); ax.text(x_, y_ + 2600, "Menengai Crater", fontfamily=FELL_I, fontsize=8.2, color=INK, ha="center", zorder=8, path_effects=halo)
x_, y_ = P(36.255, -0.640); ax.text(x_, y_, "Eburru", fontfamily=FELL_I, fontsize=8.2, color=INK, ha="center", zorder=8, path_effects=halo)
water(36.36, -0.775, "Lake\nNaivasha", 9); water(36.24, -0.425, "L. Elmenteita", 7.6)
water(36.09, -0.365, "L. Nakuru", 7.6); water(36.10, 0.255, "L. Bogoria", 7.6, rot=72); water(36.07, 0.64, "Lake Baringo", 9)
water(36.15, 0.02, "L. Solai", 7)
range_(35.66, -0.30, "Mau Escarpment", 80); range_(36.72, -0.42, "Aberdare Range", 74)
range_(36.47, 0.36, "Laikipia Escarpment", 84); range_(35.72, 0.18, "Tugen Hills", 86, 7.6)

# ---------- neat line, graduated frame, scale, north ----------
fa = fig.add_axes([0, 0, 1, 1]); fa.set_xlim(0, W); fa.set_ylim(H, 0); fa.axis("off")
def rect(x0, y0, x1, y1, lw_): fa.plot([x0, x1, x1, x0, x0], [y0, y0, y1, y1, y0], color=INK, lw=lw_)
BAND = 22
rect(FX0, FY1, FX1, FY0, 0.7); rect(FX0 - BAND, FY1 - BAND, FX1 + BAND, FY0 + BAND, 0.7); rect(FX0 - BAND - 10, FY1 - BAND - 10, FX1 + BAND + 10, FY0 + BAND + 10, 1.6)
def ycanvas(lat): return FY0 - (tr.transform(LONC, lat)[1] - Y0) / mpp
def xcanvas(lon): return FX0 + (tr.transform(lon, 0)[0] - X0) / mpp
for k, lat in enumerate(np.arange(-1.0, 1.0, 5 / 60)):
    a, b = ycanvas(lat), ycanvas(lat + 5 / 60)
    a, b = np.clip([a, b], FY1, FY0)
    if a == b: continue
    if k % 2 == 0:
        for xl in (FX0 - BAND, FX1):
            fa.add_patch(plt.Rectangle((xl, min(a, b)), BAND, abs(a - b), facecolor=INK, edgecolor="none"))
for k, lon in enumerate(np.arange(35.25, 37.2, 5 / 60)):
    a, b = xcanvas(lon), xcanvas(lon + 5 / 60)
    a, b = np.clip([a, b], FX0, FX1)
    if a == b: continue
    if k % 2 == 0:
        for yl in (FY1 - BAND, FY0):
            fa.add_patch(plt.Rectangle((min(a, b), yl), abs(a - b), BAND, facecolor=INK, edgecolor="none"))
def dms(v, pos, neg):
    hemi = pos if v > 0 else neg if v < 0 else ""
    v = abs(v); d_ = int(v); m_ = int(round((v - d_) * 60))
    if m_ == 60: d_, m_ = d_ + 1, 0
    return f"{d_}° {m_:02d}' {hemi}".strip()
for lat in np.arange(-0.75, 0.80, 0.25):
    yv = ycanvas(lat); fa.text(FX0 - BAND - 18, yv, dms(lat, "N", "S"), fontfamily=FELL, fontsize=6.4, color=INK, ha="right", va="center", rotation=90)
for lon in np.arange(35.50, 37.0, 0.25):
    xv = xcanvas(lon)
    if FX0 < xv < FX1: fa.text(xv, FY0 + BAND + 18, dms(lon, "E", "W"), fontfamily=FELL, fontsize=6.4, color=INK, ha="center", va="top")
# scale bar, km and English miles
sbx, sby = FX0 + 40, FY0 - 110
km_px = 1000 / mpp
for i in range(5):
    fa.add_patch(plt.Rectangle((sbx + i * 5 * km_px, sby), 5 * km_px, 10, facecolor=INK if i % 2 == 0 else PAPER, edgecolor=INK, linewidth=0.5, zorder=9))
    fa.text(sbx + i * 5 * km_px, sby - 8, str(i * 5), fontfamily=FELL, fontsize=6, color=INK, ha="center", zorder=9)
fa.text(sbx + 25 * km_px, sby - 8, "25", fontfamily=FELL, fontsize=6, color=INK, ha="center", zorder=9)
fa.text(sbx + 25 * km_px + 14, sby + 6, "Kilometres", fontfamily=FELL_I, fontsize=6.4, color=INK, va="center", zorder=9)
mi_px = 1609.344 / mpp
for i in range(3):
    fa.add_patch(plt.Rectangle((sbx + i * 5 * mi_px, sby + 40), 5 * mi_px, 10, facecolor=PAPER if i % 2 == 0 else INK, edgecolor=INK, linewidth=0.5, zorder=9))
    fa.text(sbx + i * 5 * mi_px, sby + 64, str(i * 5), fontfamily=FELL, fontsize=6, color=INK, ha="center", va="top", zorder=9)
fa.text(sbx + 15 * mi_px, sby + 64, "15", fontfamily=FELL, fontsize=6, color=INK, ha="center", va="top", zorder=9)
fa.text(sbx + 15 * mi_px + 14, sby + 45, "English Miles", fontfamily=FELL_I, fontsize=6.4, color=INK, va="center", zorder=9)
# north needle
nx0, ny0 = FX1 - 90, FY0 - 170
fa.add_patch(plt.Polygon([[nx0, ny0 - 70], [nx0 - 11, ny0], [nx0, ny0 - 12]], closed=True, facecolor=INK, edgecolor=INK, lw=0.5, zorder=9))
fa.add_patch(plt.Polygon([[nx0, ny0 - 70], [nx0 + 11, ny0], [nx0, ny0 - 12]], closed=True, facecolor=PAPER, edgecolor=INK, lw=0.5, zorder=9))
fa.add_patch(plt.Polygon([[nx0, ny0 + 46], [nx0 - 8, ny0], [nx0, ny0 + 8]], closed=True, facecolor=PAPER, edgecolor=INK, lw=0.5, zorder=9))
fa.add_patch(plt.Polygon([[nx0, ny0 + 46], [nx0 + 8, ny0], [nx0, ny0 + 8]], closed=True, facecolor=INK, edgecolor=INK, lw=0.5, zorder=9))
fa.text(nx0, ny0 - 82, "N", fontfamily=FELL, fontsize=9, color=INK, ha="center", va="bottom", zorder=9)

# ---------- title cartouche (top margin) ----------
tcx = W / 2
rect(tcx - 760, 66, tcx + 760, 334, 1.4); rect(tcx - 748, 78, tcx + 748, 322, 0.5)
fa.text(tcx, 130, "THE  GREAT  RIFT  VALLEY", fontfamily=FELL, fontsize=21, color=INK, ha="center", va="center")
fa.text(tcx, 205, "from Naivasha to Baringo", fontfamily=FELL_I, fontsize=13.5, color=INK, ha="center", va="center")
fa.plot([tcx - 160, tcx + 160], [240, 240], color=INK, lw=0.5)
fa.text(tcx, 275, "drawn in hachures from satellite elevation, 2026", fontfamily=FELL_I, fontsize=9.5, color=INK, ha="center", va="center")
fa.text(FX0 - BAND - 10, FY0 + BAND + 78, "Data from Copernicus DEM GLO-30 and OpenStreetMap", fontfamily=FELL_I, fontsize=6.6, color=INK, va="center")
fa.text(FX1 + BAND + 10, FY0 + BAND + 78, "© Elias Omondi, 2026", fontfamily=FELL_I, fontsize=6.6, color=INK, ha="right", va="center")
fig.savefig(f"{D}/out/day06_vintage_rift_hachures.png", dpi=DPI, facecolor=PAPER)

gpd.GeoDataFrame({"slope_deg": sl}, geometry=[LineString(s_) for s_ in strokes], crs=UTM).to_file(f"{D}/out/day6_hachure_strokes.gpkg", driver="GPKG")
json.dump(rep, open(f"{D}/out/report.json", "w"), indent=2)
print(json.dumps(rep, indent=2))
