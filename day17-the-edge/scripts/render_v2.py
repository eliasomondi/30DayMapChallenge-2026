"""Day 17: the Uru-Eu-Wau-Wau forest edge, Rondonia, from straight above in dark mode.
Canopy height lit by a low sun with cast shadows: tall forest glows, cleared land stays black.
Usage: python3 render.py [preview40]"""
import os, sys, numpy as np, rasterio
from rasterio.windows import from_bounds
from PIL import Image, ImageDraw, ImageFont, ImageFilter

D = os.path.dirname(os.path.abspath(__file__))
X0, Y0, W, H = 479400, 8797100, 32000, 40000

if len(sys.argv) > 1 and sys.argv[1] == 'preview40':
    s = rasterio.open(f'{D}/uru40.tif')
    A = s.read(1, window=from_bounds(X0, Y0, X0 + W, Y0 + H, s.transform)).astype(np.float32); CELL = 40.0
else:
    t = lambda n: rasterio.open(f'{D}/u{n}.tif').read(1).astype(np.float32)[:2000, :1600]
    A = np.vstack([np.hstack([t('01'), t('11')]), np.hstack([t('00'), t('10')])]); CELL = 10.0

AZ, ALT = np.radians(315), np.radians(30)
gy, gx = np.gradient(A, CELL)
slope = np.arctan(np.hypot(gx, gy)); aspect = np.arctan2(-gx, gy)
shade = np.clip(np.sin(ALT) * np.cos(slope) + np.cos(ALT) * np.sin(slope) * np.cos(AZ - aspect), 0, 1)
dx, dy = np.sin(AZ), -np.cos(AZ); tanA = np.tan(ALT); lit = np.ones_like(A, bool)
for k in range(1, int(50 / tanA / CELL) + 2):
    sx, sy = int(round(dx * k)), int(round(dy * k))
    lit &= ~(np.roll(np.roll(A, -sy, 0), -sx, 1) > A + k * CELL * tanA)

from scipy.ndimage import median_filter
Am = median_filter(A, size=7)
u = np.clip((Am - 5) / 8.0, 0, 1); hgt = u * u * (3 - 2 * u)
forest = (0.02 + 0.07 * shade ** 2.0) * np.where(lit, 1.0, 0.6)
rng = np.random.default_rng(7); ground = 0.44 + 0.03 * rng.standard_normal(A.shape)
light = (1 - hgt) * ground + hgt * forest
light = np.clip(light, 0, 1)

OW, OH = 2160, 2700
img = Image.fromarray((light * 255).astype(np.uint8)).resize((OW, OH), Image.LANCZOS)
img = img.filter(ImageFilter.UnsharpMask(radius=1.5, percent=60, threshold=2)).convert('RGB')
d = ImageDraw.Draw(img); FD = '/home/claude/fonts/'
ft = ImageFont.truetype(FD + 'CG.ttf', 150); ft.set_variation_by_name('Medium')
fc = ImageFont.truetype(FD + 'Barlow-Regular.ttf', 30)
TITLE = os.environ.get('TITLE', 'Edge')
d.text((110, 90), TITLE, font=ft, fill=(245, 245, 240))
d.text((110, OH - 100), '© Elias Omondi, 2026', font=fc, fill=(200, 200, 195))
img.save(f'{D}/day17_edge_v2.png')
img.resize((OW // 2, OH // 2), Image.LANCZOS).save(f'{D}/preview.jpg', quality=90)
print(A.shape, CELL)
