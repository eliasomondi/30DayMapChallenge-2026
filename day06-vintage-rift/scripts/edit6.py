"""Day 6 edits on the finished vintage map: sign-off, larger north needle, Kenya locator inset."""
import numpy as np, geopandas as gpd
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy.ndimage import uniform_filter1d
from shapely.geometry import box

SRC = "/mnt/user-data/uploads/Downloads/30DayMapChallenge_Day6/day06_vintage_rift_hachures.png"
im = Image.open(SRC).convert("RGB"); a = np.asarray(im).astype(np.float32)
INK = (58, 42, 26); RED = (138, 46, 31); WATER = (110, 127, 134)
FI = "/home/claude/day6/fonts/"
def F(n, pt): return ImageFont.truetype(FI + n, int(pt * 300 / 72))
rng = np.random.default_rng(3)

# 1) erase the old sign-off and write the new one
y0, y1, x0, x1 = 2922, 2992, 1450, 2296
top = uniform_filter1d(a[y0 - 4:y0, x0:x1].mean(0), 25, axis=0); bot = uniform_filter1d(a[y1:y1 + 4, x0:x1].mean(0), 25, axis=0)
t = np.linspace(0, 1, y1 - y0)[:, None, None]
a[y0:y1, x0:x1] = top[None] * (1 - t) + bot[None] * t + rng.normal(0, 1.4, (y1 - y0, x1 - x0, 1))
im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
d.text((2282, 2950), "© Elias Omondi, 2026", font=F("IMFeENit28P.ttf", 7.6), fill=INK, anchor="rm")

