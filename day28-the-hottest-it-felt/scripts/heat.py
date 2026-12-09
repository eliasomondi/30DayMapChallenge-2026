"""Day 28 Feeling: the hottest the air felt anywhere on land in 2024, heat index from ERA5-Land."""
import numpy as np, rasterio, geopandas as gpd
from PIL import Image, ImageDraw, ImageFont
from pyproj import Transformer
from scipy.ndimage import map_coordinates

F = '/home/claude/day10/fonts/'
T = ImageFont.truetype(F + 'CG-SemiBold.ttf', 92); B = ImageFont.truetype(F + 'Barlow-Regular.ttf', 31)
LB = ImageFont.truetype(F + 'Barlow-Medium.ttf', 27); LS = ImageFont.truetype(F + 'Barlow-Regular.ttf', 23); C = ImageFont.truetype(F + 'Barlow-Regular.ttf', 22)
BIG = ImageFont.truetype(F + 'CG-SemiBold.ttf', 60)
PAPER = (246, 242, 235); INK = (36, 30, 28); SUB = (112, 102, 96)
r = rasterio.open('raw/d28.tif')   # from heat_index_era5land.js; a = r.read().astype(np.float32); hi = a[0] / 10; valid = a[0] != 0
# NOAA heat index bands, in degrees C
BANDS = [(-99, 27, (214, 220, 222), 'Below 27 °C, no heat stress'), (27, 32, (247, 222, 160), 'Caution, 27 to 32 °C'),
         (32, 41, (240, 168, 92), 'Extreme caution, 32 to 41 °C'), (41, 54, (206, 84, 52), 'Danger, 41 to 54 °C'), (54, 99, (110, 20, 30), 'Extreme danger, above 54 °C')]
W, H = 3000, 1700
fw = Transformer.from_crs('EPSG:4326', '+proj=eqearth +datum=WGS84', always_xy=True)
inv = Transformer.from_crs('+proj=eqearth +datum=WGS84', 'EPSG:4326', always_xy=True)
xm = fw.transform(180, 0)[0]; yt = fw.transform(0, 84)[1]; yb = fw.transform(0, -56)[1]
MX, MY, MW, MH = 60, 260, 2880, 1260
s = min(MW / (2 * xm), MH / (yt - yb)); ox = MX + (MW - 2 * xm * s) / 2; oy = MY + (MH - (yt - yb) * s) / 2
yy, xx = np.mgrid[0:H, 0:W]
lon, lat = inv.transform(-xm + (xx - ox) / s, yt - (yy - oy) / s)
rr = (84 - lat) / 0.25 - 0.5; cc = (lon + 180) / 0.25 - 0.5
ok = np.isfinite(lon) & (np.abs(lon) <= 180) & (lat > -56) & (lat < 84)
ri = np.clip(np.nan_to_num(rr + 0.5).astype(int), 0, hi.shape[0] - 1); ci = np.clip(np.nan_to_num(cc + 0.5).astype(int), 0, hi.shape[1] - 1)
v = np.where(ok, hi[ri, ci], np.nan); m = ok & valid[ri, ci]
img = np.full((H, W, 3), PAPER, np.uint8)
for lo, up, col, _ in BANDS:
    k = m & (v >= lo) & (v < up); img[k] = col
im = Image.fromarray(img); d = ImageDraw.Draw(im)
def P(lo_, la_):
    x, y = fw.transform(lo_, la_); return ox + (x + xm) * s, oy + (yt - y) * s
d.text((70, 60), 'The hottest it felt in 2024', font=T, fill=INK)
# key
kx, ky = 110, 1240
for i, (_, _, col, nm) in enumerate(BANDS):
    y = ky + i * 40; d.rectangle([kx, y, kx + 28, y + 28], fill=col); d.text((kx + 42, y - 1), nm, font=LS, fill=INK)
i = np.unravel_index(np.argmax(np.where(valid, hi, -99)), hi.shape); hla = 84 - 0.25 * (i[0] + 0.5); hlo = -180 + 0.25 * (i[1] + 0.5)
def cell(la_, lo_): return hi[int((84 - la_) / 0.25), int((lo_ + 180) / 0.25)]
def call(lo_, la_, dx, dy, name, anc='la'):
    x, y = P(lo_, la_); tx_, ty_ = x + dx, y + dy
    d.line([x, y, tx_, ty_], fill=INK, width=2); d.ellipse([x - 6, y - 6, x + 6, y + 6], outline=INK, width=3)
    d.text((tx_, ty_ - 16), name, font=LB, fill=INK, anchor=anc + 'm' if False else ('rm' if anc == 'r' else 'lm'), stroke_width=4, stroke_fill=PAPER)
    d.text((tx_, ty_ + 16), f'felt like {cell(la_, lo_):.0f} °C', font=LS, fill=SUB, anchor='rm' if anc == 'r' else 'lm', stroke_width=4, stroke_fill=PAPER)
x, y = P(hlo, hla)
d.text((x + 170, y - 300), f'{hi[i]:.0f} °C', font=BIG, fill=INK, stroke_width=5, stroke_fill=PAPER)
d.text((x + 172, y - 228), 'the highest on Earth, on the Gulf coast', font=LS, fill=SUB, stroke_width=4, stroke_fill=PAPER)
d.text((x + 172, y - 198), 'of the United Arab Emirates', font=LS, fill=SUB, stroke_width=4, stroke_fill=PAPER)
d.line([x, y, x + 165, y - 240], fill=INK, width=2); d.ellipse([x - 6, y - 6, x + 6, y + 6], outline=INK, width=3)
call(68.4, 28.3, 140, 90, 'Jacobabad, Pakistan')
call(88.4, 22.6, 120, 140, 'Kolkata, India')
call(3.4, 6.5, -120, 120, 'Lagos, Nigeria', 'r')
call(36.8, -1.3, -110, 160, 'Nairobi, Kenya', 'r')
d.text((70, H - 100), 'ERA5-Land daily data for 2024, ECMWF Copernicus, at about 25 km. Heat index (NOAA Rothfusz formula) from each day\'s highest temperature and its mean dew point, so peaks are approximate.', font=C, fill=SUB)
d.text((70, H - 62), '© Elias Omondi, 2026', font=C, fill=SUB)
im.save('out/day28_the_hottest_it_felt.png'); print('ok', hi[i], hla, hlo)
