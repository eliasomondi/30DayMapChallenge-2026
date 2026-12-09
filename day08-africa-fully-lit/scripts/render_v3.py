"""Day 8 #30DayMapChallenge (Utopia): Africa, fully lit."""
import json, numpy as np, pandas as pd, geopandas as gpd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
import matplotlib.patheffects as pe
from scipy.ndimage import gaussian_filter
from pyproj import Transformer
from shapely.ops import transform as shp_transform

FD = "/home/claude/day8b/fonts/"
for f in ["CG-SemiBold", "CG-Medium", "CG-MediumItalic", "Barlow-Light", "Barlow-Regular", "Barlow-Medium", "Barlow-SemiBold"]:
    fm.fontManager.addfont(FD + f + ".ttf")
SER, SERI, SANS = "Cormorant SemiBold", "Cormorant Medium Italic", "Barlow"
X0, Y0, PXM, W, H = np.load("canvas.npy"); W, H = int(W), int(H)
DPI = 300
g = np.load("v2/canvas_grids.npz"); rad, dark, land, newr = g["rad"], g["dark"], g["land"] > 0, g["new"]
PROJ = "+proj=laea +lon_0=18 +lat_0=1 +datum=WGS84 +units=m"
tr = Transformer.from_crs("EPSG:4326", PROJ, always_xy=True)
def to_px(lon, lat):
    x, y = tr.transform(lon, lat); return (np.asarray(x) - X0) / PXM, (Y0 - np.asarray(y)) / PXM

BG = np.array([4, 6, 12]) / 255
AFR = np.array([13, 17, 26]) / 255
OTH = np.array([8, 10, 17]) / 255
WHITE = np.array([225, 235, 255]) / 255
AMBER = np.array([255, 166, 60]) / 255

# ---------- base ----------
c = gpd.read_file("/home/claude/day8/data/ne_10m_admin_0_countries.geojson")
af = c[c.CONTINENT == "Africa"]
def proj_geom(gm): return shp_transform(lambda x, y, z=None: tuple(v for v in to_px(np.asarray(x), np.asarray(y))), gm)
import rasterio.features as rf
from affine import Affine
pxT = Affine.identity()
box = gpd.GeoSeries.from_xy([-40, 75, 75, -40], [-45, -45, 50, 50]).union_all().envelope
others = c[(c.CONTINENT != "Africa")].clip(box)
oth_mask = rf.rasterize([proj_geom(gm) for gm in others.geometry if not gm.is_empty], out_shape=(H, W), transform=pxT, fill=0, dtype="uint8") > 0
af_mask = rf.rasterize([proj_geom(gm) for gm in af.geometry], out_shape=(H, W), transform=pxT, fill=0, dtype="uint8") > 0
img = np.ones((H, W, 3)) * BG
img[oth_mask] = OTH; img[af_mask] = AFR

# ---------- light layers ----------
v_today = np.clip(np.log1p(np.clip(rad - 0.3, 0, None)) / np.log1p(40), 0, 1) ** 1.3
v_today[~af_mask] = 0
v_new = np.clip(np.log1p(newr) / np.log1p(40), 0, 1) ** 1.45
v_new[~af_mask] = 0
_lift = np.maximum(v_new, 0.42 * v_new ** 0.55)  # lifted copy
_peak = np.clip((v_new - gaussian_filter(v_new, 5)) / (v_new + 1e-6), 0, 1)  # 1 where a speck stands out from its surroundings
v_new = v_new + (_lift - v_new) * _peak  # lift only specks, leave smooth farm carpets and towns as they were
def glow(v, a=1.0, s1=1.2, s2=5, s3=16, k=(0.55, 0.35, 0.22)):
    return a * (v + k[0] * gaussian_filter(v, s1) * 2 + k[1] * gaussian_filter(v, s2) * 3 + k[2] * gaussian_filter(v, s3) * 4)
L_new = glow(v_new, 1.6, k=(0.6, 0.35, 0.14))
L_today = glow(v_today, 1.5, k=(0.6, 0.45, 0.3))
img = img + L_new[..., None] * AMBER + L_today[..., None] * WHITE
img = 1 - np.exp(-img * 1.25)  # soft tone map
img = np.clip(img, 0, 1)

# today-only inset image
inset = np.ones((H, W, 3)) * BG; inset[oth_mask] = OTH; inset[af_mask] = AFR
inset = np.clip(1 - np.exp(-(inset + L_today[..., None] * WHITE) * 1.25), 0, 1)

fig = plt.figure(figsize=(W / DPI, H / DPI), dpi=DPI, facecolor=BG)
ax = fig.add_axes([0, 0, 1, 1]); ax.axis("off")
ax.imshow(img, extent=(0, W, H, 0), interpolation="lanczos")
ax.set_xlim(0, W); ax.set_ylim(H, 0)
# faint borders
for gm in af.geometry:
    pg = proj_geom(gm)
    for p in ([pg] if pg.geom_type == "Polygon" else list(pg.geoms)):
        ax.plot(*p.exterior.xy, color=(1, 1, 1, 0.07), lw=0.25, zorder=3)

