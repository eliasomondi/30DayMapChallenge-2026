"""Day 19 Smell: a year of first rains across Africa, as a motion map. Reads raw/rain.npy and raw/events.npy from first_rain_prep.py."""
import json, os, sys, subprocess, datetime
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy.ndimage import zoom
from shapely.geometry import shape, box
import rasterio.features, rasterio.transform

F = '/home/claude/day10/fonts/'
T = ImageFont.truetype(F + 'CG-SemiBold.ttf', 66)
B = ImageFont.truetype(F + 'Barlow-Regular.ttf', 25)
D = ImageFont.truetype(F + 'Barlow-Medium.ttf', 34)
C = ImageFont.truetype(F + 'Barlow-Regular.ttf', 19)
S = ImageFont.truetype(F + 'Barlow-Regular.ttf', 18)
PAPER = np.array([246, 242, 234]); INK = (34, 31, 27); SUB = (110, 104, 95)
DRY = np.array([226, 211, 182.]); WET = np.array([132, 140, 112.]); BLOOM = np.array([150, 70, 34.])

a = np.load('raw/rain.npy').astype(np.float32); ev = np.load('raw/events.npy').astype(np.float32)
ND, H, W = a.shape
start = datetime.date(2023, 9, 1)
# soil wetness: rain that slowly dries out, about a ten day memory
wet = np.zeros_like(a); w = np.zeros((H, W), np.float32)
for t in range(ND): w = w * np.exp(-1 / 10) + a[t]; wet[t] = w
wet = np.clip(wet / 60, 0, 1) ** 0.7
# bloom: each first rain flares and fades over about two weeks
bl = np.zeros_like(a); b = np.zeros((H, W), np.float32)
for t in range(ND): b = np.maximum(b * np.exp(-1 / 7), ev[t]); bl[t] = b
daily = ev.reshape(ND, -1).sum(1)

# map frame: lon -20..55, lat 38..-36, plate carree
OW, OH = 1080, 1350; MX, MY, MW = 40, 196, 1000; MH = int(MW * H / W)
tr = rasterio.transform.from_bounds(-20, 38 - 0.25 * H, -20 + 0.25 * W, 38, MW, MH)
gj = json.load(open('/home/claude/day5/data/ne_10m_admin_0_countries.geojson'))
clip = box(-20, -36, 55, 38)
geoms = [shape(f['geometry']).intersection(clip) for f in gj['features'] if f['properties'].get('CONTINENT') == 'Africa' or f['properties'].get('ADM0_A3') in ('YEM', 'SAU', 'OMN', 'ARE', 'ESP', 'PRT', 'ITA', 'GRC', 'TUR', 'ISR', 'JOR', 'SYR', 'IRQ', 'KWT', 'QAT', 'BHR', 'LBN', 'PSE', 'CYP', 'MLT', 'FRA')]
geoms = [g for g in geoms if not g.is_empty]
afr = [shape(f['geometry']) for f in gj['features'] if f['properties'].get('CONTINENT') == 'Africa']
land = rasterio.features.rasterize([(g, 1) for g in geoms], (MH, MW), transform=tr, all_touched=False).astype(np.float32)
afm = rasterio.features.rasterize([(g, 1) for g in afr], (MH, MW), transform=tr).astype(bool)
lakes = [shape(f['geometry']) for f in json.load(open('/home/claude/day5/data/ne_10m_lakes.geojson'))['features'] if f['properties'].get('scalerank', 9) <= 2]
lk = rasterio.features.rasterize([(g, 1) for g in lakes if g.intersects(clip)], (MH, MW), transform=tr).astype(bool)
afm &= ~lk
# land outside Africa stays a quiet grey, only Africa is coloured
land_img = np.where(land[..., None] > 0, np.array([232, 228, 220.]), PAPER)
lsm = Image.fromarray(land.astype(np.uint8) * 255).filter(ImageFilter.GaussianBlur(0.6))
af3 = afm[..., None]

def up(x): return np.clip(zoom(x, (MH / H, MW / W), order=1), 0, 1)

def frame(t, path):
    i = min(int(t), ND - 1); f = t - i; j = min(i + 1, ND - 1)
    we = up(wet[i] * (1 - f) + wet[j] * f)[..., None]; bb = up(bl[i] * (1 - f) + bl[j] * f)[..., None]
    col = DRY * (1 - we) + WET * we
    col = col * (1 - bb * 0.9) + BLOOM * (bb * 0.9)
    m = np.where(af3, col, land_img)
    im = Image.new('RGB', (OW, OH), tuple(PAPER))
    im.paste(Image.fromarray(m.astype(np.uint8)), (MX, MY))
    d = ImageDraw.Draw(im)
    d.text((40, 40), 'The smell of first rain across Africa', font=T, fill=INK)
    d.text((42, 122), 'Rust marks rain landing after at least 30 dry days, the rain you can smell.', font=B, fill=SUB)
    d.text((42, 152), 'Green is ground still wet from recent rain.', font=B, fill=SUB)
    day = start + datetime.timedelta(days=i)
    d.text((70, 900), day.strftime('%-d %B'), font=D, fill=INK)
    d.text((70, 942), str(day.year), font=B, fill=SUB)
    # timeline of first rains per day, along the bottom
    y0, y1, x0, x1 = 1268, 1196, 60, 1020
    mx = np.percentile(daily, 99.5)
    for k in range(ND):
        x = x0 + (x1 - x0) * k / ND; h = (y0 - y1) * min(daily[k] / mx, 1)
        d.rectangle([x, y0 - h, x + (x1 - x0) / ND * 0.8, y0], fill=(150, 70, 34) if k <= i else (214, 205, 190))
    for mth in range(13):
        dd = datetime.date(2023 + (8 + mth) // 12, (8 + mth) % 12 + 1, 1); k = (dd - start).days
        if k > ND: break
        x = x0 + (x1 - x0) * k / ND; d.line([x, y0 + 2, x, y0 + 8], fill=SUB)
        if mth < 12: d.text((x + 3, y0 + 6), dd.strftime('%b'), font=S, fill=SUB)
    d.text((x0, y1 - 26), 'Places getting their first rain each day', font=S, fill=SUB)
    d.text((40, OH - 54), 'Daily rainfall Sept 2023 to Aug 2024 from CHIRPS, Climate Hazards Center, UC Santa Barbara.', font=C, fill=SUB)
    d.text((40, OH - 30), '© Elias Omondi, 2026', font=C, fill=SUB)
    im.save(path)

if __name__ == '__main__':
    os.makedirs('frames', exist_ok=True)
    if len(sys.argv) > 1 and sys.argv[1] == 'stills':
        for t in (45, 75, 280, 320): frame(t, f'out/still_{t}.png')
    else:
        FPD = 2; n = ND * FPD
        for k in range(n): frame(k / FPD, f'frames/f{k:04d}.png')
        for k in range(n, n + 60): frame(ND - 1, f'frames/f{k:04d}.png')
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', '30', '-i', 'frames/f%04d.png', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '20', 'out/day19_smell_of_first_rain.mp4'], check=True)
        print('video done')
