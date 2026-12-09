"""Day 14: Norway's coast measured with shrinking dividers, drawn as a soft shaded-relief atlas map.
Same timeline and camera as the first version; only the cartography changed.
Usage: python3 coast_atlas.py [test|frames]"""
import sys, os, json, math, numpy as np, rasterio, geopandas as gpd, shapely
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from rasterio.features import rasterize
from shapely.geometry import box
from style import render

MODE = sys.argv[1] if len(sys.argv) > 1 else 'test'
D = '/home/claude/day14/'
FD = D + 'fonts/'
W, H, SS = 1080, 1350, 2
RULERS = [200, 100, 50, 20, 10, 5, 2, 1, 0.5, 0.2, 0.1]
PAPER = (243, 236, 218); INK = (44, 48, 46); SUBINK = (112, 116, 110); RED = (214, 32, 128); WATERTXT = (92, 128, 150)
ROADC = (250, 238, 214); ROADE = (214, 150, 96)

# ---------- basemap levels ----------
nor = gpd.read_file(D + 'ne/ne_10m_admin_0_countries.geojson')
nor = nor[nor.ADMIN.isin(['Norway', 'Sweden', 'Finland', 'Russia'])][['ADMIN', 'geometry']].clip(box(-2, 54, 40, 73)).to_crs(25833)
NORWAY = nor[nor.ADMIN == 'Norway'].geometry.union_all()
OTHERS = nor[nor.ADMIN != 'Norway'].geometry.union_all().buffer(-1500)
LEVELS = []
for n, res in [('A2', 400), ('B', 100), ('C2', 30)]:
    r = rasterio.open(f'{D}data/norway_dem_{n}_{res}m.tif'); z = r.read(1).astype(float); T = r.transform
    wp = f'{D}data/norway_water_{n}_{res}m.tif'
    water = rasterio.open(wp).read(1) > 0 if os.path.exists(wp) else (z <= 0)
    water = water | (z <= 0)
    if n == 'A2':   # pad the full-view level: sea to the west, north and south, land to the east
        pd = 500
        z = np.pad(z, pd, constant_values=0); water = np.pad(water, pd, constant_values=True)
        z[:, -pd:] = np.where(z[:, -pd:] == 0, 50, z[:, -pd:]); water[:, -pd:] = False
        T = rasterio.Affine(T.a, 0, T.c - pd * T.a, 0, T.e, T.f + pd * res)
    inside = rasterize([(NORWAY.buffer(25000).difference(OTHERS), 1)], out_shape=z.shape, transform=T).astype(bool) | (z <= 0)   # Norway and its offshore islands
    rgb, _ = render(z, water, inside, res)
    LEVELS.append(dict(name=n, res=res, img=Image.fromarray(rgb), x0=T.c, y0=T.f, w=z.shape[1], h=z.shape[0]))
    print('level', n, z.shape, flush=True)


def level_crop(L, view, ow, oh):
    """resample one level to the output viewport (x0,y0,x1,y1 in metres)"""
    x0, y0, x1, y1 = view
    px = lambda x: (x - L['x0']) / L['res']; py = lambda y: (L['y0'] - y) / L['res']
    return L['img'].transform((ow, oh), Image.EXTENT, (px(x0), py(y1), px(x1), py(y0)), Image.BICUBIC, fillcolor=(247, 241, 226))


def covers(L, view):
    x0, y0, x1, y1 = view
    return (x0 >= L['x0'] and x1 <= L['x0'] + L['w'] * L['res'] and y1 <= L['y0'] and y0 >= L['y0'] - L['h'] * L['res'])


def basemap(view, ow, oh):
    mpp = (view[2] - view[0]) / ow                       # metres per output pixel
    im = level_crop(LEVELS[0], view, ow, oh)
    for L in LEVELS[1:]:
        if not covers(L, view): continue
        # blend in as soon as the coarser level would be blurry
        a = np.clip((LEVELS[LEVELS.index(L) - 1]['res'] / mpp - 0.7) / 0.6, 0, 1)
        if a <= 0: continue
        im = Image.blend(im, level_crop(L, view, ow, oh), float(a))
    return im

