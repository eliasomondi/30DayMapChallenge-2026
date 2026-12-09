# Day 23 (Taste): Africa's sweetest fruits
# GBIF occurrence records of four intensely sweet (or sweetening) fruits over current tree cover
# (MODIS VCF MOD44B 2025, averaged 250 m -> 1 km) and SRTM relief. Atlas styling: layered forest
# greens, contrast-boosted (not height-exaggerated) shading, coastal water lines, soft glowing dots.
import json, glob, numpy as np, rasterio
from rasterio.merge import merge
from rasterio.warp import reproject, Resampling
from rasterio.transform import from_bounds
from scipy import ndimage
from PIL import Image, ImageDraw, ImageFont, ImageFilter

D = '/home/claude/day23/'
F = '/home/claude/fonts/'
W0, S0, E0, N0 = -18.5, -11.0, 31.5, 14.0
U = 2                       # layout unit: 1 = the original 2400 px design
W, H = 2400 * U, 1200 * U
SS = 2                      # supersampling for vector work
ppd = W / (E0 - W0)

def px(lon, lat, s=1): return ((lon - W0) * ppd * s, (N0 - lat) * ppd * s)
def hexrgb(h): return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))

SP = {'S': ('Miracle berry', 'miraculin', '#2a74c4'), 'D': ('Serendipity berry', 'monellin', '#f08a0c'),
      'P': ('Oubli', 'brazzein', '#8a3cc8'), 'T': ('Katemfe', 'thaumatin', '#d7192f')}
LEGEND_ORDER = ['T', 'D', 'P', 'S']

def load(pattern):
    srcs = [rasterio.open(f) for f in sorted(glob.glob(D + pattern))]
    arr, tr = merge(srcs) if len(srcs) > 1 else (srcs[0].read(), srcs[0].transform)
    dst = np.zeros((H, W), np.float32)
    reproject(arr[0].astype(np.float32), dst, src_transform=tr, src_crs='EPSG:4326',
              dst_transform=from_bounds(W0, S0, E0, N0, W, H), dst_crs='EPSG:4326', resampling=Resampling.bilinear)
    return dst

tc = np.clip(load('day23_vcf1k_*.tif') / 80.0, 0, 1)   # MODIS VCF saturates near 80% in closed forest

def polys(g):
    return [g['coordinates']] if g['type'] == 'Polygon' else g['coordinates'] if g['type'] == 'MultiPolygon' else []

def raster_polys(fn, s):
    img = Image.new('L', (W * s, H * s), 0); d = ImageDraw.Draw(img)
    for f in json.load(open(D + fn))['features']:
        for p in polys(f['geometry']):
            xs = [x for x, y in p[0]]; ys = [y for x, y in p[0]]
            if max(xs) < W0 - 1 or min(xs) > E0 + 1 or max(ys) < S0 - 1 or min(ys) > N0 + 1: continue
            d.polygon([px(x, y, s) for x, y in p[0]], fill=255)
            for hole in p[1:]: d.polygon([px(x, y, s) for x, y in hole], fill=0)
    return np.array(img.resize((W, H), Image.LANCZOS)) / 255.0

land = np.maximum(raster_polys('ne_10m_land.geojson', SS), raster_polys('ne_10m_minor_islands.geojson', SS))
lakes = raster_polys('ne_10m_lakes.geojson', SS)
land = np.clip(land - lakes, 0, 1)

# --- forest: layered greens by tree cover -----------------------------------------------
stops = [(0.00, '#ebe4d3'), (0.12, '#e2dcc4'), (0.30, '#c9caa0'), (0.50, '#9fb27f'),
         (0.70, '#6f9566'), (0.85, '#4d7a52'), (1.00, '#3a6544')]
xs = np.array([s for s, _ in stops]); cs = np.array([hexrgb(c) for _, c in stops], float)
t = np.clip(tc, 0, 1)
col = np.stack([np.interp(t, xs, cs[:, i]) for i in range(3)], -1)

