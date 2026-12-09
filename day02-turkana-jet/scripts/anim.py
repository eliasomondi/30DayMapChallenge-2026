"""Day 2 motion version: particles advected through the July 2025 3 a.m. mean wind field (same field as the static map)."""
import numpy as np, subprocess, os
from PIL import Image, ImageFilter
from scipy.ndimage import map_coordinates, gaussian_filter
from matplotlib.colors import LinearSegmentedColormap

D = "/home/claude/day2/out"
OW, OH, FPS, SECS, WARM = 1080, 1350, 30, 14, 90
X0, X1, Y0, Y1, W, H, BOTTOM, MAP_TOP = np.load(f"{D}/v3_meta.npy")
ux, uy, spd = np.load(f"{D}/v3_field.npy"); gX0, gY0, RES = np.load(f"{D}/v3_grid.npy")
base = np.asarray(Image.open(f"{D}/v3_base.png").convert("RGB").resize((OW, OH), Image.LANCZOS)).astype("float32") / 255
lab = np.asarray(Image.open(f"{D}/v3_labels.png").resize((OW, OH), Image.LANCZOS)).astype("float32") / 255
la, lrgb = lab[..., 3:4], lab[..., :3]
ytop, ybot = (1 - MAP_TOP) * OH, (1 - BOTTOM) * OH
mpp = (X1 - X0) / OW
cmap = LinearSegmentedColormap.from_list("jet", ["#9C7A45", "#FFB648", "#FFF7E2"])
S_LO, S_HI = 1.0, 13.0

def field(px, py):
    X = X0 + px * mpp; Y = Y1 - (py - ytop) * mpp
    r, c = (Y - gY0) / RES, (X - gX0) / RES
    return [map_coordinates(a, [r, c], order=1, mode="nearest") for a in (ux, uy, spd)]

rng = np.random.default_rng(2)
N = 10000
def spawn(n): return rng.uniform(0, OW, n), rng.uniform(ytop, ybot, n), rng.integers(40, 140, n)
px, py, life = spawn(N)
inten = np.zeros((OH, OW), "float32"); sp_acc = np.zeros((OH, OW), "float32")
PXPS = 5.5 / 13.0      # px per frame per m/s
DECAY = 0.90
os.makedirs(f"{D}/frames", exist_ok=True)
def splat(x, y, w, s):
    xi, yi = np.round(x).astype(int), np.round(y).astype(int)
    ok = (xi >= 0) & (xi < OW) & (yi >= int(ytop)) & (yi < int(ybot))
    np.add.at(inten, (yi[ok], xi[ok]), w[ok]); np.add.at(sp_acc, (yi[ok], xi[ok]), (w * s)[ok])

frame = 0
for it in range(WARM + FPS * SECS):
    a, b, s = field(px, py)
    dx, dy = a * PXPS, -b * PXPS
    t = np.clip((s - S_LO) / (S_HI - S_LO), 0, 1)
    w = 0.06 + 1.35 * t ** 2.0
    inten *= DECAY; sp_acc *= DECAY
    for k in np.linspace(0, 1, 5):
        splat(px + dx * k, py + dy * k, w / 5 * 2.2, s)
    px += dx; py += dy; life -= 1
    dead = (life <= 0) | (s < 0.4) | (px < 0) | (px >= OW) | (py < ytop) | (py >= ybot)
    n = dead.sum()
    if n: px[dead], py[dead], life[dead] = spawn(n)
    if it < WARM: continue
    I = np.clip(inten, 0, None)
    tt = np.clip((sp_acc / np.maximum(I, 1e-6) - S_LO) / (S_HI - S_LO), 0, 1)
    col = cmap(tt)[..., :3].astype("float32")
    core = (np.clip(I / 1.4, 0, 1) ** 0.9)[..., None]
    halo = np.clip(gaussian_filter(I * tt ** 1.5, 2.5) / 1.0, 0, 1)[..., None] * 0.6
    out = base * (1 - core) + col * core
    out = 1 - (1 - out) * (1 - col * halo)
    out = out * (1 - la) + lrgb * la
    Image.fromarray((np.clip(out, 0, 1) * 255).astype("uint8")).save(f"{D}/frames/f{frame:04d}.png"); frame += 1
print("frames", frame)
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", f"{D}/frames/f%04d.png",
                "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "21", "-preset", "slow", "-movflags", "+faststart", f"{D}/day02_turkana_jet_motion.mp4"], check=True)
