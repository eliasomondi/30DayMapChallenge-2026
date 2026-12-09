"""Norwegian islands from the Global Shoreline Vector big + small island exports: assign each island to the nearest
Natural Earth country and keep Norway's. Writes norway_islands.gpkg (EPSG:25833 outlines) and prints totals."""
import geopandas as gpd, numpy as np, json
from shapely.geometry import box
C = gpd.read_file('/home/claude/day2/data/ne_10m_admin_0_countries.geojson')[['ADMIN', 'geometry']]
C = C.clip(box(-2, 54, 40, 73)).to_crs(25833)
C = C[C.ADMIN.isin(['Norway', 'Sweden', 'Finland', 'Russia', 'Denmark', 'Estonia', 'Germany', 'Poland', 'Latvia', 'Lithuania', 'Aland'])]
out = []
for f in ['big', 'small']:
    g = gpd.read_file(f'/home/claude/day14/raw/{f}.geojson', engine='pyogrio').to_crs(25833)
    g = g.explode(index_parts=False).reset_index(drop=True)
    pts = g.geometry.representative_point()
    j = gpd.sjoin_nearest(gpd.GeoDataFrame(geometry=pts, crs=25833), C, how='left', distance_col='d')
    j = j[~j.index.duplicated()]
    keep = (j.ADMIN == 'Norway') & (j.d < 60000)
    k = g[keep.values].copy(); k['src'] = f
    print(f, len(g), 'features,', len(k), 'Norwegian')
    out.append(k[['src', 'geometry']])
I = gpd.GeoDataFrame(np.concatenate([o.values for o in out]), columns=['src', 'geometry'], geometry='geometry', crs=25833)
I['per_km'] = I.geometry.exterior.length / 1000
I.to_file('/home/claude/day14/norway_islands.gpkg')
s = {'n': len(I), 'perimeter_km': round(float(I.per_km.sum()), 0),
     'by_src': I.groupby('src').per_km.sum().round(0).to_dict()}
print(s); json.dump(s, open('/home/claude/day14/islands_stats.json', 'w'))
