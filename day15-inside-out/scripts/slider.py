"""Day 15 Inside out: slider video. Left of the handle shows the share of living plant carbon held in roots,
right of it the carbon in plants above ground. World sweep, then Africa. Usage: python3 slider.py [test|frames]"""
import sys, os, json, math, numpy as np
from scipy.ndimage import map_coordinates
from pyproj import Transformer
from PIL import Image, ImageDraw, ImageFont

R = '/home/claude/day15'; FD = '/home/claude/fonts/'
MODE = sys.argv[1] if len(sys.argv) > 1 else 'test'
PAPER = (246, 243, 236); INK = (36, 34, 31); SUB = (118, 112, 103); LANDBG = (229, 225, 216); COASTC = (150, 143, 131)
W = H = 1080; SS = 2
F = lambda n, z: ImageFont.truetype(FD + n, int(z * SS))
TITLE = 'What share of plant carbon is in the roots'

agb = np.load(f'{R}/agb.npy'); bgb = np.load(f'{R}/bgb.npy'); valid = np.load(f'{R}/valid.npy')
EEf = Transformer.from_crs(4326, '+proj=eqearth +datum=WGS84', always_xy=True)
EEi = Transformer.from_crs('+proj=eqearth +datum=WGS84', 4326, always_xy=True)
XM = abs(EEf.transform(179.999, 0)[0]); YN = EEf.transform(0, 84)[1]; YS = EEf.transform(0, -56)[1]
COAST = [np.array(a) for a in json.load(open(f'{R}/coast_ee.json'))]

def ramp(stops, v):
    t = np.array([s[0] for s in stops]); c = np.array([s[1] for s in stops], float)
    return np.stack([np.interp(v, t, c[:, i]) for i in range(3)], -1)
GREEN = [(0, LANDBG), (0.08, (214, 222, 186)), (0.3, (150, 185, 110)), (0.6, (62, 128, 70)), (1, (16, 66, 44))]
ROOT = [(0, LANDBG), (0.08, (232, 212, 178)), (0.3, (205, 156, 98)), (0.6, (150, 90, 48)), (1, (78, 42, 24))]

MAP = (30, 250, W - 30, H - 130)            # map area in output px
def layers(view):
    """view = (cx, cy, half-width) in Equal Earth metres -> (above_rgb, share_rgb, transform)"""
    cx, cy, hw = view
    x0, y0, x1, y1 = [v * SS for v in MAP]; w, h = x1 - x0, y1 - y0
    s = w / (2 * hw)
    xs = cx + (np.arange(w) + 0.5 - w / 2) / s; ys = cy - (np.arange(h) + 0.5 - h / 2) / s
    X, Y = np.meshgrid(xs, ys)
    inside = (Y <= YN) & (Y >= YS)
    lon, lat = EEi.transform(X, Y)
    ok = inside & np.isfinite(lon) & (np.abs(lon) <= 180)
    lon = np.where(ok, lon, 0); lat = np.where(ok, lat, 0)
    rr = (84 - lat) / 0.1 - 0.5; cc = (lon + 180) / 0.1 - 0.5
    a = map_coordinates(agb, [rr, cc], order=1, mode='nearest'); b = map_coordinates(bgb, [rr, cc], order=1, mode='nearest')
    v = map_coordinates(valid, [rr, cc], order=0, mode='nearest')
    land = ok & (v > 0.01)
    A = ramp(GREEN, np.clip(a / 150, 0, 1) ** 0.5)
    sh = np.where(a + b > 1.5, b / np.maximum(a + b, 1e-6), 0)
    S = ramp(ROOT, np.clip(sh, 0, 1) ** 1.6)
    above = np.empty((h, w, 3), np.uint8); above[:] = PAPER; above[land] = A[land].astype(np.uint8)
    share = np.empty((h, w, 3), np.uint8); share[:] = PAPER; share[land] = S[land].astype(np.uint8)
    T = lambda p: np.column_stack([x0 + w / 2 + (p[:, 0] - cx) * s, y0 + h / 2 - (p[:, 1] - cy) * s])
    return Image.fromarray(above), Image.fromarray(share), T