# ---------- vector context ----------
P = gpd.read_file(D + 'ne/ne_10m_populated_places_simple.geojson')
P = P[(P.adm0name == 'Norway') & (P.scalerank <= 7)].to_crs(25833)
PLACES = [(r['name'], r.geometry.x, r.geometry.y, int(r['scalerank'])) for _, r in P.iterrows()]
R = gpd.read_file(D + 'ne/ne_10m_roads.geojson', bbox=(4, 57.8, 31.5, 71.3))
R = R[R.continent == 'Europe'].to_crs(25833)
R = R[R.intersects(NORWAY) & (R.scalerank <= 5)]
ROADS = [np.array(g.coords) for geom in R.geometry for g in (geom.geoms if geom.geom_type == 'MultiLineString' else [geom])]
from pyproj import Transformer
TO = Transformer.from_crs(4326, 25833, always_xy=True).transform
SEAS = [('NORWEGIAN SEA', 4.0, 66.5, 0), ('NORTH SEA', 4.6, 58.4, 0), ('BARENTS SEA', 27, 72.0, 0), ('SKAGERRAK', 9.0, 57.9, 0)]
COUNTRIES = [('SWEDEN', 15.5, 62.6), ('FINLAND', 26.0, 67.6), ('NORWAY', 8.6, 61.7)]
ZOOMLAB = [('Sognefjorden', 5.48, 61.075, 'water'), ('Solund', 4.86, 61.13, 'land'), ('Bulandet', 4.63, 61.29, 'land'),
           ('Fensfjorden', 5.05, 60.87, 'water'), ('Atløy', 5.07, 61.33, 'land')]

# ---------- coastline walks ----------
WALK = {float(k): v for k, v in np.load(D + 'walks.npz').items()}
LEN = {r: float(np.hypot(*np.diff(WALK[r], axis=0).T).sum() / 1000) for r in WALK}
json.dump({str(k): round(v, 1) for k, v in LEN.items()}, open(D + 'lengths.json', 'w'))
MAIN = np.load(D + 'main_xy.npy')

minx, miny, maxx, maxy = NORWAY.bounds
FULL = ((minx + maxx) / 2, (miny + maxy) / 2, (maxy - miny) / 2 * 1.04)
_tx, _ty = TO(5.05, 61.08)
_k = int(np.argmin(np.hypot(MAIN[:, 0] - _tx, MAIN[:, 1] - _ty)))
FJORD = (float(MAIN[_k, 0]), float(MAIN[_k, 1]), 6000.0)
MAP = (40, 250, W - 40, H - 120)


def cam(u):
    u = max(0.0, min(1.0, u)); e = u * u * (3 - 2 * u)
    hh = math.exp(math.log(FULL[2]) * (1 - e) + math.log(FJORD[2]) * e)
    w = (math.log(FULL[2]) - math.log(hh)) / (math.log(FULL[2]) - math.log(FJORD[2]))
    w = w ** 0.35
    return FULL[0] + (FJORD[0] - FULL[0]) * w, FULL[1] + (FJORD[1] - FULL[1]) * w, hh


F = lambda n, z: ImageFont.truetype(FD + n, int(z * SS))
FC = 'fira-sans-condensed-latin-%d-%s.woff'
FS = 'fira-sans-latin-%d-%s.woff'


def spaced(d, xy, s, font, fill, track, anchor='mm'):
    """letter-spaced text centred on xy"""
    ws = [d.textlength(c, font=font) for c in s]; tot = sum(ws) + track * (len(s) - 1)
    x = xy[0] - tot / 2
    for c, w in zip(s, ws):
        d.text((x, xy[1]), c, font=font, fill=fill, anchor='lm'); x += w + track


def halo_text(d, xy, s, font, fill, anchor='lm', halo=(246, 240, 224)):
    d.text(xy, s, font=font, fill=fill, anchor=anchor, stroke_width=int(1.6 * SS), stroke_fill=halo)


