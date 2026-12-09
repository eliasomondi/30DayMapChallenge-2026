"""Equal Earth raster of the global deep forest grid, returned as RGBA layers."""
import numpy as np
from pyproj import Transformer
from scipy.ndimage import map_coordinates
TR = Transformer.from_crs(4326, "+proj=eqearth", always_xy=True)
INV = Transformer.from_crs("+proj=eqearth", 4326, always_xy=True)
XMAX = 17243959.06; YMIN, YMAX = -6900000, 8250000
def grid(MW):
    s = MW / (2 * XMAX); MH = int(round((YMAX - YMIN) * s))
    xs = -XMAX + (np.arange(MW) + 0.5) / s; ys = YMAX - (np.arange(MH) + 0.5) / s
    X, Y = np.meshgrid(xs, ys)
    lon, lat = INV.transform(X, Y)
    lon = np.asarray(lon); lat = np.asarray(lat)
    x2, y2 = TR.transform(lon, lat)
    bad = ~np.isfinite(lon) | (np.abs(np.asarray(x2) - X) > 1000) | (np.abs(np.asarray(y2) - Y) > 1000) | (np.abs(lon) > 180)
    lon[bad] = np.nan; lat[bad] = np.nan
    return s, MH, lon, lat
def sample(g, lon, lat):
    """g: (bands, H, W) at 1/30 deg, lat 76 at top, lon -180 at left."""
    r = (76 - lat) * 30 - 0.5; c = (lon + 180) * 30 - 0.5
    ok = np.isfinite(lon) & (lat < 76) & (lat > -57)
    out = np.zeros((g.shape[0],) + lon.shape, np.float32)
    for b in range(g.shape[0]):
        out[b][ok] = map_coordinates(g[b].astype(np.float32), [r[ok], c[ok]], order=1, mode='constant')
    return out, ok
def to_px(lon, lat, s, MW):
    x, y = TR.transform(lon, lat)
    return (np.asarray(x) + XMAX) * s, (YMAX - np.asarray(y)) * s
