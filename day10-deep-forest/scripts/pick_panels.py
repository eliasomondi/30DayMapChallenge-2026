"""Pick the windows where deep forest shrank most (km2 lost), all windows the same size."""
import json, numpy as np
from scipy.ndimage import uniform_filter
G = np.load('global_30s4.npy').astype(np.float32)
d00, d24 = G[0], G[2]
H, W = d00.shape
lat = 76 - (np.arange(H) + 0.5) / 30
cell = (111.32 / 30) ** 2 * np.cos(np.radians(lat))[:, None]
lost = np.clip(d00 - d24, 0, None) * cell
WIN_KM = 400
out = []
# window in cells varies with latitude in x; approximate with lat-banded filter
km_per_cell_y = 110.57 / 30
ny = int(WIN_KM / km_per_cell_y)
score = np.zeros_like(lost)
for b0 in range(0, H, 150):
    b1 = min(H, b0 + 150); la = lat[(b0 + b1) // 2]
    nx = max(1, int(WIN_KM / (111.32 / 30 * max(np.cos(np.radians(la)), 0.15))))
    blk = lost[max(0, b0 - ny):min(H, b1 + ny)]
    f = uniform_filter(blk, size=(ny, nx), mode='constant') * ny * nx
    score[b0:b1] = f[(b0 - max(0, b0 - ny)):(b0 - max(0, b0 - ny)) + (b1 - b0)]
sc = score.copy(); picks = []
for k in range(12):
    r, c = np.unravel_index(np.argmax(sc), sc.shape)
    la = float(lat[r]); lo = float(-180 + (c + 0.5) / 30)
    rr = slice(max(0, r - 2 * ny), r + 2 * ny)
    nx = int(WIN_KM / (111.32 / 30 * max(np.cos(np.radians(la)), 0.15)))
    cc = slice(max(0, c - 2 * nx), c + 2 * nx)
    # deep forest inside the window, 2000 and 2024
    wr = slice(max(0, r - ny // 2), r + ny // 2); wc = slice(max(0, c - nx // 2), c + nx // 2)
    a00 = float((d00[wr, wc] * cell[wr]).sum()); a24 = float((d24[wr, wc] * cell[wr]).sum())
    picks.append(dict(lon=round(lo, 2), lat=round(la, 2), lost_km2=round(float(sc[r, c])), deep2000=round(a00), deep2024=round(a24)))
    sc[rr, cc] = 0
json.dump(picks, open('panel_candidates.json', 'w'), indent=1)
for p in picks: print(p)
