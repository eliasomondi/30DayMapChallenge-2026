import sys, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H = 2400, 3000
TITLE = '/home/claude/fonts/instrument-serif.ttf'
SANS = '/home/claude/fonts/Barlow-Regular.ttf'
SANSM = '/home/claude/fonts/Barlow-Medium.ttf'

def build(src, mpp, title, footer, out, gamma=1.0, contrast=1.0, sat=1.0, lift=0.0, km=5):
    im = Image.open(src).convert('RGB')
    s = max(W / im.width, H / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    l, t = (im.width - W) // 2, (im.height - H) // 2
    im = im.crop((l, t, l + W, t + H))
    mpp = mpp / s
    a = np.asarray(im).astype(np.float32) / 255
    a = np.clip(a + lift, 0, 1) ** gamma
    m = a.mean(axis=(0, 1), keepdims=True)
    a = np.clip((a - m) * contrast + m, 0, 1)
    g = a.mean(axis=2, keepdims=True)
    a = np.clip(g + (a - g) * sat, 0, 1)
    im = Image.fromarray((a * 255 + 0.5).astype(np.uint8))

    # soft dark gradients top and bottom so white type reads
    ov = np.zeros((H, W), np.float32)
    y = np.arange(H)[:, None]
    ov += np.clip(1 - y / 520, 0, 1) ** 1.6 * 0.55
    ov += np.clip((y - (H - 420)) / 420, 0, 1) ** 1.6 * 0.5
    a = np.asarray(im).astype(np.float32)
    a = a * (1 - ov[..., None])
    im = Image.fromarray(a.astype(np.uint8))
    d = ImageDraw.Draw(im)
    WHITE = (246, 243, 236)

    d.text((120, 250), title, font=ImageFont.truetype(TITLE, 132), fill=WHITE, anchor='ls')

    # scale bar, bottom right
    px = km * 1000 / mpp
    x1 = W - 120; x0 = x1 - px; yb = H - 170
    d.line([(x0, yb), (x1, yb)], fill=WHITE, width=4)
    for xx in (x0, x0 + px / 2, x1):
        d.line([(xx, yb - 14), (xx, yb)], fill=WHITE, width=4)
    f = ImageFont.truetype(SANS, 30)
    d.text((x0, yb - 26), '0', font=f, fill=WHITE, anchor='ms')
    d.text((x0 + px / 2, yb - 26), str(km // 2) if km % 2 == 0 else f'{km/2:g}', font=f, fill=WHITE, anchor='ms')
    d.text((x1, yb - 26), f'{km} km', font=f, fill=WHITE, anchor='rs')

    # slim north arrow above the scale bar
    nx, ny = x1 - 10, yb - 300
    d.line([(nx, ny + 150), (nx, ny + 20)], fill=WHITE, width=4)
    d.polygon([(nx, ny), (nx - 14, ny + 38), (nx, ny + 28), (nx + 14, ny + 38)], fill=WHITE)
    d.text((nx, ny - 14), 'N', font=ImageFont.truetype(SANSM, 34), fill=WHITE, anchor='ms')

    # footer
    ff = ImageFont.truetype(SANS, 27)
    d.text((120, H - 150), footer, font=ff, fill=(225, 220, 210), anchor='ls')
    d.text((120, H - 108), '© Elias Omondi, 2026', font=ff, fill=(225, 220, 210), anchor='ls')
    im.save(out)
    return im

if __name__ == '__main__':
    build('atac.jpg', 13.13, 'The lithium ponds of the Salar de Atacama, Chile',
          'Sentinel-2 true colour, median of 20 cloud-free images, August to October 2026 (Copernicus, ESA).',
          'day29_atacama.png', gamma=0.92, contrast=1.08, sat=1.12)
    build('ske_full.jpg', 14.08, 'The braided rivers of Skeiðarársandur, Iceland',
          'Sentinel-2 true colour, median of 25 images with clouds removed, July to September 2025 (Copernicus, ESA).',
          'day29_iceland.png', gamma=0.55, contrast=1.15, sat=1.2)