# --- relief: ray-traced shaded relief rendered in Blender (blender_relief.py), 10x vertical exaggeration ---
rel = np.array(Image.open(D + 'relief_x10_4800.png')).astype(np.float32) / 65535.0
if rel.shape != (H, W):
    rel = np.array(Image.fromarray(rel).resize((W, H), Image.BILINEAR))
flat = np.median(rel[land < 0.05])                       # brightness of level ground (the sea surface)
sh = (rel - flat) / flat
col = col * (1 + 1.6 * np.clip(sh, -0.6, 0.5)[..., None])

# --- ocean with coastal water lines ------------------------------------------------------
OCEAN = np.array(hexrgb('#f3f1eb'), float)
LINE = np.array(hexrgb('#9fb3b5'), float)
lab_, n_ = ndimage.label(land > 0.5)
sizes = ndimage.sum(np.ones_like(lab_), lab_, range(1, n_ + 1))
mainland = np.isin(lab_, 1 + np.nonzero(sizes > 20000 * U * U)[0])   # water lines follow the mainland only
dist = ndimage.distance_transform_edt(~mainland)                     # px from the mainland coast
ocean = np.broadcast_to(OCEAN, (H, W, 3)).copy()
glow = np.exp(-dist / (14 * U))                                # soft tint hugging the shore
ocean = ocean * (1 - 0.10 * glow[..., None]) + np.array(hexrgb('#dfe7e4'), float) * 0.10 * glow[..., None]
for i, dd in enumerate([5, 11, 18, 26, 35, 45, 56]):
    dd = dd * U
    a = np.clip(1 - np.abs(dist - dd) / (1.5 * U), 0, 1) * (0.75 * (0.84 ** i))
    ocean = ocean * (1 - a[..., None]) + LINE * a[..., None]

img = ocean * (1 - land[..., None]) + col * land[..., None]
base = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).convert('RGBA')

