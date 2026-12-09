"""Day 10 #30DayMapChallenge (Prompting only): Deep forest."""
import json, numpy as np, geopandas as gpd, rasterio
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from matplotlib.colors import to_rgb
from worldmap import grid, sample, to_px
for f in ["CG-SemiBold","CG-Medium","CG-MediumItalic","Barlow-Light","Barlow-Regular","Barlow-Medium","Barlow-SemiBold"]:
    fm.fontManager.addfont(f"fonts/{f}.ttf")
SER, SERI, SANS = "Cormorant SemiBold", "Cormorant Medium Italic", "Barlow"
BG = "#F3EEE3"; LAND = "#E4DDCC"; INK = "#22281F"; SUB = "#6B675C"; FAINT = "#8C877B"
FOREST = np.array(to_rgb("#D3D9BD")); PALE = np.array(to_rgb("#A9CC8C")); DARK = np.array(to_rgb("#1C4A29"))
LANDc = np.array(to_rgb(LAND))
W, H, DPI = 4800, 6000, 600
fig = plt.figure(figsize=(W / DPI, H / DPI), dpi=DPI, facecolor=BG)

def colorize(f00, d00, d24, base=None):
    fa = np.clip(f00, 0, 1) * 0.85; pa = np.clip(d00, 0, 1); da = np.clip(d24, 0, 1)
    c = (base if base is not None else LANDc) * np.ones(f00.shape + (3,))
    c = c * (1 - fa[..., None]) + FOREST * fa[..., None]
    c = c * (1 - pa[..., None]) + PALE * pa[..., None]
    c = c * (1 - da[..., None]) + DARK * da[..., None]
    return c

# ---------------- world map ----------------
G = np.load("global_30s4.npy", mmap_mode="r")
MW = 4800
s, MH, lon, lat = grid(MW)
(d00, f00, d24, f24), ok = sample(G, lon, lat)
mtop = 0.875; mh = MH / H
ax = fig.add_axes([0, mtop - mh, 1, mh]); ax.axis("off"); ax.set_xlim(0, MW); ax.set_ylim(MH, 0)
cty = gpd.read_file("/home/claude/day8/data/ne_10m_admin_0_countries.geojson")
for g in cty.geometry:
    for p in (g.geoms if g.geom_type == "MultiPolygon" else [g]):
        a = np.asarray(p.exterior.coords)
        if (a[:, 1] < -58).all(): continue
        xx, yy = to_px(a[:, 0], np.clip(a[:, 1], -89, 89), s, MW)
        ax.fill(xx, yy, facecolor=LAND, edgecolor="none", zorder=1)
fa = np.clip(f00, 0, 1) * 0.85; pa = np.clip(d00 * 1.1, 0, 1); da = np.clip(d24 * 1.1, 0, 1)
alpha = np.clip(np.maximum.reduce([fa, pa, da]), 0, 1)
num = FOREST * (fa * (1 - pa) * (1 - da))[..., None] + PALE * (pa * (1 - da))[..., None] + DARK * da[..., None]
den = (fa * (1 - pa) * (1 - da) + pa * (1 - da) + da)[..., None]
rgba = np.zeros((MH, MW, 4), np.float32)
rgba[..., :3] = np.clip(np.where(den > 0, num / np.maximum(den, 1e-6), 0), 0, 1); rgba[..., 3] = alpha
ax.imshow(rgba, extent=(0, MW, MH, 0), zorder=2, interpolation="lanczos")
# panel locators on the world map
wins = json.load(open("panel_windows.json"))
NAMES = {"congo": "Central Congo Basin", "para": "Southern Pará", "chaco": "Gran Chaco", "liberia": "Upper Guinea forest", "borneo": "Central Borneo"}
SUBS = {"congo": "DR Congo", "para": "Brazil", "chaco": "Paraguay and Bolivia", "liberia": "Liberia and Guinea", "borneo": "Indonesia and Malaysia"}
ORDER = ["congo", "para", "chaco", "liberia", "borneo"]
WD = {w[0]: w for w in wins}
for i, k in enumerate(ORDER):
    n, x0, y0, x1, y1 = WD[k]
    xs = np.array([x0, x1, x1, x0, x0]); ys = np.array([y0, y0, y1, y1, y0])
    px, py = to_px(xs, ys, s, MW)
    ax.plot(px, py, color=INK, lw=0.45, zorder=4)
    ax.text(px.max() + 14, py.min() - 4, str(i + 1), fontfamily=SANS, fontweight="medium", fontsize=5.2, color=INK, va="bottom", ha="left", zorder=5)

# key and numbers in the South Pacific
kx, ky = 0.06, mtop - mh + 0.135
fig.text(kx, ky, "5.9 million km²", fontfamily=SER, fontsize=17, color="#5E8A4E", va="bottom")
fig.text(kx, ky - 0.003, "of deep forest in 2000", fontfamily=SANS, fontweight="regular", fontsize=6.4, color=SUB, va="top")
fig.text(kx, ky - 0.040, "2.6 million km²", fontfamily=SER, fontsize=17, color=DARK, va="bottom")
fig.text(kx, ky - 0.043, "still deep in 2024", fontfamily=SANS, fontweight="regular", fontsize=6.4, color=SUB, va="top")

