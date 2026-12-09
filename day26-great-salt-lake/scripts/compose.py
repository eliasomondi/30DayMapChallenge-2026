"""Day 26 Water: Great Salt Lake inside the ghost of Lake Bonneville.
Relief: SRTM 30 m elevation averaged to 120 m, ray-traced in Blender (true vertical scale, sun from the north-west).
Lake: Sentinel-2 L2A, 27 August 2024, true colour. Bonneville outline: UGRC Historic Lake Bonneville (2007)."""
import os, numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter, zoom, binary_dilation, binary_erosion

HERE = os.path.dirname(os.path.abspath(__file__)); F = '/home/claude/fonts/'
OW, OH = 2400, 3000
import glob
RP = os.path.join(HERE, os.environ.get('RELIEF', 'relief_full.png'))
strips = sorted(glob.glob(RP.replace('.png', '_s*.png')), key=lambda p: int(p.rsplit('_s', 1)[1][:-4]))
rel = (np.vstack([np.array(Image.open(p)).astype(np.float32) for p in strips]) if strips
       else np.array(Image.open(RP)).astype(np.float32))
rel = np.array(Image.fromarray(rel).resize((OW, OH), Image.LANCZOS))
lo, hi = np.percentile(rel, 0.5), np.percentile(rel, 99.7)
s = np.clip((rel - lo) / (hi - lo), 0, 1)
flat = np.median(s)
def up(a, order=1):
    return np.array(Image.fromarray(a.astype(np.float32)).resize((OW, OH), Image.BILINEAR if order else Image.NEAREST))

# --- land: warm taupe, shading carries the relief ---
LO = np.array([150, 133, 112], np.float32) / 255
HI = np.array([240, 233, 220], np.float32) / 255
k = float(os.environ.get('CONTRAST', 1.25))
sv = np.clip(0.5 + (s - flat) * k + (flat - 0.5) * 0.4, 0, 1)
land = LO + (HI - LO) * sv[..., None]

# --- ghost of Lake Bonneville: a pale cool wash over the old lake floor and a fine shoreline ---
bon = np.load(os.path.join(HERE, 'bonneville120.npy')).astype(np.float32)
bonu = np.clip(up(bon), 0, 1)
bon_soft = gaussian_filter(bonu, 1.0)
WASH = np.array([float(v) for v in os.environ.get('WASH_COL', '160,190,204').split(',')], np.float32) / 255
wa = float(os.environ.get('WASH', 0.40))
ghost = WASH * (0.62 + 0.62 * sv[..., None])          # the wash keeps the relief beneath it
img = land * (1 - wa * bon_soft[..., None]) + ghost * (wa * bon_soft[..., None])
edge = np.clip(np.abs(gaussian_filter(bonu, 0.9) - 0.5) < 0.22, 0, 1).astype(np.float32)
edge = gaussian_filter(edge, 0.6)
LINE = np.array([float(v) for v in os.environ.get('LINE_COL', '70,98,112').split(',')], np.float32) / 255
la = float(os.environ.get('LINE_A', 0.75))
img = img * (1 - la * edge[..., None]) + LINE * la * edge[..., None]

# --- Great Salt Lake, true colour from Sentinel-2 ---
lake = np.load(os.path.join(HERE, 'lake120.npy'))
wf = lake[3]
rgb = np.stack([lake[0], lake[1], lake[2]], -1) / np.maximum(wf, 1e-3)[..., None]
# shoreline cells mix water with salt crust: take their colour from the nearest fully-water cell
from scipy.ndimage import distance_transform_edt
pure = wf > 0.97
_, (iy, ix) = distance_transform_edt(~pure, return_indices=True)
rgb = rgb[iy, ix]
rgb = np.clip(rgb / (2500 / 12), 0, 1) ** (1 / 1.5)
lum = rgb.mean(-1, keepdims=True); rgb = np.clip(lum + (rgb - lum) * 1.15, 0, 1)
rgbu = np.stack([up(rgb[..., c]) for c in range(3)], -1)
wa_u = np.clip(up((wf > 0.5).astype(np.float32)), 0, 1)
wa_u = gaussian_filter(wa_u, 0.6)
img = img * (1 - wa_u[..., None]) + rgbu * wa_u[..., None]
# a faint inner shadow along the shore so the lake sits into the land
sh = np.clip(gaussian_filter(wa_u, 3) - wa_u, 0, 1)
img = img * (1 - 0.25 * sh[..., None])

