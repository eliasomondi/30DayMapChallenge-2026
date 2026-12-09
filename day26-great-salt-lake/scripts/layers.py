"""Build the lake colour layer and the Lake Bonneville layer on the 120 m UTM 12N grid of the relief."""
import glob, numpy as np, rasterio
from rasterio.merge import merge
from rasterio.warp import reproject, Resampling
from rasterio.transform import Affine
from rasterio.features import rasterize
from scipy.ndimage import binary_opening, binary_erosion, label
from pyproj import Transformer
from shapely.geometry import Polygon, mapping
from shapely.ops import transform as stransform

T = Affine(120, 0, 92500, 0, -120, 4760000); W, H = 4000, 5000
# --- lake (Sentinel-2, 27 Aug 2024) ---
m, Ts = merge([rasterio.open(f) for f in sorted(glob.glob('t*.tif'))], res=30, nodata=0)
r, g, b, n = [x.astype(np.float32) for x in m]
valid = (r + g + b) > 0
ndwi = (g - n) / (g + n + 1e-6)
water = binary_opening((ndwi > 0) & valid, iterations=1)
lab, nl = label(water); sizes = np.bincount(lab.ravel()); keep = sizes > 100000; keep[0] = False
water = binary_erosion(keep[lab], iterations=1).astype(np.float32)
out = np.zeros((4, H, W), np.float32)
for k, band in enumerate([r, g, b, water]):
    reproject(band, out[k], src_transform=Ts, src_crs='EPSG:32612', dst_transform=T, dst_crs='EPSG:32612',
              resampling=Resampling.average)
np.save('lake120.npy', out)
# --- Lake Bonneville (UGRC Historic Lake Bonneville, 2007) ---
tr = Transformer.from_crs(4326, 32612, always_xy=True)
rings = []
for s in open('bonneville.txt').read().split('|'):
    a = np.array([list(map(int, p.split())) for p in s.split(';')]).cumsum(0) / 1e4
    x, y = tr.transform(a[:, 0], a[:, 1]); rings.append(np.c_[x, y])
rings.sort(key=lambda q: -len(q))
poly = Polygon(rings[0], [q for q in rings[1:]])
inside = rasterize([(mapping(poly), 1)], out_shape=(H, W), transform=T, all_touched=False).astype(np.uint8)
np.save('bonneville120.npy', inside)
np.save('bonneville_rings.npy', np.array(rings, dtype=object), allow_pickle=True)
print('lake px', (out[3] > 0.5).sum(), 'bonneville px', inside.sum(), 'area km2', inside.sum() * 0.0144, 'rings', len(rings))
