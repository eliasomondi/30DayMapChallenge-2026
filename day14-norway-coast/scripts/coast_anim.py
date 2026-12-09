"""Day 14 Borgesian map: How long is Norway's coast. Divider (ruler) walks of the mainland coast with a camera
that zooms into a fjord as the ruler shrinks. Usage: python3 coast_anim.py COAST.gpkg [frames|poster|test]"""
import sys, os, json, math, numpy as np, geopandas as gpd
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from divider import divider

SRC = sys.argv[1]; MODE = sys.argv[2] if len(sys.argv) > 2 else 'test'
FD = '/home/claude/day10/fonts/'
BG = (9, 16, 26); LAND = (21, 31, 43); COAST = (64, 84, 104); LINE = (120, 215, 255); DOT = (235, 248, 255)
TXT = (232, 238, 244); SUB = (140, 155, 170); ACC = (120, 215, 255); GRID = (38, 52, 68)
W, H, SS = 1080, 1350, 2
RULERS = [200, 100, 50, 20, 10, 5, 2, 1, 0.5, 0.2, 0.1]

g = gpd.read_file(SRC).geometry
main = max(g, key=lambda x: x.length)
MAIN = np.array(main.coords)
others = [np.array(x.coords) for x in g if x is not main]
land = gpd.read_file('/home/claude/day14/norway_land.gpkg').geometry.iloc[0]
import shapely
LANDSRC = os.environ.get('LANDSRC')            # full-resolution land polygons (mainland + islands) for drawing
_g = gpd.read_file(LANDSRC).geometry if LANDSRC else gpd.GeoSeries([land])
PARTS = np.array([p for g in _g for p in (g.geoms if g.geom_type == 'MultiPolygon' else [g]) if p.geom_type == 'Polygon'])
_area = shapely.area(PARTS)
LOD = {}
for t in [4000, 1000, 250, 60, 15, 0]:
    sel = PARTS[_area > (t * 0.7) ** 2] if t else PARTS
    g2 = shapely.simplify(sel, t, preserve_topology=False) if t else sel
    g2 = g2[~shapely.is_empty(g2)]
    LOD[t] = (g2, shapely.STRtree(g2))
print('LOD ready', flush=True)

cache = '/home/claude/day14/walks_' + os.path.basename(SRC) + '.npz'
if os.path.exists(cache):
    z = np.load(cache, allow_pickle=True); WALK = {float(k): z[k] for k in z.files}
else:
    WALK = {}
    for r in RULERS:
        WALK[float(r)] = divider(MAIN.copy(), r * 1000)
        print('ruler', r, 'steps', len(WALK[float(r)]), flush=True)
    np.savez(cache, **{str(k): v for k, v in WALK.items()})
LEN = {r: float(np.hypot(*np.diff(WALK[r], axis=0).T).sum() / 1000) for r in WALK}
json.dump({str(k): round(v, 1) for k, v in LEN.items()}, open('/home/claude/day14/lengths_' + os.path.basename(SRC) + '.json', 'w'))

# camera: full Norway -> a fjord window (Sognefjord mouth area), box half-heights in metres
minx, miny, maxx, maxy = land.bounds
FULL = ((minx + maxx) / 2, (miny + maxy) / 2, (maxy - miny) / 2 * 1.04)
from pyproj import Transformer
_tx, _ty = Transformer.from_crs(4326, 25833, always_xy=True).transform(float(os.environ.get('TLON', 5.05)), float(os.environ.get('TLAT', 61.08)))
_k = int(np.argmin(np.hypot(MAIN[:, 0] - _tx, MAIN[:, 1] - _ty)))
FJORD = (float(MAIN[_k, 0]), float(MAIN[_k, 1]), float(os.environ.get('THH', 6000)))   # zoom target on the coast
MAP = (40, 250, W - 40, H - 120)           # map viewport in output pixels

def cam(u):
    """u in [0,1] -> (cx, cy, half-height) with log interpolation of zoom"""
    u = max(0.0, min(1.0, u)); e = u * u * (3 - 2 * u)
    hh = math.exp(math.log(FULL[2]) * (1 - e) + math.log(FJORD[2]) * e)
    w = (math.log(FULL[2]) - math.log(hh)) / (math.log(FULL[2]) - math.log(FJORD[2]))
    w = w ** 0.35                                   # pan onto the target well before the zoom finishes
    return FULL[0] + (FJORD[0] - FULL[0]) * w, FULL[1] + (FJORD[1] - FULL[1]) * w, hh

F = lambda n, z: ImageFont.truetype(FD + n, int(z * SS))

