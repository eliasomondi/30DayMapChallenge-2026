"""Rebuild the Day 3 building dates (same rules as the static map's assign.py).
GHSL epochs come from a fresh Earth Engine pull (ghsl_first.npy / ghsl_u75.npy, 100 m UTM 37S grid, origin 232000, 9885000)."""
import json, numpy as np, pandas as pd, geopandas as gpd, shapely, rasterio
from scipy.ndimage import label
from pyproj import Transformer
U = "/mnt/user-data/uploads/Downloads/"
parts = [f"{U}day3v2_ob_nairobi_part{i}.csv" for i in range(3)]
df = pd.concat([pd.read_csv(p, usecols=["latitude", "longitude", "area_in_meters", "geometry"]) for p in parts], ignore_index=True)
df = df.drop_duplicates(["latitude", "longitude"])
g = gpd.GeoDataFrame(df[["area_in_meters"]], geometry=shapely.from_wkt(df.geometry.values), crs=4326).to_crs(32737)
del df
c = g.geometry.centroid; X = c.x.values; Y = c.y.values
print("buildings", len(g))

def sample(path):
    s = rasterio.open(path); a = s.read(1); T = s.transform
    col = ((X - T.c) / T.a).astype(int); row = ((Y - T.f) / T.e).astype(int)
    ok = (col >= 0) & (col < a.shape[1]) & (row >= 0) & (row < a.shape[0])
    v = np.zeros(len(X), a.dtype); v[ok] = a[row[ok], col[ok]]; return v
gg = sample(U + "nairobi_buildings_appeared_2017_2023.tif")
w = sample(U + "nairobi_wsf_evolution_1985_2015.tif")

first = np.load("ghsl_first.npy"); u75 = np.load("ghsl_u75.npy")
GX0, GY1, R = 232000.0, 9885000.0, 100.0
col = ((X - GX0) / R).astype(int); row = ((GY1 - Y) / R).astype(int)
ok = (col >= 0) & (col < first.shape[1]) & (row >= 0) & (row < first.shape[0])
gh = np.zeros(len(X), int); gh[ok] = first[row[ok], col[ok]]
lab75, nl = label(u75, structure=np.ones((3, 3)))
sizes = np.bincount(lab75.ravel()); sizes[0] = 0
keep = np.zeros(nl + 1, bool); keep[sizes.argmax()] = True
tr = Transformer.from_crs(4326, 32737, always_xy=True)
osm = json.load(open(U + "day9_osm_nairobi2.json"))["elements"]
towns = [tr.transform(e["lon"], e["lat"]) for e in osm if e["type"] == "node" and e["tags"].get("place") in ("town", "city")]
rr, cc = np.nonzero(u75); xs = GX0 + (cc + 0.5) * R; ys = GY1 - (rr + 0.5) * R
for tx, ty in towns:
    near = np.hypot(xs - tx, ys - ty) <= 1500
    keep[np.unique(lab75[rr[near], cc[near]])] = True
keep[0] = False
g75 = np.zeros(len(X), bool); g75[ok] = keep[lab75][row[ok], col[ok]]

yr = np.zeros(len(X), int)
new = gg >= 2017; yr[new] = gg[new]
wsf = (~new) & (w >= 1986) & (w <= 2015); yr[wsf] = w[wsf]
w85 = (~new) & (w == 1985); yr[w85] = np.where(g75[w85], 1975, 1985)
rest = yr == 0; yr[rest] = np.where(gh[rest] > 0, np.minimum(gh[rest], 2016), -1)
bins = [(0, 1975), (1976, 1985), (1986, 1995), (1996, 2005), (2006, 2016), (2017, 2023)]
per = np.full(len(X), 7, np.uint8)
for k, (a, b) in enumerate(bins, 1): per[(yr >= a) & (yr <= b)] = k
cx = ((X - X.min()) // 100).astype(np.int64); cy = ((Y - Y.min()) // 100).astype(np.int64)
u, inv, cnt = np.unique(cx * 100000 + cy, return_inverse=True, return_counts=True)
rural = (w == 0) & (cnt[inv] < 8); per[rural] = 7; yr[rural] = -1
yr[(yr > 0) & (yr < 1975)] = 1975
g["year"] = yr; g["period"] = per
g.to_parquet("buildings_dated.parquet")
names = ["Before 1975", "1976 to 1985", "1986 to 1995", "1996 to 2005", "2006 to 2016", "2017 to 2023", "unknown"]
rep = {"n": int(len(g)), "by_period": {names[k - 1]: int((per == k).sum()) for k in range(1, 8)}}
json.dump(rep, open("report.json", "w"), indent=1); print(rep)
