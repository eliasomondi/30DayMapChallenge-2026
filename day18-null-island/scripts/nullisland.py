import json, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
from pyproj import Transformer
import geopandas as gpd

F = '/home/claude/day10/fonts/'
SS = 2  # draw at twice the size, then shrink for smooth lines
W, H = 3000, 1600
def fnt(n, s): return ImageFont.truetype(F + n, s * SS)
T = fnt('CG-SemiBold.ttf', 96); B = fnt('Barlow-Regular.ttf', 33); BIG = fnt('CG-SemiBold.ttf', 74)
LB = fnt('Barlow-Medium.ttf', 27); LS = fnt('Barlow-Regular.ttf', 24); C = fnt('Barlow-Regular.ttf', 23)
SEA = (13, 19, 30); LAND = (36, 44, 58); EDGE = (52, 62, 78)
INK = (238, 234, 224); SUB = (160, 164, 170); ARC = np.array([242, 184, 98.])

counts = {}
for kv in open('raw/gbif_null_countries.txt').read().strip().split(';'):
    k, v = kv.split(','); counts[k] = int(v)
TOTAL = 1418005

fw = Transformer.from_crs('EPSG:4326', '+proj=eqearth +datum=WGS84', always_xy=True)
xmax = fw.transform(180, 0)[0]; ymax = fw.transform(0, 84)[1]; ymin = fw.transform(0, -60)[1]
MX, MY, MW = 60, 250, 2880
sc = MW / (2 * xmax)
def P(lon, lat):
    x, y = fw.transform(lon, lat); return ((MX + (x + xmax) * sc) * SS, (MY + (ymax - y) * sc) * SS)

im = Image.new('RGB', (W * SS, H * SS), SEA); d = ImageDraw.Draw(im)
c = gpd.read_file('/home/claude/day5/data/ne_10m_admin_0_countries.geojson')
c = c[c['CONTINENT'] != 'Antarctica']
for g in c.geometry:
    for poly in getattr(g, 'geoms', [g]):
        xs, ys = poly.exterior.coords.xy
        pts = [P(x, y) for x, y in zip(xs, ys) if y > -60]
        if len(pts) > 2: d.polygon(pts, fill=LAND, outline=EDGE)

# where each record says it came from: a point inside its country (largest part), Antarctica by hand
cc = gpd.read_file('/home/claude/day5/data/ne_10m_admin_0_countries.geojson')
iso = cc['ISO_A2_EH'].where(cc['ISO_A2_EH'] != '-99', cc['ISO_A2'])
start = {}
for k, g in zip(iso, cc.geometry):
    if k in counts and k not in start:
        big = max(getattr(g, 'geoms', [g]), key=lambda p: p.area); rp = big.representative_point(); start[k] = (rp.x, rp.y)
start['AQ'] = (0, -58)
x0, y0 = P(0, 0)
lines = Image.new('RGB', im.size, (0, 0, 0)); ld = ImageDraw.Draw(lines)
nmax = max(counts.values())
for k in sorted(counts, key=counts.get):
    if k not in start: continue
    n = counts[k]; sx, sy = P(*start[k])
    dx, dy = x0 - sx, y0 - sy; L = np.hypot(dx, dy)
    if L < 5: continue
    # bow every arc the same way round, so the lines sweep in toward the island
    cx, cy = sx + dx / 2 - dy * 0.22, sy + dy / 2 + dx * 0.22
    t = np.linspace(0, 1, 90)
    bx = (1 - t) ** 2 * sx + 2 * (1 - t) * t * cx + t ** 2 * x0; by = (1 - t) ** 2 * sy + 2 * (1 - t) * t * cy + t ** 2 * y0
    s = (np.log10(n) / np.log10(nmax))
    wdt = max(1, int((0.7 + 5.5 * s ** 2.2) * SS)); a = 0.22 + 0.78 * s ** 1.4
    ld.line(list(zip(bx, by)), fill=tuple((ARC * a).astype(int)), width=wdt, joint='curve')
glow = lines.filter(ImageFilter.GaussianBlur(9 * SS))
im = ImageChops.add(im, glow); im = ImageChops.add(im, lines)
d = ImageDraw.Draw(im)
# the island itself
for r, col in [(30, (60, 44, 22)), (18, (140, 100, 50)), (9, (255, 226, 170))]:
    d.ellipse([x0 - r * SS, y0 - r * SS, x0 + r * SS, y0 + r * SS], fill=col)
im = Image.blend(im, im.filter(ImageFilter.GaussianBlur(2)), 0.0)
d = ImageDraw.Draw(im)

def tx(x, y, s, f, col, anc='la', stroke=0):
    d.text((x * SS, y * SS), s, font=f, fill=col, anchor=anc, stroke_width=stroke * SS, stroke_fill=SEA)
tx(70, 50, 'The busiest island that is not there', T, INK)
tx(74, 166, 'Wildlife records that landed at 0° latitude 0° longitude, in open sea off West Africa, when their real location went missing.', B, SUB)
ix, iy = x0 / SS, y0 / SS
tx(ix + 44, iy - 30, 'Null Island', LB, INK, stroke=4)
tx(ix + 44, iy + 2, '0° N 0° E, home to one weather buoy', LS, SUB, stroke=4)
tx(ix + 40, iy + 150, f'{TOTAL:,}', BIG, INK, stroke=4)
tx(ix + 44, iy + 236, 'records sit on this one point, among them', LS, SUB, stroke=4)
tx(ix + 44, iy + 268, '147,048 rice plants, 518 bearded dragons,', LS, SUB, stroke=4)
tx(ix + 44, iy + 300, '34 roe deer and 3 lions', LS, SUB, stroke=4)
for k, nm in [('BR', 'Brazil'), ('ES', 'Spain'), ('CR', 'Costa Rica'), ('US', 'United States'), ('CN', 'China'), ('IN', 'India')]:
    sx, sy = P(*start[k]); sx /= SS; sy /= SS
    off = {'BR': (-30, 20, 'ra'), 'ES': (-24, -54, 'ra'), 'CR': (-24, -10, 'ra'), 'US': (0, -60, 'ma'), 'CN': (0, -60, 'ma'), 'IN': (0, 20, 'ma')}[k]
    tx(sx + off[0], sy + off[1], nm, LB, INK, off[2], stroke=4)
    tx(sx + off[0], sy + off[1] + 32, f'{counts[k]:,}', LS, SUB, off[2], stroke=4)
tx(70, H - 80, 'Occurrence records with coordinates exactly 0, 0 in GBIF, the Global Biodiversity Information Facility, on 20 October 2026. Each line starts in the country the record names.', C, SUB)
tx(70, H - 46, '© Elias Omondi, 2026', C, SUB)
im = im.resize((W, H), Image.LANCZOS)
im.save('out/day18_null_island.png'); print('ok')