def draw(ruler_idx_f, zoom_u, final=False):
    """ruler_idx_f: fractional index into RULERS (for the counter); zoom_u: camera position"""
    cx, cy, hh = cam(zoom_u)
    x0, y0, x1, y1 = [v * SS for v in MAP]
    s = (y1 - y0) / (2 * hh); ox = (x0 + x1) / 2 - s * cx; oy = (y0 + y1) / 2 + s * cy
    view = (cx - (x1 - x0) / 2 / s, cy - hh, cx + (x1 - x0) / 2 / s, cy + hh)
    def P(a): return np.column_stack([ox + s * a[:, 0], oy - s * a[:, 1]])
    def inview(a, pad):
        m = (a[:, 0] > view[0] - pad) & (a[:, 0] < view[2] + pad) & (a[:, 1] > view[1] - pad) & (a[:, 1] < view[3] + pad)
        return m
    im = Image.new('RGB', (W * SS, H * SS), BG); d = ImageDraw.Draw(im)
    tol = max([t for t in LOD if t <= 0.6 / s * SS] or [0])
    pad = 20 * SS / s
    fb = (-ox / s - pad, (oy - H * SS) / s - pad, (W * SS - ox) / s + pad, oy / s + pad)
    arr, tree = LOD[tol]; hits = arr[tree.query(shapely.box(*fb))]
    G = shapely.GeometryCollection(list(shapely.clip_by_rect(hits, *fb))) if len(hits) else shapely.GeometryCollection()
    lw = max(1, int(0.8 * SS))
    for p in (G.geoms if hasattr(G, 'geoms') else [G]):
        if p.is_empty: continue
        if p.geom_type == 'MultiPolygon':
            for qq in p.geoms: d.polygon([tuple(q) for q in P(np.array(qq.exterior.coords))], fill=LAND)
            continue
        if p.geom_type != 'Polygon': continue
        a = P(np.array(p.exterior.coords)); d.polygon([tuple(q) for q in a], fill=LAND)
        for h in p.interiors: d.polygon([tuple(q) for q in P(np.array(h.coords))], fill=BG)
    for p in (G.geoms if hasattr(G, 'geoms') else [G]):
        if p.is_empty: continue
        for qq in (p.geoms if p.geom_type == 'MultiPolygon' else [p] if p.geom_type == 'Polygon' else []):
            d.line([tuple(q) for q in P(np.array(qq.exterior.coords))], fill=COAST, width=lw)
        continue
        d.line([tuple(q) for q in P(np.array(p.exterior.coords))], fill=COAST, width=lw)
    k = int(round(ruler_idx_f)); r = RULERS[k]; walk = WALK[float(r)]
    m = inview(walk, r * 1000 * 1.5)
    if m.any():
        idx = np.flatnonzero(m); i0, i1 = max(idx[0] - 1, 0), min(idx[-1] + 2, len(walk))
        q = P(walk[i0:i1])
        glow = Image.new('RGBA', im.size, (0, 0, 0, 0)); gd = ImageDraw.Draw(glow)
        gd.line([tuple(t) for t in q], fill=LINE + (255,), width=int(2.4 * SS), joint='curve')
        im = Image.alpha_composite(im.convert('RGBA'), glow.filter(ImageFilter.GaussianBlur(5 * SS)))
        im = Image.alpha_composite(im, glow); d = ImageDraw.Draw(im)
        seg_px = r * 1000 * s
        if seg_px > 7 * SS:
            rr = min(3.2, 1.2 + seg_px / (40 * SS)) * SS
            for x, y in q: d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=DOT)
    im = im.convert('RGB'); d = ImageDraw.Draw(im)
    # header
    d.rectangle((0, 0, W * SS, 235 * SS), fill=BG)
    d.text((44 * SS, 34 * SS), "How long is Norway's coast", font=F('CG-SemiBold.ttf', 62), fill=TXT)
    rl = f'{r:g} km' if r >= 1 else f'{int(r * 1000)} m'
    d.text((46 * SS, 132 * SS), 'Ruler', font=F('Barlow-Medium.ttf', 20), fill=SUB)
    d.text((46 * SS, 156 * SS), rl, font=F('CG-SemiBold.ttf', 56), fill=TXT)
    d.text((330 * SS, 132 * SS), 'Mainland coast measured', font=F('Barlow-Medium.ttf', 20), fill=SUB)
    d.text((330 * SS, 156 * SS), f'{LEN[float(r)]:,.0f} km', font=F('CG-SemiBold.ttf', 56), fill=ACC)
    # Richardson plot (log ruler vs log length), top right
    px0, py0, pw, ph = 760 * SS, 40 * SS, 280 * SS, 170 * SS
    d.rectangle((px0, py0, px0 + pw, py0 + ph), outline=GRID, width=SS)
    lo, hi = math.log10(min(LEN.values()) * 0.9), math.log10(max(LEN.values()) * 1.1)
    lx = lambda v: px0 + pw * (math.log10(RULERS[0]) - math.log10(v)) / (math.log10(RULERS[0]) - math.log10(RULERS[-1]))
    ly = lambda v: py0 + ph - ph * (math.log10(v) - lo) / (hi - lo)
    pts = [(lx(q), ly(LEN[float(q)])) for q in RULERS if q >= r]
    if len(pts) > 1: d.line(pts, fill=ACC, width=int(1.6 * SS))
    for x, y in pts: d.ellipse((x - 3 * SS, y - 3 * SS, x + 3 * SS, y + 3 * SS), fill=DOT)
    d.text((px0, py0 + ph + 6 * SS), 'shorter ruler', font=F('Barlow-Regular.ttf', 15), fill=SUB)
    d.text((px0 + pw - 90 * SS, py0 + ph + 6 * SS), 'longer coast', font=F('Barlow-Regular.ttf', 15), fill=SUB)
    # scale bar
    nice = [500, 200, 100, 50, 20, 10, 5, 2, 1, 0.5, 0.2, 0.1, 0.05]
    sb_km = next(v for v in nice if v * 1000 * s <= 240 * SS); L = sb_km * 1000 * s
    bx, by = (MAP[2] - 30) * SS - L, (MAP[3] - 20) * SS
    d.line((bx, by, bx + L, by), fill=TXT, width=2 * SS)
    d.text((bx, by - 26 * SS), f'{sb_km:g} km' if sb_km >= 1 else f'{int(sb_km * 1000)} m', font=F('Barlow-Regular.ttf', 16), fill=SUB)
    # footer
    d.text((44 * SS, (H - 82) * SS), 'Coast walked with dividers on the Global Shoreline Vector, 30 m Landsat (Sayre et al. 2019). Islands not included.', font=F('Barlow-Regular.ttf', 15), fill=SUB)
    d.text((44 * SS, (H - 56) * SS), '© Elias Omondi, 2026', font=F('Barlow-Regular.ttf', 15), fill=SUB)
    if final:
        a = max(0.0, min(1.0, float(final)))
        ov = Image.new('RGBA', im.size, (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
        y0c = 830 * SS
        od.rectangle((0, y0c, W * SS, H * SS), fill=BG + (int(232 * a),))
        im = Image.alpha_composite(im.convert('RGBA'), ov); d = ImageDraw.Draw(im)
        c = lambda col: tuple(int(BG[i] + (col[i] - BG[i]) * a) for i in range(3))
        d.text((44 * SS, y0c + 34 * SS), '100,915 km', font=F('CG-SemiBold.ttf', 64), fill=c(ACC))
        body = ["Norway's official coastline since 2011, islands included. Kartverket's earlier",
                "figure was 83,281 km. The coast stayed where it was and the maps got finer.",
                "",
                "Borges wrote of a map as large as the empire it described. Only a map that",
                "size would give a coastline its final length."]
        for i, ln in enumerate(body):
            d.text((46 * SS, y0c + (124 + i * 30) * SS), ln, font=F('Barlow-Regular.ttf', 21), fill=c(TXT))
        d.text((44 * SS, (H - 82) * SS), 'Coast walked with dividers on the Global Shoreline Vector, 30 m Landsat (Sayre et al. 2019). Islands not included.', font=F('Barlow-Regular.ttf', 15), fill=SUB)
        d.text((44 * SS, (H - 56) * SS), '© Elias Omondi, 2026', font=F('Barlow-Regular.ttf', 15), fill=SUB)
        im = im.convert('RGB')
    return im.resize((W, H), Image.LANCZOS)

def timeline(fps=30):
    """per ruler: hold, then step; camera zoom follows ruler index"""
    out = []; n = len(RULERS)
    for k in range(n):
        hold = 2.2 if k < n - 1 else 9.0
        for f in range(int(hold * fps)):
            fade = 0.0 if k < n - 1 else max(0.0, min(1.0, (f / fps - 2.0) / 1.2))
            zu = (k + min(1.0, f / (hold * fps))) / (n - 1) if k < n - 1 else 1.0
            zu = max(0.0, (zu - 0.25) / 0.75)          # stay on whole Norway for the first rulers
            out.append((k, zu, fade))
    return out

if __name__ == '__main__':
    if MODE == 'test':
        for k, zu in [(0, 0), (4, 0.35), (7, 0.75), (10, 1.0)]:
            draw(k, zu).save(f'/home/claude/day14/t_{k}.png')
        print(LEN)
    elif MODE == 'frames':
        from multiprocessing import Pool
        tl = timeline(); os.makedirs('/home/claude/day14/frames', exist_ok=True)
        def work(i): k, zu, fa = tl[i]; draw(k, zu, fa).save(f'/home/claude/day14/frames/f{i:05d}.png'); return i
        with Pool(os.cpu_count()) as p: p.map(work, range(len(tl)), chunksize=8)
        print(len(tl), 'frames')
