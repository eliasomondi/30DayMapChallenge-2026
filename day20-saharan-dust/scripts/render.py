"""Saharan dust over the Atlantic, 2020, as hexagons.
Data: NASA MERRA-2 hourly aerosol diagnostics (DUEXTTAU, dust aerosol optical thickness at 550 nm),
averaged to daily means in Earth Engine (NASA/GSFC/MERRA/aer/2), exported on a 0.625 x 0.5 degree grid
covering 100W-45E, 25S-45N, stored as AOT x 1000 (uint16)."""
import json, math, sys, datetime as dt
import numpy as np, tifffile
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from shapely.geometry import shape, Point
from shapely.ops import unary_union
from shapely.prepared import prep

W, H = 1920, 1080
LON0, LAT1, K = -95.0, 45.0, 14.2          # x=(lon-LON0)*K, y=(LAT1-lat)*K
HEXW = 1.25
S = HEXW / math.sqrt(3)
RPX = S * K
FD = '/home/claude/fonts/'
SEA = (12, 16, 22); LANDC = (27, 31, 37)
D0 = dt.date(2020, 1, 1)

# data grid: x0=-100, dx=0.625 ; y0=45, dy=-0.5
A = tifffile.imread('dust.tif').astype(np.float32) / 100.0     # (rows, cols, days)
if A.shape[0] == 366: A = np.moveaxis(A, 0, -1)
NR, NC, ND = A.shape

def sample(lon, lat):
    c = (lon + 100) / 0.625 - 0.5; r = (45 - lat) / 0.5 - 0.5
    c0 = int(math.floor(c)); r0 = int(math.floor(r)); fc = c - c0; fr = r - r0
    c0 = max(0, min(NC - 2, c0)); r0 = max(0, min(NR - 2, r0))
    return (A[r0, c0] * (1 - fc) * (1 - fr) + A[r0, c0 + 1] * fc * (1 - fr) +
            A[r0 + 1, c0] * (1 - fc) * fr + A[r0 + 1, c0 + 1] * fc * fr)

def lonlat(q, r): return HEXW * (q + r / 2), -1.5 * S * r
def px(lon, lat): return (lon - LON0) * K, (LAT1 - lat) * K
def hexpoly(cx, cy, rp): return [(cx + rp * math.cos(math.radians(60 * i - 30)), cy + rp * math.sin(math.radians(60 * i - 30))) for i in range(6)]

land = prep(unary_union([shape(f['geometry']) for f in json.load(open('/home/claude/day13/ne50land.geojson'))['features']]))
HEXES = []   # (x, y, is_land, series)
for r in range(-60, 60):
    for q in range(-120, 120):
        lon, lat = lonlat(q, r); x, y = px(lon, lat)
        if -15 < x < W + 15 and -15 < y < H + 15:
            HEXES.append((x, y, land.contains(Point(lon, lat)), sample(lon, lat)))

F_T = ImageFont.truetype(FD + 'CG.ttf', 64); F_T.set_variation_by_name('Medium')
F_S = ImageFont.truetype(FD + 'Barlow-Regular.ttf', 24)
F_L = ImageFont.truetype(FD + 'Barlow-Medium.ttf', 15)
F_D = ImageFont.truetype(FD + 'CG.ttf', 52); F_D.set_variation_by_name('Medium')
F_F = ImageFont.truetype(FD + 'Barlow-Regular.ttf', 17)

LABELS = [('SAHARA', 8, 25), ('BODÉLÉ DEPRESSION', 18, 15.2), ('AMAZON', -62, -5), ('ATLANTIC OCEAN', -38, 8),
          ('CARIBBEAN SEA', -74, 15.3), ('GULF OF MEXICO', -86, 25.5), ('WEST AFRICA', -2, 9.5)]

def spaced(d, xy, text, font, fill, track=2.5):
    ws = [font.getlength(c) for c in text]; tot = sum(ws) + track * (len(text) - 1)
    x, y = xy; x -= tot / 2
    for c, w in zip(text, ws):
        d.text((x, y), c, font=font, fill=fill, stroke_width=3, stroke_fill=SEA); x += w + track

def color(v):
    # dust optical thickness -> (alpha, rgb); 0.1 faint haze, 1.0+ thick plume
    a = np.clip((v - 0.05) / 1.5, 0, 1) ** 0.7
    stops = [(0.0, (120, 82, 46)), (0.45, (214, 150, 78)), (0.8, (246, 206, 140)), (1.0, (255, 240, 210))]
    for (p0, c0), (p1, c1) in zip(stops, stops[1:]):
        if a <= p1:
            f = (a - p0) / (p1 - p0); return a, tuple(c0[i] + (c1[i] - c0[i]) * f for i in range(3))
    return a, stops[-1][1]

def frame(t):
    d0 = int(math.floor(t)); f = t - d0; d1 = min(ND - 1, d0 + 1)
    im = Image.new('RGB', (W * 2, H * 2), SEA); dr = ImageDraw.Draw(im)
    glow = Image.new('L', (W, H), 0); dg = ImageDraw.Draw(glow)
    for x, y, isl, ser in HEXES:
        v = ser[d0] * (1 - f) + ser[d1] * f
        base = np.array(LANDC if isl else (17, 22, 29), float)
        a, c = color(v)
        col = base * (1 - a) + np.array(c) * a
        dr.polygon(hexpoly(2 * x, 2 * y, 2 * RPX * 0.92), fill=tuple(int(k) for k in col))
        if a > 0.35: dg.polygon(hexpoly(x, y, RPX), fill=int(255 * (a - 0.35) / 0.65))
    im = im.resize((W, H), Image.LANCZOS)
    g = np.array(glow.filter(ImageFilter.GaussianBlur(16)), float)[..., None] / 255
    arr = np.array(im, float) + g * np.array([255, 190, 110]) * 0.35
    im = Image.fromarray(arr.clip(0, 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    for t_, lo, la in LABELS:
        x, y = px(lo, la); spaced(d, (x, y - 8), t_, F_L, (150, 154, 160))
    d.text((72, 52), 'Saharan dust over the Atlantic, 2020', font=F_T, fill=(236, 232, 222), stroke_width=4, stroke_fill=SEA)
    day = D0 + dt.timedelta(days=d0)
    d.text((1850, 52), day.strftime('%-d %B'), font=F_D, fill=(236, 232, 222), anchor='ra', stroke_width=4, stroke_fill=SEA)
    d.text((72, 1018), 'Dust aerosol optical depth, daily means from NASA MERRA-2, binned into hexagons 1.25° wide.', font=F_F, fill=(150, 153, 158), stroke_width=3, stroke_fill=SEA)
    d.text((72, 1043), '© Elias Omondi, 2026', font=F_F, fill=(150, 153, 158), stroke_width=3, stroke_fill=SEA)
    return im

if __name__ == '__main__':
    if sys.argv[1] == '--still':
        frame(float(sys.argv[2])).save(sys.argv[3])