def draw(ridx, zoom_u, final=0.0):
    cx, cy, hh = cam(zoom_u)
    x0, y0, x1, y1 = [v * SS for v in MAP]
    s = (y1 - y0) / (2 * hh)
    view = (cx - (x1 - x0) / 2 / s, cy - hh, cx + (x1 - x0) / 2 / s, cy + hh)
    im = Image.new('RGB', (W * SS, H * SS), PAPER)
    bm = basemap(view, int(x1 - x0), int(y1 - y0))
    im.paste(bm, (int(x0), int(y0)))
    d = ImageDraw.Draw(im)
    full = im.copy()
    ox = x0 - view[0] * s; oy = y0 + view[3] * s
    Pp = lambda a: np.column_stack([ox + s * a[:, 0], oy - s * a[:, 1]])
    kmpp = 1 / s / 1000 * SS                         # km per output pixel
    # roads (only while zoomed out enough for Natural Earth's roads to be honest)
    if kmpp > 0.25:
        for a in ROADS:
            q = [tuple(t) for t in Pp(a)]
            if len(q) > 1:
                d.line(q, fill=ROADE, width=int(2.6 * SS), joint='curve'); d.line(q, fill=ROADC, width=int(1.4 * SS), joint='curve')
    # divider walk
    r = RULERS[int(round(ridx))]; walk = WALK[float(r)]
    pad = r * 1000 * 1.5
    m = (walk[:, 0] > view[0] - pad) & (walk[:, 0] < view[2] + pad) & (walk[:, 1] > view[1] - pad) & (walk[:, 1] < view[3] + pad)
    if m.any():
        idx = np.flatnonzero(m); i0, i1 = max(idx[0] - 1, 0), min(idx[-1] + 2, len(walk))
        q = Pp(walk[i0:i1]); pts = [tuple(t) for t in q]
        d.line(pts, fill=(255, 255, 255), width=int(4.2 * SS), joint='curve')
        d.line(pts, fill=RED, width=int(2.0 * SS), joint='curve')
        seg_px = r * 1000 * s
        if seg_px > 7 * SS:
            rr = min(3.6, 1.6 + seg_px / (40 * SS)) * SS
            for x, y in pts: d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=(255, 255, 255), outline=RED, width=int(1.2 * SS))
    # labels
    zoomed = kmpp
    if zoomed > 0.5:
        for name, lo, la, _ in SEAS:
            X, Y = TO(lo, la); px, py = ox + s * X, oy - s * Y
            if x0 < px < x1 and y0 < py < y1: spaced(d, (px, py), name, F(FS % (400, 'italic'), 15), WATERTXT, 5 * SS)
        for name, lo, la in COUNTRIES:
            X, Y = TO(lo, la); px, py = ox + s * X, oy - s * Y
            if x0 < px < x1 and y0 < py < y1:
                spaced(d, (px, py), name, F(FS % (600, 'normal'), 17 if name == 'NORWAY' else 14), (96, 98, 88) if name == 'NORWAY' else (150, 150, 142), (9 if name == 'NORWAY' else 6) * SS)
    maxrank = 3 if zoomed > 1.0 else 6 if zoomed > 0.3 else 7
    for name, X, Y, rk in PLACES:
        if rk > maxrank: continue
        px, py = ox + s * X, oy - s * Y
        if not (x0 + 10 < px < x1 - 120 and y0 + 10 < py < y1 - 10): continue
        rr = (3.2 if rk <= 3 else 2.4) * SS
        d.ellipse((px - rr, py - rr, px + rr, py + rr), fill=INK, outline=(255, 255, 255), width=int(0.8 * SS))
        halo_text(d, (px + 6 * SS, py), name, F(FC % (500 if rk <= 3 else 400, 'normal'), 17 if rk <= 3 else 14), INK)
    if zoomed < 0.15:
        a = max(0, min(1, (0.15 - zoomed) / 0.08))
        for name, lo, la, kind in ZOOMLAB:
            X, Y = TO(lo, la); px, py = ox + s * X, oy - s * Y
            if not (x0 < px < x1 and y0 < py < y1): continue
            col = WATERTXT if kind == 'water' else INK
            col = tuple(int(PAPER[i] + (col[i] - PAPER[i]) * a) for i in range(3))
            fnt = F(FS % (400, 'italic'), 17) if kind == 'water' else F(FC % (500, 'normal'), 16)
            halo_text(d, (px, py), name, fnt, col, anchor='mm')
    # keep everything drawn on the map inside the frame
    mask = Image.new('L', im.size, 0); ImageDraw.Draw(mask).rectangle((x0, y0, x1, y1), fill=255)
    im = Image.composite(im, Image.new('RGB', im.size, PAPER), mask); d = ImageDraw.Draw(im)
    # header
    d.rectangle((0, 0, W * SS, 236 * SS), fill=PAPER)
    spaced(d, (W * SS / 2, 58 * SS), 'HOW LONG IS NORWAY’S COAST', F(FS % (600, 'normal'), 34), INK, 3 * SS)
    rl = f'{r:g} km' if r >= 1 else f'{int(r * 1000)} m'
    d.text((60 * SS, 112 * SS), 'RULER', font=F(FS % (500, 'normal'), 14), fill=SUBINK)
    d.text((60 * SS, 132 * SS), rl, font=F(FC % (500, 'normal'), 54), fill=INK)
    d.text((300 * SS, 112 * SS), 'MAINLAND COAST MEASURED', font=F(FS % (500, 'normal'), 14), fill=SUBINK)
    d.text((300 * SS, 132 * SS), f'{LEN[float(r)]:,.0f} km', font=F(FC % (500, 'normal'), 54), fill=RED)
    # Richardson plot
    px0, py0, pw, ph = 770 * SS, 104 * SS, 250 * SS, 100 * SS
    d.line((px0, py0 + ph, px0 + pw, py0 + ph), fill=(200, 198, 190), width=SS); d.line((px0, py0, px0, py0 + ph), fill=(200, 198, 190), width=SS)
    lo, hi = math.log10(min(LEN.values()) * 0.9), math.log10(max(LEN.values()) * 1.1)
    lx = lambda v: px0 + pw * (math.log10(RULERS[0]) - math.log10(v)) / (math.log10(RULERS[0]) - math.log10(RULERS[-1]))
    ly = lambda v: py0 + ph - ph * (math.log10(v) - lo) / (hi - lo)
    pts = [(lx(q), ly(LEN[float(q)])) for q in RULERS if q >= r]
    if len(pts) > 1: d.line(pts, fill=RED, width=int(1.8 * SS))
    for x, y in pts: d.ellipse((x - 3 * SS, y - 3 * SS, x + 3 * SS, y + 3 * SS), fill=(255, 255, 255), outline=RED, width=SS)
    d.text((px0, py0 + ph + 6 * SS), 'shorter ruler', font=F(FS % (400, 'normal'), 13), fill=SUBINK)
    d.text((px0 + pw, py0 + ph + 6 * SS), 'longer coast', font=F(FS % (400, 'normal'), 13), fill=SUBINK, anchor='ra')
    # thin frame round the map
    d.rectangle((x0, y0, x1, y1), outline=(206, 204, 196), width=SS)
    # scale bar
    nice = [500, 200, 100, 50, 20, 10, 5, 2, 1, 0.5, 0.2, 0.1, 0.05]
    sb = next(v for v in nice if v * 1000 * s <= 200 * SS); L = sb * 1000 * s
    bx, by = x1 - 24 * SS - L, y1 - 24 * SS
    d.rectangle((bx - 8 * SS, by - 30 * SS, bx + L + 8 * SS, by + 8 * SS), fill=PAPER)
    d.line((bx, by, bx + L, by), fill=INK, width=2 * SS)
    for t in (bx, bx + L): d.line((t, by - 5 * SS, t, by), fill=INK, width=2 * SS)
    d.text((bx + L / 2, by - 8 * SS), f'{sb:g} km' if sb >= 1 else f'{int(sb * 1000)} m', font=F(FS % (400, 'normal'), 14), fill=INK, anchor='mb')
    foot = 'Coast walked with dividers on the Global Shoreline Vector (Sayre et al. 2019). Relief: Copernicus DEM. Islands not included.'
    d.text((44 * SS, (H - 84) * SS), foot, font=F(FS % (400, 'normal'), 14), fill=SUBINK)
    d.text((44 * SS, (H - 58) * SS), '© Elias Omondi, 2026', font=F(FS % (400, 'normal'), 14), fill=SUBINK)
    if final > 0:
        a = min(1.0, final)
        ov = Image.new('RGBA', im.size, (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
        yc = 820 * SS
        od.rectangle((x0, yc, x1, y1), fill=PAPER + (int(238 * a),))
        im = Image.alpha_composite(im.convert('RGBA'), ov); d = ImageDraw.Draw(im)
        c = lambda col: tuple(int(PAPER[i] + (col[i] - PAPER[i]) * a) for i in range(3))
        d.text((80 * SS, yc + 40 * SS), '100,915 km', font=F(FC % (500, 'normal'), 66), fill=c(RED))
        body = ["Norway's official coastline since 2011, islands included. Kartverket's earlier",
                "figure was 83,281 km. The coast stayed where it was and the maps got finer.", "",
                "Borges wrote of a map as large as the empire it described. Only a map that",
                "size would give a coastline its final length."]
        for i, ln in enumerate(body):
            d.text((82 * SS, yc + (130 + i * 30) * SS), ln, font=F(FS % (400, 'normal'), 20), fill=c(INK))
        im = im.convert('RGB')
    return im.resize((W, H), Image.LANCZOS)


def timeline(fps=30):
    out = []; n = len(RULERS)
    for k in range(n):
        hold = 2.2 if k < n - 1 else 9.0
        for f in range(int(hold * fps)):
            fade = 0.0 if k < n - 1 else max(0.0, min(1.0, (f / fps - 2.0) / 1.2))
            zu = (k + min(1.0, f / (hold * fps))) / (n - 1) if k < n - 1 else 1.0
            zu = max(0.0, (zu - 0.25) / 0.75)
            out.append((k, zu, fade))
    return out


if __name__ == '__main__':
    if MODE == 'test':
        for k, zu in [(0, 0), (5, 0.45), (8, 0.8), (10, 1.0)]:
            draw(k, zu).save(f'{D}t_{k}.png')
        draw(10, 1.0, 1.0).save(f'{D}t_end.png')
        print(LEN)
    elif MODE == 'frames':
        from multiprocessing import Pool
        tl = timeline(); os.makedirs(D + 'frames', exist_ok=True)
        def work(i):
            k, zu, fa = tl[i]; p = f'{D}frames/f{i:05d}.jpg'
            if not os.path.exists(p): draw(k, zu, fa).save(p, quality=94)
            return i
        with Pool(2) as p: p.map(work, range(len(tl)), chunksize=4)
        print(len(tl), 'frames')