# views
WORLD = (0.0, (YN + YS) / 2, XM * 1.0)
_yN = EEf.transform(20, 37.5)[1]; _yS = EEf.transform(20, -35.5)[1]; _ax = EEf.transform(17, 0)[0]
_aspect = (MAP[2] - MAP[0]) / (MAP[3] - MAP[1])
AFRICA = (_ax, (_yN + _yS) / 2, (_yN - _yS) / 2 * _aspect * 1.03)
def lerp_view(a, b, u):
    e = u * u * (3 - 2 * u)
    hw = math.exp(math.log(a[2]) * (1 - e) + math.log(b[2]) * e)
    w = (math.log(a[2]) - math.log(hw)) / (math.log(a[2]) - math.log(b[2]))
    return (a[0] + (b[0] - a[0]) * w, a[1] + (b[1] - a[1]) * w, hw)

PL_WORLD = [('Amazon', -62, -4, 19), ('Congo Basin', 21.5, 0.5, 19), ('Borneo', 114, 1, 19), ('Kazakh steppe', 68, 49, 81),
            ('Mongolian steppe', 105, 47, 80), ('Australian outback', 135, -25, 81), ('Great Plains', -101, 40, 46), ('Kalahari', 22, -23, 71)]
PL_AFRICA = [('Sahel', 2, 14, 44), ('Ethiopian highlands', 39, 9, 39), ('Congo Basin', 21.5, 0.5, 19), ('Serengeti', 34.8, -2.5, 51),
             ('Kalahari', 22, -23, 71), ('Highveld', 28, -27, 55)]

_cache = {}
def frame(view, hx, places, key=None):
    """hx: handle position 0..1 across the map area (left of it = share)"""
    if key and key in _cache: above, share, T = _cache[key]
    else:
        above, share, T = layers(view)
        if key: _cache[key] = (above, share, T)
    x0, y0, x1, y1 = [v * SS for v in MAP]; w = x1 - x0
    im = Image.new('RGB', (W * SS, H * SS), PAPER)
    xs = int(round(w * hx))
    m = above.copy()
    if xs > 0: m.paste(share.crop((0, 0, xs, share.size[1])), (0, 0))
    im.paste(m, (x0, y0)); d = ImageDraw.Draw(im)
    lw = max(1, int(0.6 * SS))
    for c in COAST:
        q = T(c)
        if q[:, 0].max() < x0 or q[:, 0].min() > x1: continue
        d.line([tuple(p) for p in q], fill=COASTC, width=lw)
    # mask anything drawn outside the map area
    d.rectangle((0, 0, W * SS, y0 - 1), fill=PAPER); d.rectangle((0, y1, W * SS, H * SS), fill=PAPER)
    d.rectangle((0, 0, x0 - 1, H * SS), fill=PAPER); d.rectangle((x1, 0, W * SS, H * SS), fill=PAPER)
    # place labels on the share side
    fl = F('Barlow-Medium.ttf', 17)
    for name, lo, la, pct in places:
        x, y = T(np.array([EEf.transform(lo, la)]))[0]
        if x > x0 + xs - 4 * SS or not (x0 < x < x1 and y0 < y < y1): continue
        d.ellipse((x - 4 * SS, y - 4 * SS, x + 4 * SS, y + 4 * SS), fill=PAPER, outline=INK, width=int(1.4 * SS))
        lab = f'{name} {pct}%'; tw = d.textlength(lab, font=fl)
        tx = x + 9 * SS if (x + 9 * SS + tw < x1 and name not in ('Kazakh steppe',)) else x - 9 * SS - tw
        for dx, dy in [(-2, 0), (2, 0), (0, -2), (0, 2)]:
            d.text((tx + dx, y - 12 * SS + dy), lab, font=fl, fill=PAPER)
        d.text((tx, y - 12 * SS), lab, font=fl, fill=INK)
    # handle
    hxp = x0 + xs
    ty = max(y0, T(np.array([[0, YN]]))[0][1]); by = min(y1, T(np.array([[0, YS]]))[0][1]); cy = (ty + by) / 2
    d.line((hxp, ty - 8 * SS, hxp, by + 8 * SS), fill=INK, width=int(1.6 * SS))
    r = 17 * SS
    d.ellipse((hxp - r, cy - r, hxp + r, cy + r), fill=PAPER, outline=INK, width=int(1.6 * SS))
    for sgn in (-1, 1):
        d.polygon([(hxp + sgn * 4 * SS, cy - 6 * SS), (hxp + sgn * 11 * SS, cy), (hxp + sgn * 4 * SS, cy + 6 * SS)], fill=INK)
    # header and footer
    d.text((44 * SS, 44 * SS), TITLE, font=F('CG-SemiBold.ttf', 54), fill=INK)
    fs = F('Barlow-Medium.ttf', 20)
    d.text((46 * SS, 200 * SS), 'Share held in roots', font=fs, fill=INK)
    t2 = 'Carbon in plants above ground'; tw = d.textlength(t2, font=fs)
    d.text(((W - 46) * SS - tw, 200 * SS), t2, font=fs, fill=INK)
    fc = F('Barlow-Regular.ttf', 15)
    d.text((46 * SS, (H - 82) * SS), 'Living biomass carbon in 2010 from Spawn et al. 2020 (NASA ORNL DAAC). Root carbon is modelled from above-ground biomass.', font=fc, fill=SUB)
    d.text((46 * SS, (H - 58) * SS), '© Elias Omondi, 2026', font=fc, fill=SUB)
    return im.resize((W, H), Image.LANCZOS)

