"""Tree City: a city drawn only with the trees OpenStreetMap volunteers have mapped, one point each."""
import sys, numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter

name, title_city = sys.argv[1], sys.argv[2]
P = np.load(f'/home/claude/day21/raw/{name}.npy'); lat, lon = P[:, 0], P[:, 1]
N = len(lat)
F = '/home/claude/day10/fonts/'
W, H = 2400, 2400
T = ImageFont.truetype(F + 'CG-SemiBold.ttf', 120); CITY = ImageFont.truetype(F + 'CG-Medium.ttf', 64)
B = ImageFont.truetype(F + 'Barlow-Regular.ttf', 34); C = ImageFont.truetype(F + 'Barlow-Regular.ttf', 26)
BG = np.array([10, 13, 11.]); INK = (232, 236, 226); SUB = (150, 160, 150)

# local metres, then fit inside the frame below the title
la0 = np.median(lat); x = (lon - np.median(lon)) * 111320 * np.cos(np.radians(la0)); y = (lat - la0) * 110540
lo_x, hi_x = np.percentile(x, [0.05, 99.95]); lo_y, hi_y = np.percentile(y, [0.05, 99.95])
TOP, BOT, SIDE = 300, 170, 90
s = min((W - 2 * SIDE) / (hi_x - lo_x), (H - TOP - BOT) / (hi_y - lo_y))
px = SIDE + (W - 2 * SIDE - (hi_x - lo_x) * s) / 2 + (x - lo_x) * s
py = TOP + (H - TOP - BOT - (hi_y - lo_y) * s) / 2 + (hi_y - y) * s
k = (px >= 0) & (px < W) & (py >= 0) & (py < H)
cnt = np.zeros((H, W), np.float32)
np.add.at(cnt, (py[k].astype(int), px[k].astype(int)), 1)
core = np.clip(gaussian_filter(cnt, 0.6) * 2.2, 0, 1)                      # each tree as a small point of light
glow = gaussian_filter(cnt, 6); glow = np.clip(glow / np.percentile(glow[glow > 0], 99.5), 0, 1) ** 0.8   # soft haze where trees crowd
dark = np.array([22, 70, 38.]); mid = np.array([84, 170, 92.]); hot = np.array([214, 240, 170.])
col = BG[None, None] * 1.0
col = col + (dark[None, None] - BG) * glow[..., None] * 0.9
lum = np.clip(core * 0.85 + glow * 0.35, 0, 1)[..., None]
tree = mid * (1 - lum) + hot * lum
col = col * (1 - core[..., None]) + tree * core[..., None]
im = Image.fromarray(np.clip(col, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
d.text((90, 70), 'Tree City', font=T, fill=INK)
d.text((92, 205), f'{title_city}, drawn with nothing but its {N:,} trees in OpenStreetMap, one point of light each.', font=B, fill=SUB)
d.text((90, H - 100), f'Every node tagged natural=tree inside {title_city} in OpenStreetMap on 21 October 2026. © OpenStreetMap contributors, ODbL.', font=C, fill=SUB)
d.text((90, H - 62), '© Elias Omondi, 2026', font=C, fill=SUB)
im.save(f'/home/claude/day21/out/tree_city_{name}.png'); print(name, N, 'scale m/px', 1 / s)
