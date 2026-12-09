"""Day 25 Is this a map?: Mount Kenya's contours cut out as a log, so the mountain reads as tree rings."""
import numpy as np, rasterio, rasterio.windows, geopandas as gpd
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy.ndimage import gaussian_filter, zoom, map_coordinates

F = '/home/claude/day10/fonts/'
T = ImageFont.truetype(F + 'CG-SemiBold.ttf', 104); B = ImageFont.truetype(F + 'Barlow-Regular.ttf', 34)
LB = ImageFont.truetype(F + 'Barlow-Medium.ttf', 30); LS = ImageFont.truetype(F + 'Barlow-Regular.ttf', 26); C = ImageFont.truetype(F + 'Barlow-Regular.ttf', 25)
PAPER = np.array([244, 239, 229.]); INK = (40, 32, 26); SUB = (112, 100, 88)

PK = (37.3086, -0.1521)          # Batian, the summit
R_KM = 26.0                       # radius of the slice
STEP = 50.0                       # metres of height per ring
W, H = 2400, 3000
CX, CY, RPX = 1200, 1560, 1020   # where the slice sits and its radius in pixels

r = rasterio.open('/home/claude/day5/data/dem.vrt')
pad = R_KM / 111.0 * 1.15
win = rasterio.windows.from_bounds(PK[0] - pad, PK[1] - pad, PK[0] + pad, PK[1] + pad, r.transform)
z = r.read(1, window=win).astype(np.float32); tr = r.window_transform(win)
z = gaussian_filter(z, 1.2)
print('dem max', z.max())

# sample the DEM on the output pixel grid: x east, y north, in km from the summit
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
ekm = (xx - CX) / RPX * R_KM; nkm = (CY - yy) / RPX * R_KM
lon = PK[0] + ekm / (111.32 * np.cos(np.radians(PK[1]))); lat = PK[1] + nkm / 110.57
col_ = (lon - tr.c) / tr.a - 0.5; row_ = (lat - tr.f) / tr.e - 0.5
Z = map_coordinates(z, [row_, col_], order=3, mode='nearest').astype(np.float32)
rad = np.hypot(xx - CX, yy - CY)

# bark: a ragged edge just outside the slice
rng = np.random.default_rng(11)
ang = np.arctan2(yy - CY, xx - CX)
wob = np.zeros_like(rad)
for k, a in ((7, 6), (13, 4), (29, 2.5), (61, 1.5)):
    wob += a * np.sin(k * ang + rng.uniform(0, 6.28))
inside = rad < RPX + wob * 0.6
bark = (rad >= RPX + wob * 0.6) & (rad < RPX + 34 + wob * 2.2)

# rings: bands of 50 m, light earlywood and darker latewood, with a crisp ring line
band = Z / STEP; fr = band - np.floor(band)
gy, gx = np.gradient(Z); g = np.hypot(gx, gy) + 1e-3
dist = np.minimum(fr, 1 - fr) * STEP / g                      # pixels to the nearest ring line
line = np.clip(1.4 - dist / 1.3, 0, 1)
late = np.clip((fr - 0.55) / 0.45, 0, 1) ** 1.6               # each band darkens toward its outer edge, as latewood does
grain = gaussian_filter(rng.standard_normal((H, W)).astype(np.float32), 0.7) * 0.035 + gaussian_filter(rng.standard_normal((H, W)).astype(np.float32), 18) * 0.25
early = np.array([226, 190, 146.]); latew = np.array([186, 132, 86.]); ringc = np.array([118, 74, 44.])
wood = early * (1 - late[..., None] * 0.6) + latew * (late[..., None] * 0.6)
# heartwood: the top of the mountain, above the forest, a touch darker as a real heart is
heart = np.clip((Z - 3300) / 900, 0, 1)[..., None] * 0.22
wood = wood * (1 - heart) + np.array([168, 108, 66.]) * heart
wood = wood * (1 + grain[..., None])
wood = wood * (1 - line[..., None] * 0.75) + ringc * line[..., None] * 0.75
img = np.broadcast_to(PAPER, (H, W, 3)).copy()
img[inside] = wood[inside]
bk = np.array([74, 52, 38.]) * (1 + gaussian_filter(rng.standard_normal((H, W)).astype(np.float32), 1.5)[..., None] * 0.25)
img[bark] = bk[bark]
# a soft shadow under the slice
sh = gaussian_filter(((rad < RPX + 34) & ~inside & ~bark).astype(np.float32), 0) * 0
im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
shadow = Image.new('L', (W, H), 0); ImageDraw.Draw(shadow).ellipse([CX - RPX - 30, CY - RPX - 10, CX + RPX + 50, CY + RPX + 60], fill=70)
shadow = shadow.filter(ImageFilter.GaussianBlur(40))
base = Image.new('RGB', (W, H), tuple(PAPER.astype(int))); base.paste((150, 135, 115), mask=shadow)
mask = Image.fromarray(((inside | bark) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8))
base.paste(im, mask=mask); im = base
d = ImageDraw.Draw(im)
nrings = int(np.floor(Z[inside].max() / STEP) - np.floor(Z[inside].min() / STEP))
d.text((110, 90), 'Mount Kenya, cut like a tree', font=T, fill=INK)
d.text((114, 222), f'Its contour lines drawn as rings, one for every {STEP:.0f} m of height. {nrings} rings from the foothills to the peaks.', font=B, fill=SUB)

def label(px, py, tx, ty, a, b, anc='la'):
    d.line([px, py, tx, ty], fill=INK, width=3); d.ellipse([px - 7, py - 7, px + 7, py + 7], outline=INK, width=3)
    d.text((tx, ty - 34), a, font=LB, fill=INK, anchor=anc); d.text((tx, ty + 2), b, font=LS, fill=SUB, anchor=anc)
def to_px(lo, la):
    return CX + (lo - PK[0]) * 111.32 * np.cos(np.radians(PK[1])) / R_KM * RPX, CY - (la - PK[1]) * 110.57 / R_KM * RPX
x, y = to_px(*PK); label(x, y, 2050, 560, 'Batian, 5,199 m', 'the summit is the pith', 'ra')
edge_h = int(np.round(np.median(Z[(rad > RPX - 8) & (rad < RPX - 2)]) / 10) * 10)
label(CX - RPX * 0.72, CY + RPX * 0.69, 260, CY + RPX + 150, f'About {edge_h:,} m', f'the outer rings, {R_KM:.0f} km from the peak')
d.text((110, H - 104), 'Elevation from the Copernicus 90 m terrain model, ESA, lightly smoothed. Rings are 50 m contours. The summit height is the surveyed one; the 90 m grid tops out lower.', font=C, fill=SUB)
d.text((110, H - 64), '© Elias Omondi, 2026', font=C, fill=SUB)
im.save('/home/claude/day25/out/day25_mount_kenya_cut_like_a_tree.png'); print('ok', nrings, edge_h)
