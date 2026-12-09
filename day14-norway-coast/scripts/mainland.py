"""Build Norway's mainland coastline (EPSG:25833 line) from the 1-degree tile export of the Global Shoreline Vector
mainland polygon. Union tiles, take exterior rings, keep the run of vertices whose nearest NE country is Norway."""
import sys, numpy as np, geopandas as gpd, shapely
from shapely.geometry import LineString, box
src = sys.argv[1]
T = gpd.read_file(src, engine='pyogrio')
print('tiles', len(T))
import os
if os.path.exists('ring_xy.npy'):
    xy = np.load('ring_xy.npy'); T = []
geoms = [] if len(T) == 0 else [p for g in T.geometry for p in (g.geoms if hasattr(g, 'geoms') else [g]) if p.geom_type == 'Polygon']
geoms = [p for g in shapely.make_valid(np.array(geoms)) for p in (g.geoms if hasattr(g, 'geoms') else [g]) if p.geom_type == 'Polygon']
print('polys', len(geoms), flush=True)
if geoms:
    U = shapely.union_all(np.array(geoms), grid_size=1e-7)
    U = gpd.GeoSeries([U], crs=4326).to_crs(25833).iloc[0]
    polys = list(U.geoms) if U.geom_type == 'MultiPolygon' else [U]
    ring = max((p.exterior for p in polys), key=lambda r: r.length)
    xy = np.array(ring.coords); np.save('ring_xy.npy', xy)
    gpd.GeoDataFrame(geometry=[shapely.Polygon(ring)], crs=25833).to_file('mainland_poly_gsv.gpkg')
ring = LineString(xy)
print('ring vertices', len(xy), 'length km', round(ring.length / 1000))
C = gpd.read_file('/home/claude/day2/data/ne_10m_admin_0_countries.geojson')[['ADMIN', 'geometry']]
C = C.clip(box(-2, 54, 40, 73)).to_crs(25833)
C = C[C.ADMIN.isin(['Norway', 'Sweden', 'Finland', 'Russia'])].reset_index(drop=True)
# nearest country per vertex, processed on a thinned set then expanded
step = 20
P = gpd.GeoDataFrame(geometry=gpd.points_from_xy(xy[::step, 0], xy[::step, 1]), crs=25833)
j = gpd.sjoin_nearest(P, C, how='left'); j = j[~j.index.duplicated()]
isno = (j.ADMIN == 'Norway').to_numpy().copy()
# also exclude the artificial box edges (lon 4/31.5, lat 57.8/71.3) by requiring the point be south of 71.25N etc.
ll = gpd.GeoSeries(P.geometry, crs=25833).to_crs(4326)
lon, lat = ll.x.values, ll.y.values
isno &= (lat < 71.25) & (lon < 31.45) & (lon > 4.02)
# runs of True on a cyclic ring: rotate so start is False
k0 = int(np.flatnonzero(~isno)[0]); r = np.roll(isno, -k0)
d = np.diff(np.r_[0, r.astype(int), 0]); starts = np.flatnonzero(d == 1); ends = np.flatnonzero(d == -1)
lens = ends - starts; b = int(np.argmax(lens))
print('runs', len(lens), 'top', sorted(lens)[-5:])
i0 = ((starts[b] + k0) * step); i1 = ((ends[b] + k0) * step)
idx = np.arange(i0, i1 + 1) % len(xy)
line = LineString(xy[idx])
print('mainland coast km', round(line.length / 1000), 'ends', gpd.GeoSeries([shapely.Point(xy[idx[0]]), shapely.Point(xy[idx[-1]])], crs=25833).to_crs(4326).tolist())
gpd.GeoDataFrame(geometry=[line], crs=25833).to_file('/home/claude/day14/norway_coast_gsv.gpkg')