# soft paper bands behind the title and footer
PAPER = np.array([243, 240, 234], np.float32) / 255
yy = np.arange(OH)[:, None]
band = np.clip(1 - (yy - 60) / 260, 0, 1) ** 1.6 * 0.80 + np.clip((yy - (OH - 300)) / 200, 0, 1) ** 1.4 * 0.85
img = img * (1 - band[..., None]) + PAPER * band[..., None]
im = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8))
d = ImageDraw.Draw(im)
ink = (38, 34, 30); grey = (70, 64, 58)
TITLE = os.environ.get('TITLE', 'Great Salt Lake and Lake Bonneville')
d.text((110, 110), TITLE, font=ImageFont.truetype(F + 'fraunces-400.ttf', 96), fill=ink)
if os.environ.get('LABELS', '1') == '1':
    lf = ImageFont.truetype(F + 'fraunces-400-italic.ttf', int(os.environ.get('LSIZE', 40)))
    import json
    for x, y, t, c, anchor in json.loads(os.environ.get('LAB', '[[1180,800,"Great Salt Lake",[38,34,30],"rs"],[1180,845,"today",[38,34,30],"rs"],[760,1330,"Lake Bonneville",[52,80,96],"ls"],[760,1375,"at its highest shoreline",[52,80,96],"ls"]]')):
        d.text((x, y), t, font=lf, fill=tuple(c), anchor=anchor)
ff = ImageFont.truetype(F + 'Barlow-Regular.ttf', 28)
# minimal scale bar and north arrow, bottom right. Grid is 480 km across 2400 px: 5 px per km
if os.environ.get('SCALE', '1') == '1':
    sc = (60, 56, 50)
    x1, yb = OW - 120, OH - 230
    x0 = x1 - 100 * OW / 480                      # 100 km
    d.line([(x0, yb), (x1, yb)], fill=sc, width=3)
    for xt in (x0, x0 + (x1 - x0) / 2, x1):
        d.line([(xt, yb - 10), (xt, yb)], fill=sc, width=3)
    sf = ImageFont.truetype(F + 'Barlow-Regular.ttf', 28)
    d.text((x0, yb + 14), '0', font=sf, fill=sc, anchor='mt')
    d.text((x0 + (x1 - x0) / 2, yb + 14), '50', font=sf, fill=sc, anchor='mt')
    d.text((x1, yb + 14), '100 km', font=sf, fill=sc, anchor='mt')
    # north arrow: a slim half-filled needle with an N above it
    ax, ay = x1, yb - 150
    d.polygon([(ax, ay - 46), (ax - 14, ay + 26), (ax, ay + 12)], fill=sc)
    d.polygon([(ax, ay - 46), (ax + 14, ay + 26), (ax, ay + 12)], outline=sc, fill=None, width=2)
    d.text((ax, ay - 58), 'N', font=ImageFont.truetype(F + 'fraunces-400.ttf', 34), fill=sc, anchor='ms')
foot = os.environ.get('FOOT', 'Relief: SRTM elevation (NASA, USGS), rendered in Blender at true scale. Lake: Sentinel-2, 27 August 2024 (Copernicus, ESA). Lake Bonneville shoreline: Utah Geospatial Resource Center.')
d.text((110, OH - 150), foot, font=ff, fill=grey)
d.text((110, OH - 105), '© Elias Omondi, 2026', font=ff, fill=grey)
out = os.environ.get('OUT', 'day26_great_salt_lake_bonneville.png')
im.save(os.path.join(HERE, out))
im.resize((800, 1000), Image.LANCZOS).save(os.path.join(HERE, 'preview_' + out))