halo = [pe.withStroke(linewidth=1.4, foreground=BG, alpha=0.55)]
# ---------- region labels ----------
LAB = [("Ethiopian\nHighlands", 39.6, 9.9, "center"), ("Lake Victoria\nbasin", 31.2, -0.4, "right"),
       ("Northern Nigeria", 8.5, 12.7, "center"), ("Madagascar", 47.6, -11.6, "center"),
       ("Eastern Congo", 25.4, -4.8, "center"), ("Malawi", 36.6, -12.6, "left"), ("Sahel", 0.5, 17.6, "center")]
for t, lo, la, ha in LAB:
    x, y = to_px(lo, la)
    ax.text(x, y, t, fontfamily=SERI, fontsize=9.5, color="#FFE2B8", ha=ha, va="center", linespacing=0.95, zorder=8, path_effects=halo)

# ---------- title block ----------
rep = json.load(open("report.json"))
fig.text(0.045, 0.972, "Africa fully lit", fontfamily=SER, fontsize=44, color="#F4F1EA", va="top")
fig.text(0.047, 0.902, f"{rep['dark_m']} million Africans live where a satellite sees no electric light at night.",
         fontfamily=SANS, fontweight="regular", fontsize=10.5, color="#D9DCE3", va="top")
fig.text(0.047, 0.883, "Here their homes are lit. White is the light on the ground in 2025. Amber is the light still to come.",
         fontfamily=SANS, fontweight="light", fontsize=10.5, color="#B8BDC8", va="top")

# ---------- today inset ----------
ys, xs = np.where(af_mask); bx0, bx1, by0, by1 = xs.min() - 20, xs.max() + 20, ys.min() - 20, ys.max() + 20
iax = fig.add_axes([0.05, 0.315, 0.205, 0.215 * (by1 - by0) / (bx1 - bx0) * W / H / 1.0 * (0.205 / 0.215)])
iax.imshow(inset[by0:by1, bx0:bx1], interpolation="lanczos"); iax.axis("off")
for s in iax.spines.values(): s.set_visible(False)
fig.text(0.05, 0.315 + iax.get_position().height + 0.008, "The same night today", fontfamily=SANS, fontweight="medium", fontsize=8.5, color="#D9DCE3", va="bottom")

# ---------- country bars ----------
cd = pd.read_csv("country_dark.csv").sort_values("dark", ascending=False).head(8)
bx = fig.add_axes([0.05, 0.075, 0.33, 0.205]); bx.axis("off"); bx.set_xlim(0, 1); bx.set_ylim(len(cd) + 1.2, -0.2)
bx.text(0, -0.1, "Where the new lights would go", fontfamily=SANS, fontweight="medium", fontsize=8.5, color="#D9DCE3", va="top")
mx = cd.dark.max()
NAMES = {"Dem. Rep. Congo": "DR Congo"}
for i, (_, r) in enumerate(cd.iterrows()):
    y = i + 1.15
    bx.text(0, y, NAMES.get(r["name"], r["name"]), fontfamily=SANS, fontweight="regular", fontsize=7.6, color="#C7CBD4", va="center")
    bx.barh(y, 0.48 * r.dark / mx, left=0.33, height=0.42, color=AMBER, alpha=0.9)
    bx.text(0.33 + 0.48 * r.dark / mx + 0.02, y, f"{r.dark/1e6:.0f}m", fontfamily=SANS, fontsize=7.4, color="#FFC985", va="center")
k = pd.read_csv("country_dark.csv"); kk = k[k.name == "Kenya"].iloc[0]
fig.text(0.05, 0.072, f"Kenya: {kk.dark/1e6:.0f} million people, {kk.dark/kk['pop']*100:.0f}% of the country.", fontfamily=SANS, fontweight="light", fontsize=7.6, color="#B8BDC8", va="top")

# ---------- method + credits ----------
fig.text(0.955, 0.052, "Dark means NOAA-20 sees under 0.35 nW/cm²/sr within about a kilometre (median of 7 nights in 2025). Some amber homes already run on solar.\nEach new light shines as bright as towns, villages and roadsides of the same size do today in Africa's best-lit countries.",
         fontfamily=SANS, fontweight="light", fontsize=6.0, color="#7F8591", ha="right", va="bottom", linespacing=1.4)
fig.text(0.955, 0.031, "Data from NASA GIBS (VIIRS Day/Night Band, NOAA-20), GHSL population 2025 (European Commission JRC) and Natural Earth",
         fontfamily=SANS, fontweight="light", fontsize=6.0, color="#7F8591", ha="right", va="bottom")
fig.text(0.955, 0.016, "© Elias Omondi, 2026",
         fontfamily=SANS, fontweight="light", fontsize=6.0, color="#7F8591", ha="right", va="bottom")
fig.savefig("v2/day08_utopia_africa_fully_lit_v3.png", dpi=DPI, facecolor=BG)
print("saved")