# 2) a larger north needle in a ring, over the old one
cx, cy, R = 2128, 2668, 112
S = 4; n = (2 * R + 80) * S
lay = Image.new("RGBA", (n, n), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
c = n / 2
paper = tuple(int(v) for v in np.asarray(im)[cy - R - 30:cy + R + 30, cx - R - 30:cx + R + 30].reshape(-1, 3).max(0) * 0 + np.median(np.asarray(im)[2560:2580, 1960:1990].reshape(-1, 3), 0))
ld.ellipse([c - R * S, c - R * S, c + R * S, c + R * S], fill=paper + (255,), outline=INK + (255,), width=3 * S)
ld.ellipse([c - (R - 12) * S, c - (R - 12) * S, c + (R - 12) * S, c + (R - 12) * S], outline=INK + (255,), width=1 * S)
for k in range(72):   # degree ticks
    ang = np.radians(k * 5); r0 = (R - 12) * S; r1 = (R - (4 if k % 2 else 1)) * S
    ld.line([c + r0 * np.sin(ang), c - r0 * np.cos(ang), c + r1 * np.sin(ang), c - r1 * np.cos(ang)], fill=INK + (255,), width=S)
L, w = (R - 20) * S, 19 * S
ld.polygon([(c, c - L), (c - w, c), (c, c - 18 * S)], fill=INK + (255,)); ld.polygon([(c, c - L), (c + w, c), (c, c - 18 * S)], fill=paper + (255,), outline=INK + (255,))
ld.line([(c, c - L), (c + w, c), (c, c - 18 * S)], fill=INK + (255,), width=2 * S)
Ls = int(L * 0.62); ws = int(w * 0.75)
ld.polygon([(c, c + Ls), (c - ws, c), (c, c + 14 * S)], fill=paper + (255,)); ld.line([(c, c + Ls), (c - ws, c), (c, c + 14 * S)], fill=INK + (255,), width=2 * S)
ld.polygon([(c, c + Ls), (c + ws, c), (c, c + 14 * S)], fill=INK + (255,))
ld.ellipse([c - 6 * S, c - 6 * S, c + 6 * S, c + 6 * S], fill=INK + (255,))
lay = lay.resize((n // S, n // S), Image.LANCZOS)
im.paste(lay, (cx - n // S // 2, cy - n // S // 2), lay)
d = ImageDraw.Draw(im)
# N above the ring on a small paper patch
d.ellipse([cx - 30, cy - R - 66, cx + 30, cy - R - 6], fill=paper)
d.text((cx, cy - R - 34), "N", font=F("IMFeENrm28P.ttf", 15), fill=INK, anchor="mm")

# 3) Kenya locator inset, top right inside the neat line
IX0, IY0, IX1, IY1 = 1868, 424, 2150, 744
c = gpd.read_file("/home/claude/day5l/ne_50m_admin_0_countries.geojson")
lk = gpd.read_file("/home/claude/day5l/ne_50m_lakes.geojson")
LON0, LON1, LAT0, LAT1 = 33.3, 42.6, -5.2, 5.6
pad = 16
sc = min((IX1 - IX0 - 2 * pad) / (LON1 - LON0), (IY1 - IY0 - 2 * pad - 30) / (LAT1 - LAT0))
ox = IX0 + (IX1 - IX0 - (LON1 - LON0) * sc) / 2; oy = IY0 + pad + 26
def P(lo, la): return ox + (lo - LON0) * sc, oy + (LAT1 - la) * sc
S = 4
box_im = Image.new("RGB", ((IX1 - IX0) * S, (IY1 - IY0) * S), paper); bd = ImageDraw.Draw(box_im)
def PP(lo, la): x, y = P(lo, la); return ((x - IX0) * S, (y - IY0) * S)
clip = box(LON0, LAT0, LON1, LAT1)
def draw_poly(g, **kw):
    for p in getattr(g, "geoms", [g]):
        if p.is_empty or p.geom_type != "Polygon": continue
        bd.polygon([PP(*q) for q in p.exterior.coords], **kw)
cc = c.clip(clip)
sea = (222, 214, 192)
bd.rectangle([0, 0, box_im.width, box_im.height], fill=sea)
wmask = Image.new("L", box_im.size, 255)   # sea everywhere, land drawn out below
for _, r in cc.iterrows():
    draw_poly(r.geometry, fill=paper if r.ADMIN == "Kenya" else (226, 213, 184), outline=INK if r.ADMIN == "Kenya" else (150, 132, 108), width=int(1.5 * S) if r.ADMIN == "Kenya" else S)
md = ImageDraw.Draw(wmask)
for g in cc.geometry:
    for p in getattr(g, "geoms", [g]):
        if p.geom_type == "Polygon": md.polygon([PP(*q) for q in p.exterior.coords], fill=0)
for g in lk.clip(clip).geometry:
    for p in getattr(g, "geoms", [g]):
        if p.geom_type == "Polygon":
            md.polygon([PP(*q) for q in p.exterior.coords], fill=255); bd.polygon([PP(*q) for q in p.exterior.coords], fill=sea)
# ruled water, as on the old sheets: fine ink lines clipped to sea and lakes
rule = Image.new("L", box_im.size, 0); rd = ImageDraw.Draw(rule)
for yy in range(0, box_im.height, 3 * S): rd.line([0, yy, box_im.width, yy], fill=255, width=S)
rule = Image.fromarray((np.asarray(rule).astype(np.float32) * np.asarray(wmask) / 255 * 0.55).astype(np.uint8))
box_im.paste(Image.new("RGB", box_im.size, INK), (0, 0), rule)
bd = ImageDraw.Draw(box_im)
for _, r in cc.iterrows():
    for p in getattr(r.geometry, "geoms", [r.geometry]):
        if p.geom_type == "Polygon": bd.line([PP(*q) for q in p.exterior.coords], fill=INK if r.ADMIN == "Kenya" else (150, 132, 108), width=int(1.5 * S) if r.ADMIN == "Kenya" else S)
for g in lk.clip(clip).geometry:
    for p in getattr(g, "geoms", [g]):
        if p.geom_type == "Polygon": bd.line([PP(*q) for q in p.exterior.coords], fill=INK, width=S)
# map extent
bx0, by0 = PP(35.42, 0.875); bx1, by1 = PP(36.98, -0.965)
bd.rectangle([bx0, by0, bx1, by1], outline=RED, width=int(2.2 * S))
nx, ny = PP(36.82, -1.29); bd.ellipse([nx - 3 * S, ny - 3 * S, nx + 3 * S, ny + 3 * S], fill=INK)
fn = ImageFont.truetype(FI + "IMFeENit28P.ttf", int(5.6 * 300 / 72) * S); fk = ImageFont.truetype(FI + "IMFeENsc28P.ttf", int(7.2 * 300 / 72) * S)
bd.text((nx + 6 * S, ny + 2 * S), "Nairobi", font=fn, fill=INK, anchor="lt")
kx, ky = PP(38.6, 1.2); bd.text((kx, ky), "Kenya", font=fk, fill=INK, anchor="mm")
box_im = box_im.resize((IX1 - IX0, IY1 - IY0), Image.LANCZOS)
im.paste(box_im, (IX0, IY0)); d = ImageDraw.Draw(im)
d.rectangle([IX0, IY0, IX1, IY1], outline=INK, width=3); d.rectangle([IX0 + 6, IY0 + 6, IX1 - 6, IY1 - 6], outline=INK, width=1)
d.rectangle([IX0 + 7, IY0 + 7, IX1 - 7, IY0 + 40], fill=paper)
d.line([IX0 + 6, IY0 + 41, IX1 - 6, IY0 + 41], fill=INK, width=1)
d.text(((IX0 + IX1) / 2, IY0 + 24), "Situation of this sheet", font=F("IMFeENit28P.ttf", 6.6), fill=INK, anchor="mm")
im.save("/home/claude/day6/day06_vintage_rift_hachures.png", optimize=True)
im.resize((600, 750), Image.LANCZOS).save("/tmp/claude-0/v_new_small.jpg")
im.crop((1820, 380, 2300, 800)).save("/tmp/claude-0/inset.png"); im.crop((1950, 2480, 2300, 3000)).save("/tmp/claude-0/na2.png")
print("ok")
