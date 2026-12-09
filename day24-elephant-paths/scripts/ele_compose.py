import numpy as np, os
from scipy.ndimage import gaussian_filter
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
F = '/home/claude/fonts/'
g = np.load(os.path.join(HERE, 'ele_density.npy'))
H, W = g.shape
BG = np.array([10, 10, 9], np.float32)
COL = np.array([float(c) for c in os.environ.get('COL', '255,190,110').split(',')], np.float32)
HOT = np.array([255, 244, 222], np.float32)

core = 1 - np.exp(-g * float(os.environ.get('K', 0.36)))
soft = gaussian_filter(g, 1.2); soft = 1 - np.exp(-soft * 0.45)
glow = gaussian_filter(g, 10); glow = 1 - np.exp(-glow * 1.6)
wide = gaussian_filter(g, 40); wide = 1 - np.exp(-wide * 3.0)
lum = np.clip(0.62 * core + 0.25 * soft + 0.16 * glow + 0.06 * wide, 0, 1) ** 1.05
hg = gaussian_filter(g, 2.0); hot = np.clip((hg - 3) / 14, 0, 1) ** 0.8
img = BG + lum[..., None] * (COL - BG)
img = img * (1 - hot[..., None] * 0.6) + HOT * hot[..., None] * 0.6
im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))

d = ImageDraw.Draw(im)
title = ImageFont.truetype(F + 'Gloock-Regular.ttf', 150)
sub = ImageFont.truetype(F + 'Barlow-Regular.ttf', 54)
foot = ImageFont.truetype(F + 'Barlow-Regular.ttf', 44)
d.text((260, 300), 'Elephant paths', font=title, fill=(238, 226, 206))
d.text((264, 500), 'Fourteen herds, Kruger National Park, 2007 to 2009', font=sub, fill=(150, 140, 124))
d.text((260, H - 170), 'GPS collar fixes: Slotow, Thaker & Vanak (2019), Movebank Data Repository, CC0', font=foot, fill=(112, 106, 96))
d.text((260, H - 105), '© Elias Omondi, 2026', font=foot, fill=(112, 106, 96))
out = os.environ.get('OUT', 'day24_elephant_paths.png')
im.save(os.path.join(HERE, out))
im.resize((W // 4, H // 4), Image.LANCZOS).save(os.path.join(HERE, 'preview_' + out))
