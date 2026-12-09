"""Day 24 Network: elephant paths, Kruger National Park.
GPS fixes from 14 elephant herds, 2007 to 2009 (Slotow, Thaker & Vanak 2019, Movebank, CC0)."""
import numpy as np, os, json
from scipy.ndimage import gaussian_filter
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
F = '/home/claude/fonts/'
W, H = 4000, 5000
tr = np.load(os.path.join(HERE, 'tr.npy'), allow_pickle=True).item()

LAT0 = -24.68
KX = np.cos(np.radians(LAT0))
lon0, lon1, lat0, lat1 = 31.03, 32.04, -25.42, -23.94
# fit extent into a box, centred
bx0, by0, bx1, by1 = 200, 330, W - 200, H - 250
sx = (bx1 - bx0) / ((lon1 - lon0) * KX)
sy = (by1 - by0) / (lat1 - lat0)
S = min(sx, sy)
ox = (bx0 + bx1) / 2 - S * KX * (lon0 + lon1) / 2
oy = (by0 + by1) / 2 + S * (lat0 + lat1) / 2
def P(lon, lat):
    return ox + S * KX * np.asarray(lon), oy - S * np.asarray(lat)

def splat(segs, w=None, step=0.6):
    """Accumulate line segments into a float grid by dense sampling."""
    g = np.zeros((H, W), np.float32)
    for x0, y0, x1, y1 in segs:
        L = np.hypot(x1 - x0, y1 - y0)
        n = np.maximum(1, np.ceil(L / step).astype(int))
        # vectorised: build all sample points
        idx = np.repeat(np.arange(len(n)), n)
        t = (np.arange(n.sum()) - np.repeat(np.cumsum(n) - n, n) + 0.5) / np.repeat(n, n)
        xs = x0[idx] + (x1 - x0)[idx] * t
        ys = y0[idx] + (y1 - y0)[idx] * t
        wt = np.repeat(step / np.maximum(L, step) * np.minimum(L, step) / step, n) if False else np.full(len(xs), 1.0, np.float32)
        # bilinear splat
        xi = np.floor(xs).astype(int); yi = np.floor(ys).astype(int)
        fx = xs - xi; fy = ys - yi
        for dx, dy, ww in ((0, 0, (1 - fx) * (1 - fy)), (1, 0, fx * (1 - fy)), (0, 1, (1 - fx) * fy), (1, 1, fx * fy)):
            X = xi + dx; Y = yi + dy
            ok = (X >= 0) & (X < W) & (Y >= 0) & (Y < H)
            np.add.at(g, (Y[ok], X[ok]), (ww * wt)[ok].astype(np.float32))
    return g * step

segs = []
GAP_KM = float(os.environ.get('GAP_KM', 2.5))
for k, a in tr.items():
    st = np.hypot(np.diff(a[:, 0]) * 101.2, np.diff(a[:, 1]) * 110.8)
    keep = st < GAP_KM
    x, y = P(a[:, 0], a[:, 1])
    segs.append((x[:-1][keep], y[:-1][keep], x[1:][keep], y[1:][keep]))
g = splat(segs)
np.save(os.path.join(HERE, 'ele_density.npy'), g)
