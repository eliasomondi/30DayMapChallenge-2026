"""Day 15 Inside out: above- and below-ground living biomass carbon (Spawn et al. 2020).
Builds Equal Earth rasters for both layers (shared grid) and the flipped poster preview.
Usage: python3 render.py TIF"""
import sys, json, numpy as np, rasterio, geopandas as gpd, shapely
from pyproj import Transformer
from PIL import Image, ImageDraw, ImageFont, ImageFilter

R = '/home/claude/day15'
FD = '/home/claude/day10/fonts/'
PAPER = (246, 243, 236); INK = (40, 38, 34); SUB = (120, 114, 104); LANDBG = (232, 227, 216); COASTC = (190, 182, 168)

with rasterio.open(sys.argv[1]) as s:
    agb, bgb, valid = [s.read(i).astype(np.float32) for i in (1, 2, 3)]
agb /= 10; bgb /= 10; valid /= 100
nod = valid <= 0.01
np.save(f'{R}/agb.npy', agb); np.save(f'{R}/bgb.npy', bgb); np.save(f'{R}/valid.npy', valid)

# Equal Earth projection grid
EE = Transformer.from_crs(4326, '+proj=eqearth +datum=WGS84', always_xy=True)
EEi = Transformer.from_crs('+proj=eqearth +datum=WGS84', 4326, always_xy=True)
XM = abs(EE.transform(179.999, 0)[0]); YN = EE.transform(0, 84)[1]; YS = EE.transform(0, -56)[1]

def grid(wpx):
    hpx = int(round(wpx * (YN - YS) / (2 * XM)))
    xs = np.linspace(-XM, XM, wpx); ys = np.linspace(YN, YS, hpx)
    X, Y = np.meshgrid(xs, ys)
    lon, lat = EEi.transform(X, Y)
    ok = np.isfinite(lon) & (np.abs(lon) <= 180)
    col = np.clip(((lon + 180) / 0.1).astype(int), 0, 3599); row = np.clip(((84 - lat) / 0.1).astype(int), 0, 1399)
    return ok, row, col, hpx

def ramp(stops, v):
    """stops: list of (t, (r,g,b)); v in [0,1]"""
    t = np.array([s[0] for s in stops]); c = np.array([s[1] for s in stops], float)
    return np.stack([np.interp(v, t, c[:, i]) for i in range(3)], -1)

GREEN = [(0, LANDBG), (0.08, (214, 222, 186)), (0.3, (150, 185, 110)), (0.6, (62, 128, 70)), (1, (16, 66, 44))]
ROOT = [(0, LANDBG), (0.08, (232, 212, 178)), (0.3, (205, 156, 98)), (0.6, (150, 90, 48)), (1, (78, 42, 24))]

def colour(field, vmax, stops, ok, row, col, gamma=0.5):
    v = field[row, col]; land = ok & ~nod[row, col]
    t = np.clip(v / vmax, 0, 1) ** gamma
    rgb = ramp(stops, t)
    img = np.empty(rgb.shape, np.uint8); img[:] = PAPER
    img[land] = rgb[land].astype(np.uint8)
    return img, land

if __name__ == '__main__':
    W = 2160
    ok, row, col, hpx = grid(W)
    a_img, land = colour(agb, 150, GREEN, ok, row, col)
    b_img, _ = colour(bgb, 40, ROOT, ok, row, col)
    Image.fromarray(a_img).save(f'{R}/above_ee.png'); Image.fromarray(b_img).save(f'{R}/below_ee.png')
    sh = bgb / np.maximum(agb + bgb, 1e-6)
    s_img, _ = colour(np.where(agb + bgb > 1.5, sh, 0), 1.0, ROOT, ok, row, col, gamma=1.6)
    Image.fromarray(s_img).save(f'{R}/share_ee.png')
    tot_a = float((agb * np.cos(np.radians(84 - (np.arange(1400) + 0.5) * 0.1))[:, None]).sum())
    tot_b = float((bgb * np.cos(np.radians(84 - (np.arange(1400) + 0.5) * 0.1))[:, None]).sum())
    print('global below share', round(tot_b / (tot_a + tot_b), 3), 'hpx', hpx)
