import numpy as np, geopandas as gpd, shapely, json
from shapely.geometry import LineString, box
from divider import divider
T = gpd.read_file('/vsigzip/raw/norway_gsv_tiles.geojson.gz', engine='pyogrio')
print('features', len(T), flush=True)
geoms = [p for g in T.geometry if g is not None for p in (g.geoms if hasattr(g, 'geoms') else [g]) if p.geom_type == 'Polygon']
geoms = [p for g in shapely.make_valid(np.array(geoms)) for p in (g.geoms if hasattr(g, 'geoms') else [g]) if p.geom_type == 'Polygon']
U = shapely.union_all(np.array(geoms), grid_size=1e-7)
U = gpd.GeoSeries([U], crs=4326).to_crs(25833).iloc[0]
polys = list(U.geoms) if U.geom_type == 'MultiPolygon' else [U]
ring = max((p.exterior for p in polys), key=lambda r: r.length)
xy = np.array(ring.coords); print('ring km', round(ring.length/1000), flush=True)
C = gpd.read_file('ne/ne_10m_admin_0_countries.geojson')[['ADMIN', 'geometry']]
C = C.clip(box(-2, 54, 40, 73)).to_crs(25833); C = C[C.ADMIN.isin(['Norway', 'Sweden', 'Finland', 'Russia'])].reset_index(drop=True)
step = 20
P = gpd.GeoDataFrame(geometry=gpd.points_from_xy(xy[::step, 0], xy[::step, 1]), crs=25833)
j = gpd.sjoin_nearest(P, C, how='left'); j = j[~j.index.duplicated()]
isno = (j.ADMIN == 'Norway').to_numpy().copy()
ll = gpd.GeoSeries(P.geometry, crs=25833).to_crs(4326); lon, lat = ll.x.values, ll.y.values
isno &= (lat < 71.25) & (lon < 31.45) & (lon > 4.02) & (lat > 57.81)
k0 = int(np.flatnonzero(~isno)[0]); r = np.roll(isno, -k0)
d = np.diff(np.r_[0, r.astype(int), 0]); starts = np.flatnonzero(d == 1); ends = np.flatnonzero(d == -1)
b = int(np.argmax(ends - starts))
i0 = (starts[b] + k0) * step; i1 = (ends[b] + k0) * step
idx = np.arange(i0, i1 + 1) % len(xy); main = xy[idx]
np.save('main_xy.npy', main); print('mainland coast km', round(LineString(main).length / 1000), flush=True)
W = {}
for rr in [200, 100, 50, 20, 10, 5, 2, 1, 0.5, 0.2, 0.1]:
    W[str(float(rr))] = divider(main.copy(), rr * 1000)
    print(rr, len(W[str(float(rr))]), round(float(np.hypot(*np.diff(W[str(float(rr))], axis=0).T).sum() / 1000), 1), flush=True)
np.savez('walks.npz', **W)
