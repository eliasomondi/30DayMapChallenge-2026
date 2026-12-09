import geopandas as gpd, numpy as np, math
from pyproj import Transformer
from shapely.ops import unary_union
from shapely.geometry import Polygon, MultiPolygon, LineString
from PIL import Image, ImageDraw, ImageFont

W, H = 3508, 2480
PAPER = (245, 240, 228); INK = (38, 34, 30); RED = (178, 52, 40); FAINT = (205, 196, 178)
HAND = '/home/claude/fonts/gf/gochi-hand-latin-400-normal.ttf'
def F(s): return ImageFont.truetype(HAND, s)

g = gpd.read_file('/usr/local/lib/python3.13/dist-packages/pyogrio/tests/fixtures/naturalearth_lowres/naturalearth_lowres.shp')
g = g[g.name != 'Antarctica']
land = unary_union(g.geometry.buffer(0))
tr = Transformer.from_crs('EPSG:4326', '+proj=natearth +lon_0=0', always_xy=True)
X0, X1 = tr.transform([-180, 180], [0, 0])[0]
_, YT = tr.transform(0, 84); _, YB = tr.transform(0, -58)
MX, MT, MW = 150, 330, W - 300
S = MW / (X1 - X0)
def P(lon, lat):
    x, y = tr.transform(lon, lat)
    return (MX + (x - X0) * S, MT + (YT - y) * S)

im = Image.new('RGB', (W, H), PAPER); d = ImageDraw.Draw(im)

# graticule, faint pencil, every 30 degrees
for lon in range(-180, 181, 30):
    pts = [P(lon, la) for la in np.linspace(-58, 84, 80)]
    d.line(pts, fill=FAINT, width=2)
for lat in range(-30, 84, 30):
    pts = [P(lo, lat) for lo in np.linspace(-180, 180, 120)]
    d.line(pts, fill=FAINT, width=2)

def rings(geom):
    polys = geom.geoms if isinstance(geom, MultiPolygon) else [geom]
    for p in polys:
        yield p.exterior.coords
for r in rings(land):
    pts = [P(x, y) for x, y in r]
    if len(pts) > 2:
        d.line(pts + [pts[0]], fill=INK, width=4, joint='curve')

# title
d.text((MX, 120), 'Around the world in 30 maps', font=F(118), fill=INK, anchor='ls')
d.text((MX + 4, 200), 'the places the #30DayMapChallenge took me, one red dot at a time', font=F(54), fill=(110, 100, 90), anchor='ls')

def dot(xy, r=13, col=RED):
    x, y = xy; d.ellipse([x - r, y - r, x + r, y + r], fill=col)
def ring(xy, r=11):
    x, y = xy; d.ellipse([x - r, y - r, x + r, y + r], outline=RED, width=5)
def label(xy, num, text, dx=22, dy=0, anchor='l', size=46):
    x, y = xy
    t = f'{num}  {text}'
    a = 'lm' if anchor == 'l' else 'rm'
    d.text((x + (dx if anchor == 'l' else -dx), y + dy), t, font=F(size), fill=INK, anchor=a)

places = [
    ('7 & 27', 'Baobabs', 44.4, -20.2, 'l', 0, -26),
    ('11', 'Hunga Tonga eruption', -175.4, -20.5, 'l', 0, 0),
    ('14', "Norway's coast", 9.0, 62.5, 'l', 0, 0),
    ('29', 'Braided rivers', -17.4, 63.9, 'r', 0, 46),
    ('17', 'Edge of Uru-Eu-Wau-Wau', -63.0, -11.0, 'l', 0, 0),
    ('18', 'Null Island', 0, 0, 'r', 0, 0),
    ('23', "Africa's sweetest fruits", 11.5, 3.0, 'r', 0, -48),
    ('24', 'Elephant paths, Kruger', 31.5, -24.0, 'l', 0, 30),
    ('26', 'Great Salt Lake', -112.5, 41.1, 'r', 0, 0),
]
# Day 20 dust: dashed arc Bodele -> Amazon
a, b = P(17.5, 16.8), P(-62, -2)
cx, cy = (a[0] + b[0]) / 2, min(a[1], b[1]) - 170
pts = [((1 - t) ** 2 * a[0] + 2 * (1 - t) * t * cx + t * t * b[0], (1 - t) ** 2 * a[1] + 2 * (1 - t) * t * cy + t * t * b[1]) for t in np.linspace(0, 1, 120)]
for i in range(0, 118, 6):
    d.line(pts[i:i + 3], fill=RED, width=5)
ex, ey = pts[-1]; px, py = pts[-6]; ang = math.atan2(ey - py, ex - px)
for s in (2.6, -2.6):
    d.line([(ex, ey), (ex + 30 * math.cos(ang + s), ey + 30 * math.sin(ang + s))], fill=RED, width=5)
