"""Rasterise dated buildings: one 4 m year raster for the whole metro, a 32 m year histogram for wide views,
and 1 m year rasters for the two zoom sites. Pixel value = year - 1970 (5..53), 255 = date unknown, 0 = empty."""
import numpy as np, geopandas as gpd, json
from rasterio.features import rasterize
from affine import Affine
g = gpd.read_parquet("buildings_dated.parquet")
yr = g.year.values; val = np.where(yr > 0, yr - 1970, 255).astype(np.uint8)
geoms = g.geometry.values; b = g.geometry.bounds; ymin, ymax = b.miny.values, b.maxy.values; xmin, xmax = b.minx.values, b.maxx.values
del g
X0, X1, Y0, Y1 = 232900.0, 288620.0, 9834060.0, 9883920.0

def ras(x0, x1, y0, y1, res, band=1500):
    W = int(round((x1 - x0) / res)); H = int(round((y1 - y0) / res))
    out = np.zeros((H, W), np.uint8)
    for r0 in range(0, H, band):
        r1 = min(H, r0 + band); yt = y1 - r0 * res; yb = y1 - r1 * res
        sel = np.where((ymax >= yb) & (ymin <= yt) & (xmax >= x0) & (xmin <= x1))[0]
        if len(sel) == 0: continue
        out[r0:r1] = rasterize(((geoms[i], int(val[i])) for i in sel), out_shape=(r1 - r0, W),
                               transform=Affine(res, 0, x0, 0, -res, yt), fill=0, dtype="uint8")
        print(res, r0, len(sel), flush=True)
    return out

Y4 = ras(X0, X1, Y0, Y1, 4.0); np.save("year4.npy", Y4)
# 32 m histogram of year values (bins: 0 empty, 1..53 years-1970 grouped by year, 54 unknown)
f = 8; H, W = Y4.shape[0] // f, Y4.shape[1] // f
v = Y4[:H * f, :W * f].reshape(H, f, W, f).transpose(0, 2, 1, 3).reshape(H, W, f * f)
YEARS = np.arange(1975, 2024)
hist = np.zeros((len(YEARS) + 1, H, W), np.uint8)
for k, y in enumerate(YEARS): hist[k] = (v == y - 1970).sum(-1)
hist[-1] = (v == 255).sum(-1)
np.save("hist32.npy", hist)
# zoom sites at 1 m
SITES = json.load(open("sites.json"))
for name, s in SITES.items():
    cx, cy, hw = s["cx"], s["cy"], s["half"]
    np.save(f"year1_{name}.npy", ras(cx - hw, cx + hw, cy - hw, cy + hw, 1.0, band=1000))
print("done", Y4.shape, hist.shape)