def ease(u): u = max(0.0, min(1.0, u)); return u * u * (3 - 2 * u)

def timeline(fps=30):
    out = []
    def seg(sec, fn):
        n = int(sec * fps)
        for i in range(n): out.append(fn(i / max(1, n - 1)))
    seg(1.5, lambda u: ('w', WORLD, 0.0, PL_WORLD))
    seg(8.0, lambda u: ('w', WORLD, ease(u), PL_WORLD))
    seg(2.0, lambda u: ('w', WORLD, 1.0, PL_WORLD))
    seg(2.0, lambda u: ('w', WORLD, 1.0 - ease(u), PL_WORLD))
    seg(2.5, lambda u: (None, lerp_view(WORLD, AFRICA, u), 0.0, []))
    seg(0.5, lambda u: ('a', AFRICA, 0.0, PL_AFRICA))
    seg(7.0, lambda u: ('a', AFRICA, ease(u), PL_AFRICA))
    seg(4.5, lambda u: ('a', AFRICA, 1.0, PL_AFRICA))
    return out

def render(i, tl):
    key, view, hx, pl = tl[i]
    return frame(view, hx, pl, key)

if __name__ == '__main__':
    tl = timeline()
    if MODE == 'test':
        picks = [0, 200, 400, 560, 760, len(tl) - 1]
        ims = [render(i, tl) for i in picks]
        g = Image.new('RGB', (1080 * 3, 1080 * 2))
        for k, im in enumerate(ims): g.paste(im, ((k % 3) * 1080, (k // 3) * 1080))
        g.resize((1620, 1080)).save(f'{R}/test_strip.png'); ims[2].save(f'{R}/test_world.png'); ims[-1].save(f'{R}/test_africa.png')
        print(len(tl), 'frames')
    else:
        os.makedirs(f'{R}/frames', exist_ok=True)
        for i in range(len(tl)):
            render(i, tl).save(f'{R}/frames/f{i:04d}.png')
            if i % 100 == 0: print(i, flush=True)
        print(len(tl), 'frames')