dot(a)
d.text((pts[60][0], pts[60][1] - 34), '20  Saharan dust to the Amazon', font=F(46), fill=INK, anchor='ms')

for num, txt, lo, la, an, dx, dy in places:
    xy = P(lo, la); dot(xy); label(xy, num, txt, anchor=an, dy=dy)


# a playful marker for the next challenge: dashed red ring over India
ix, iy = P(78.9, 21.5)
for k in range(12):
    a0 = k * 30
    d.arc([ix - 15, iy - 15, ix + 15, iy + 15], a0, a0 + 17, fill=RED, width=5)
d.text((ix + 60, iy - 110), 'map #?', font=F(46), fill=INK, anchor='mm')
d.text((ix + 60, iy - 58), 'Until next time India', font=F(46), fill=INK, anchor='mm')

# Day 21 tree cities, open rings
cities = [(13.4, 52.5), (2.35, 48.85), (16.37, 48.2), (-73.57, 45.5), (-74.0, 40.7), (39.28, -6.8)]
for lo, la in cities: ring(P(lo, la))
nx, ny = P(-74.0, 40.7)
d.text((nx + 24, ny + 40), '21  Tree cities (open circles)', font=F(42), fill=INK, anchor='lm')

# Kenya inset circle in the Indian Ocean
kc = (W - 560, 2030); R = 330
kn = P(37.9, 0.3)
d.line([(kn[0]+52, kn[1]), (2560, kn[1]), (kc[0] - R * 0.6, kc[1] - R * 0.8)], fill=INK, width=3)
d.ellipse([kn[0] - 52, kn[1] - 52, kn[0] + 52, kn[1] + 52], outline=INK, width=3)
d.ellipse([kc[0] - R, kc[1] - R, kc[0] + R, kc[1] + R], fill=PAPER, outline=INK, width=4)
ken = g[g.name == 'Kenya'].geometry.iloc[0]
minx, miny, maxx, maxy = ken.bounds
ks = (R * 1.45) / max(maxx - minx, maxy - miny)
def K(lo, la): return (kc[0] + (lo - (minx + maxx) / 2) * ks, kc[1] - (la - (miny + maxy) / 2) * ks - 10)
for r in rings(ken):
    pts = [K(x, y) for x, y in r]; d.line(pts + [pts[0]], fill=INK, width=4, joint='curve')
d.text((kc[0], kc[1] - R - 22), 'Kenya', font=F(54), fill=INK, anchor='ms')
kp = [
    ('2', 'Turkana jet', 36.1, 3.6, 'l'),
    ('25', 'Mount Kenya', 37.3, -0.15, 'l'),
    ('6', 'Rift hachures', 36.1, 0.1, 'r'),
    ('4', 'Flamingo lakes', 36.0, -1.6, 'r'),
    ('3', 'Nairobi', 36.82, -1.29, 'l'),
]
for num, txt, lo, la, an in kp:
    xy = K(lo, la); dot(xy, 11); label(xy, num, txt, dx=20, anchor=an, size=40)
nb = K(36.82, -1.29); ring((nb[0] + 4, nb[1] + 36), 9)
sx, sy = K(36.82, -2.35)
# star for day 30
def star(cx, cy, r):
    p = []
    for i in range(10):
        rr = r if i % 2 == 0 else r * 0.45
        th = -math.pi / 2 + i * math.pi / 5
        p.append((cx + rr * math.cos(th), cy + rr * math.sin(th)))
    d.polygon(p, fill=INK)
star(sx, sy + 30, 20)
d.text((sx + 30, sy + 32), '30  this map, drawn here', font=F(40), fill=INK, anchor='lm')

# whole-Africa and whole-world notes
ax, ay = (1500, 1880)
d.text((ax, ay), 'All of Africa', font=F(50), fill=INK, anchor='ls')
for i, t in enumerate(['1  The fire belt', '5  Lighthouses', '8  Africa fully lit', '19  Smell of first rain']):
    d.text((ax, ay + 58 + i * 54), t, font=F(44), fill=INK, anchor='ls')

wx, wy = (MX, 1880)
d.text((wx, wy), 'The whole world', font=F(50), fill=INK, anchor='ls')
world = ['9  Cities without end', '10  Deep forest', '12  Gas flaring', '13  Bottle drift', '15  Roots',
         '16  Shade We Inherited', '22  Dymaxion world', '28  The hottest it felt']
for i, t in enumerate(world):
    d.text((wx + (i // 5) * 600, wy + 58 + (i % 5) * 54), t, font=F(44), fill=INK, anchor='ls')

d.text((W - 150, H - 70), '© Elias Omondi, 2026', font=F(44), fill=(110, 100, 90), anchor='rs')
im.save('day30_design_guide.png')