# ---------------- panels ----------------
gx0, gw = 0.05, 0.90; n = len(ORDER); gap = 0.012
pw = (gw - gap * (n - 1)) / n; ph = pw * W / H
py0 = 0.315
fig.text(0.05, py0 + ph + 0.022, "Where the deep core shrank most, all drawn at the same scale", fontfamily=SANS, fontweight="medium", fontsize=8.0, color=INK, va="bottom")
for i, k in enumerate(ORDER):
    with rasterio.open(f"panels/dfp_{k}.tif") as src:
        a = src.read().astype(np.float32) / 250.0; t = src.transform
    la0 = (WD[k][2] + WD[k][4]) / 2
    # crop to an exact 400 km square in km
    hgt, wid = a.shape[1:]
    kmx = (t.a * 111.32 * np.cos(np.radians(la0))); kmy = (-t.e * 110.57)
    cx, cy = wid / 2, hgt / 2; hx, hy = 200 / kmx, 200 / kmy
    sub = a[:, int(cy - hy):int(cy + hy), int(cx - hx):int(cx + hx)]
    from rasterio.features import rasterize
    from affine import Affine
    t2 = t * Affine.translation(int(cx - hx), int(cy - hy))
    landm = rasterize([(g, 1) for g in cty.cx[WD[k][1]-1:WD[k][3]+1, WD[k][2]-1:WD[k][4]+1].geometry], out_shape=sub.shape[1:], transform=t2, fill=0).astype(bool)
    img = colorize(sub[1], sub[0], sub[2])
    img[~landm] = to_rgb(BG)
    axp = fig.add_axes([gx0 + i * (pw + gap), py0, pw, ph]); axp.axis("off")
    axp.imshow(img, extent=(-200, 200, -200, 200), interpolation="lanczos")
    axp.set_xlim(-200, 200); axp.set_ylim(-200, 200)
    d0 = float((sub[0] * kmx * kmy).sum()); d4 = float((sub[2] * kmx * kmy).sum())
    tx = gx0 + i * (pw + gap)
    fig.text(tx, py0 - 0.010, f"{i + 1}  {NAMES[k]}", fontfamily=SANS, fontweight="medium", fontsize=6.6, color=INK, va="top")
    fig.text(tx, py0 - 0.024, SUBS[k], fontfamily=SANS, fontweight="light", fontsize=5.8, color=SUB, va="top")
    fig.text(tx, py0 - 0.040, f"{round(d0, -3):,.0f} km² deep in 2000", fontfamily=SANS, fontweight="regular", fontsize=5.8, color="#5E8A4E", va="top")
    fig.text(tx, py0 - 0.053, f"{round(d4, -3):,.0f} km² in 2024", fontfamily=SANS, fontweight="medium", fontsize=5.8, color=DARK, va="top")
# scale bar
sbx = 0.95; sby = py0 + ph + 0.026; L = 100 / 400 * pw
fig.lines.append(plt.Line2D([sbx - L, sbx], [sby, sby], transform=fig.transFigure, color=INK, lw=0.8))
fig.text(sbx - L / 2, sby + 0.004, "100 km", fontfamily=SANS, fontsize=6, color=INK, ha="center", va="bottom")

# ---------------- text ----------------
fig.text(0.05, 0.958, "Deep forest", fontfamily=SER, fontsize=34, color=INK, va="top")
PROMPT = ("“Make a world map of deep forest. Use the Hansen Global Forest Change data. Count a place as forest if its tree cover "
          "was at least 30% in 2000, and remove all loss up to 2024. Deep forest is forest more than 5 km from any clearing, road or edge. "
          "Draw the deep forest of 2000 in pale green and the deep forest left in 2024 in dark green on top, on a cream background in "
          "Equal Earth. Under the world map, add a row of panels at the same scale for the places where the core shrank most. Title it Deep forest.”")
import textwrap
fig.text(0.05, 0.200, "Made from this one prompt", fontfamily=SANS, fontweight="medium", fontsize=6.2, color=INK, va="bottom")
fig.text(0.05, 0.194, "\n".join(textwrap.wrap(PROMPT, 118)), fontfamily=SERI, fontsize=7.6, color=SUB, va="top", linespacing=1.35)
NOTE = ("Forest is land with at least 30% tree cover in 2000, read on a 240 m grid from every second Hansen pixel. A cell counts as an edge when at least a tenth of it is open\n"
        "or cleared and it belongs to an opening about 1 km or more across, so single fallen trees do not count. Natural openings such as bogs and grassland count as edges,\n"
        "which is why patchy northern forests rarely qualify. Loss includes logging, farming and fire. Hansen detects small clearings better in recent years, which may add to the decline.")
fig.text(0.05, 0.090, NOTE, fontfamily=SANS, fontweight="light", fontsize=5.0, color=FAINT, va="top", linespacing=1.5)
fig.text(0.95, 0.020, "Data from Hansen and others, Global Forest Change 2000 to 2024 (University of Maryland), and Natural Earth",
         fontfamily=SANS, fontweight="light", fontsize=5.4, color=FAINT, ha="right", va="bottom")
fig.text(0.95, 0.009, "© Elias Omondi, 2026", fontfamily=SANS, fontweight="light", fontsize=5.4, color=FAINT, ha="right", va="bottom")
fig.savefig("day10_prompting_only_deep_forest.png", dpi=DPI, facecolor=BG)
print("saved")
