"""Turn the Earth Engine HYCOM exports into the page's data files.
cur_MM.png : 1440x720, R=u, G=v (code-128, 0.015 m/s per unit), B=water mask
ocean.jpg  : Web Mercator background with the mean current speed as a soft glow"""
import sys, numpy as np, rasterio
from PIL import Image
STEP = 0.015
src = rasterio.open(sys.argv[1]); a0 = src.read()  # 25 bands int16, mm/s
print(a0.shape, src.transform)
r0 = int(round((90 - src.transform.f) / 0.25))
a = np.full((25, 720, 1440), -32768, np.int16); a[24] = 0
a[:, r0:r0 + a0.shape[1]] = a0
water = a[24] > 500
for m in range(12):
    u = a[2 * m].astype(np.float32); v = a[2 * m + 1].astype(np.float32)
    land = (u == -32768) | (v == -32768) | ~water
    u[land] = 0; v[land] = 0
    cu = np.clip(np.round(u / 1000 / STEP), -127, 127) + 128
    cv = np.clip(np.round(v / 1000 / STEP), -127, 127) + 128
    rgba = np.dstack([cu, cv, np.where(land, 0, 255), np.full_like(cu, 255)]).astype(np.uint8)
    Image.fromarray(rgba, 'RGBA').save(f'web/data/cur_{m+1:02d}.png', optimize=True)
    sp = np.hypot(u, v) / 1000
    print(m + 1, 'max', sp.max().round(2), 'p99', np.percentile(sp[~land], 99).round(2))

ss = rasterio.open(sys.argv[2]); s = ss.read(1).astype(np.float32) / 250; top = ss.transform.f  # m/s, 0.08 deg
N = 4096
y = np.arange(N) + 0.5
merc = np.pi * (1 - 2 * y / N)
lat = np.degrees(np.arctan(np.sinh(merc)))
rows = np.clip(((top - lat) / 0.08).astype(int), 0, s.shape[0] - 1)
outside = (lat > top) | (lat < top - 0.08 * s.shape[0])
cols = np.clip(((np.arange(N) + 0.5) / N * 360 / 0.08).astype(int), 0, s.shape[1] - 1)
sm = s[rows][:, cols]; sm[outside] = 0
from scipy.ndimage import gaussian_filter
t = np.clip((sm - 0.04) / 0.9, 0, 1) ** 0.85
halo = gaussian_filter(t, 3)
base = np.array([6, 16, 28.]); glow = np.array([40, 150, 170.]); core = np.array([170, 235, 235.])
img = base + (glow - base) * np.clip(0.75 * t + 0.6 * halo, 0, 1)[..., None]
img = img + (core - img) * (np.clip((sm - 0.5) / 0.9, 0, 1) ** 1.3 * 0.6)[..., None]
Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).save('web/data/ocean.jpg', quality=86, optimize=True, progressive=True)
print('ok')
