"""Mosaic all df_*.tif region files into a global 1/30 degree grid (4x4 block mean of the 1/120 degree exports)."""
import glob, numpy as np, rasterio
F = 4                      # 1/120 -> 1/30 degree
W, H = 360*30, (76+57)*30  # lon -180..180, lat 76..-57
acc = np.zeros((4, H, W), np.float32); cnt = np.zeros((H, W), np.float32)
for p in sorted(glob.glob('raw/df_*.tif')):
    with rasterio.open(p) as s:
        t = s.transform
        c0 = int(round((t.c + 180) * 120)); r0 = int(round((76 - t.f) * 120))
        a = s.read().astype(np.float32) / 250.0
    # trim to multiples of F aligned to the global grid
    pc = (-c0) % F; pr = (-r0) % F
    a = a[:, pr:, pc:]; c0 += pc; r0 += pr
    h = a.shape[1] // F * F; w = a.shape[2] // F * F
    a = a[:, :h, :w].reshape(4, h // F, F, w // F, F).mean(axis=(2, 4))
    R0, C0 = r0 // F, c0 // F
    sl = (slice(R0, R0 + a.shape[1]), slice(C0, C0 + a.shape[2]))
    # overlapping boxes: keep the max (boxes only overlap at shared edges)
    acc[(slice(None),) + sl] = np.maximum(acc[(slice(None),) + sl], a)
    print(p, a.shape)
np.save('global_30s4.npy', acc.astype(np.float16))
print('saved', acc.shape)
