import pandas as pd, geopandas as gpd, shapely, sys
parts=[f'/mnt/user-data/uploads/Downloads/day3v2_ob_nairobi_part{i}.csv' for i in range(3)]
df=pd.concat([pd.read_csv(p,usecols=['latitude','longitude','area_in_meters','confidence','geometry']) for p in parts],ignore_index=True)
print('rows',len(df), 'dupes',df.duplicated(['latitude','longitude']).sum())
df=df.drop_duplicates(['latitude','longitude'])
g=gpd.GeoDataFrame(df.drop(columns='geometry'),geometry=shapely.from_wkt(df.geometry.values),crs=4326).to_crs(32737)
g.to_parquet('/home/claude/day3v2/buildings_utm.parquet')
print(len(g), g.total_bounds, g.area_in_meters.describe())