# --- vector overlay (lines, labels, legend, text) ----------------------------------------
ov = Image.new('RGBA', (W * SS, H * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)

def lines(fn, colour, width):
    for f in json.load(open(D + fn))['features']:
        g = f['geometry']; parts = [g['coordinates']] if g['type'] == 'LineString' else g['coordinates']
        for part in parts:
            xs_ = [x for x, y in part]; ys_ = [y for x, y in part]
            if max(xs_) < W0 - 1 or min(xs_) > E0 + 1 or max(ys_) < S0 - 1 or min(ys_) > N0 + 1: continue
            d.line([px(x, y, SS) for x, y in part], fill=colour, width=width, joint='curve')

lines('ne_10m_admin_0_boundary_lines_land.geojson', (120, 110, 92, 110), int(1.0 * U * SS))
lines('ne_10m_coastline.geojson', (110, 112, 104, 255), int(1.1 * U * SS))

def font(name, size, var=None):
    f = ImageFont.truetype(F + name, int(size * U * SS))
    if var: f.set_variation_by_name(var)
    return f

# --- points: soft glow layer + crisp cores -----------------------------------------------
OFFSHORE = {(5.13, 1.52), (5.18, 1.14), (5.50, 0.49), (5.39, 0.11), (5.51, 0.11)}  # Ghana sheets, lost minus sign
pts = []
for tok in open(D + 'gbif_points.txt').read().strip().split(';'):
    k = tok[0]; la, lo = map(float, tok[1:].split(','))
    if not (W0 < lo < E0 and S0 < la < N0): continue
    if k == 'P' and lo > 30: continue                       # isolated Ethiopian records
    if (la, lo) in OFFSHORE: continue
    pts.append((k, lo, la))
ORDER = ['S', 'D', 'P', 'T']
gl = Image.new('RGBA', (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(gl)
for k in ORDER:
    c = hexrgb(SP[k][2])
    for kk, lo, la in pts:
        if kk != k: continue
        x, y = px(lo, la); r = 9 * U
        gd.ellipse([x - r, y - r, x + r, y + r], fill=c + (70,))
gl = gl.filter(ImageFilter.GaussianBlur(6 * U))
base.alpha_composite(gl)
R = 3.6 * U * SS
for k in ORDER:
    c = hexrgb(SP[k][2])
    for kk, lo, la in pts:
        if kk != k: continue
        x, y = px(lo, la, SS); o = 0.9 * U * SS
        d.ellipse([x - R - o, y - R - o, x + R + o, y + R + o], fill=(250, 247, 240, 200))
        d.ellipse([x - R, y - R, x + R, y + R], fill=c + (225,))

# --- labels -------------------------------------------------------------------------------
lab = font('Barlow-Medium.ttf', 14)
COUNTRIES = [('GUINEA', -11.2, 10.9), ('LIBERIA', -9.6, 6.6), ("CÔTE D'IVOIRE", -5.6, 8.6), ('GHANA', -1.3, 8.9),
             ('BENIN', 2.3, 10.4), ('NIGERIA', 8.0, 10.2), ('CAMEROON', 13.6, 7.2), ('CENTRAL AFRICAN REP.', 20.8, 6.9),
             ('GABON', 11.2, -2.4), ('CONGO', 15.4, -1.8), ('DR CONGO', 22.6, -5.2), ('ANGOLA', 17.5, -9.6)]
trk = 2.4 * U * SS
for name, lo, la in COUNTRIES:
    x, y = px(lo, la, SS)
    tw = sum(d.textlength(ch, font=lab) for ch in name) + trk * (len(name) - 1)
    cx = x - tw / 2
    for ch in name:
        d.text((cx, y), ch, font=lab, fill=(96, 88, 74, 255), anchor='lm',
               stroke_width=int(2.2 * U * SS), stroke_fill=(238, 233, 220, 170))
        cx += d.textlength(ch, font=lab) + trk
d.text(px(-6.0, 1.2, SS), 'Gulf of Guinea', font=font('CGI.ttf', 28), fill=(118, 138, 140, 255), anchor='mm')

import os
TITLE_FONT = os.environ.get('TITLE_FONT', 'Gloock-Regular.ttf'); TITLE_VAR = os.environ.get('TITLE_VAR') or None
TITLE_SIZE = float(os.environ.get('TITLE_SIZE', '58'))
tf = font(TITLE_FONT, TITLE_SIZE, TITLE_VAR)
if not os.environ.get('NOTITLE'): d.text((60 * U * SS, 46 * U * SS), "Africa’s sweetest fruits", font=tf, fill=(38, 36, 32, 255))

lx, ly = 72 * U * SS, 760 * U * SS
nf = font('Barlow-Medium.ttf', 24); pf = font('Barlow-Regular.ttf', 18)
for i, k in enumerate(LEGEND_ORDER):
    name, prot, c = SP[k]
    y = ly + i * 62 * U * SS; r = 8 * U * SS; o = 1.6 * U * SS
    d.ellipse([lx - r - o, y - r - o, lx + r + o, y + r + o], fill=(250, 247, 240, 255))
    d.ellipse([lx - r, y - r, lx + r, y + r], fill=hexrgb(c) + (255,))
    d.text((lx + 22 * U * SS, y - 2 * U * SS), name, font=nf, fill=(45, 42, 38, 255), anchor='ls')
    d.text((lx + 22 * U * SS, y + 4 * U * SS), prot, font=pf, fill=(118, 112, 102, 255), anchor='lt')

ff = font('Barlow-Regular.ttf', 15)
d.text((60 * U * SS, 1150 * U * SS), 'GBIF occurrence records, MODIS tree cover 2025, SRTM elevation, Natural Earth',
       font=ff, fill=(128, 122, 112, 255), anchor='ls')
d.text((60 * U * SS, 1175 * U * SS), '© Elias Omondi, 2026', font=ff, fill=(128, 122, 112, 255), anchor='ls')

base.alpha_composite(ov.resize((W, H), Image.LANCZOS))
base.convert('RGB').save(D + os.environ.get('OUT', 'day23_africas_sweetest_fruits.png'), optimize=True)
print('points', len(pts))
