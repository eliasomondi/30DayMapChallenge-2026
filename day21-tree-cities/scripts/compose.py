"""Day 21 tree cities carousel: cover + one page per city, 1080x1350."""
import numpy as np, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

GF = '/home/claude/fonts/gf/'; FD = '/home/claude/fonts/'
PW, PH = 1080, 1350
BG = (10, 13, 11)
GLOW = (196, 246, 160)
TREE = (172, 199, 152)   # typical colour of the trees as they appear on the page

FONTS = {
    'shrikhand': (GF + 'shrikhand-latin-400-normal.ttf', None),
    'fraunces': (GF + 'fraunces-latin-600-italic.ttf', None),
    'caveat': (GF + 'caveat-brush-latin-400-normal.ttf', None),
    'instrument': (GF + 'instrument-serif-latin-400-italic.ttf', None),
}
SANS = FD + 'Barlow-Regular.ttf'

def font(key, size):
    return ImageFont.truetype(FONTS[key][0], size)

def gradient_text(size_wh, draw_fn, c0, c1):
    """draw text mask with draw_fn(ImageDraw) and fill with a diagonal gradient."""
    w, h = size_wh
    m = Image.new('L', (w, h), 0); draw_fn(ImageDraw.Draw(m))
    yy, xx = np.mgrid[0:h, 0:w]; t = ((xx / w) * 0.7 + (yy / h) * 0.3)[..., None]
    g = (np.array(c0) * (1 - t) + np.array(c1) * t).astype(np.uint8)
    return Image.fromarray(g), m

def glow_paste(canvas, rgb, mask, glow_col, radius=18, strength=0.55):
    a = np.array(canvas, float)
    g = np.array(mask.filter(ImageFilter.GaussianBlur(radius)), float)[..., None] / 255
    a = a + g * np.array(glow_col) * strength
    out = Image.fromarray(a.clip(0, 255).astype(np.uint8))
    out.paste(rgb, (0, 0), mask)
    return out

def copyright(d, y=PH - 58):
    f = ImageFont.truetype(SANS, 22)
    t = '© Elias Omondi, 2026'
    d.text((PW / 2, y), t, font=f, fill=(128, 138, 128), anchor='ma')

def city_page(map_png, name, fkey, size=96):
    im = Image.open(map_png).convert('RGB')
    a = np.array(im).astype(int)
    g = (a[..., 1] - a[..., 0] > 25) | (a.sum(2) > 90)
    ys, xs = np.where(g)
    pad = 30
    crop = im.crop((max(0, xs.min() - pad), max(0, ys.min() - pad), min(im.width, xs.max() + pad), min(im.height, ys.max() + pad)))
    page = Image.new('RGB', (PW, PH), BG)
    top = 230; bottom = PH - 110
    box_w, box_h = PW - 60, bottom - top
    s = min(box_w / crop.width, box_h / crop.height)
    cw, ch = int(crop.width * s), int(crop.height * s)
    page.paste(crop.resize((cw, ch), Image.LANCZOS), ((PW - cw) // 2, top + (box_h - ch) // 2))
    f = font(fkey, size)
    d = ImageDraw.Draw(page)
    d.text((70, 70), name, font=f, fill=TREE)
    copyright(d)
    return page

def cover(title_lines, fkey, size, sub, date_line):
    page = Image.new('RGB', (PW, PH), (6, 8, 7))
    f = font(fkey, size)
    def dt(d):
        y = 300
        for ln in title_lines:
            d.text((80, y), ln, font=f, fill=255); y += int(size * 1.02)
    d = ImageDraw.Draw(page)
    dt(type('D', (), {'text': lambda self, xy, t, font, fill: d.text(xy, t, font=font, fill=TREE)})())
    fs = ImageFont.truetype(SANS, 34)
    y = 300 + int(size * 1.02) * len(title_lines) + 50
    for ln in sub:
        d.text((84, y), ln, font=fs, fill=(214, 220, 210)); y += 48
    fsm = ImageFont.truetype(SANS, 22)
    if date_line: d.text((84, PH - 150), date_line, font=fsm, fill=(128, 138, 128))
    d.text((84, PH - 118), 'Tree data © OpenStreetMap contributors, ODbL.', font=fsm, fill=(128, 138, 128))
    copyright(d)
    return page
