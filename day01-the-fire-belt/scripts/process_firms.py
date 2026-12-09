"""Day 1 #30DayMapChallenge: Africa's fire calendar (NASA FIRMS VIIRS S-NPP 375 m, 2025).
Step 2: clean, filter, clip to Africa and report.
Input: chunk CSVs saved by the browser download step (firms2025_<date>_<n>d.csv).
"""
import glob, json, sys
import numpy as np, pandas as pd, geopandas as gpd

SRC = sys.argv[1] if len(sys.argv) > 1 else "/mnt/user-data/uploads/Downloads"
OUT = "/home/claude/day1/out"
import os; os.makedirs(OUT, exist_ok=True)

files = sorted(glob.glob(f"{SRC}/firms2025_*.csv"))
dt = {"latitude": "float32", "longitude": "float32", "acq_date": "str", "acq_time": "int16",
      "confidence": "category", "frp": "float32", "daynight": "category", "type": "int8"}
df = pd.concat((pd.read_csv(f, dtype=dt) for f in files), ignore_index=True)
rep = {"chunk_files": len(files), "raw_rows": int(len(df))}

# check date coverage
dates = pd.to_datetime(df["acq_date"]).dt.date.unique()
full = pd.date_range("2025-01-01", "2025-12-31").date
rep["missing_dates"] = [str(d) for d in sorted(set(full) - set(dates))]

df = df[df["confidence"].isin(["n", "h"])]; rep["after_confidence_n_h"] = int(len(df))
df = df[df["type"] == 0]; rep["after_type_0"] = int(len(df))
df = df.drop_duplicates(["latitude", "longitude", "acq_date", "acq_time"]); rep["after_dedupe"] = int(len(df))

# clip to Africa (Natural Earth 1:10m admin-0, CONTINENT == Africa incl. Madagascar)
ne = gpd.read_file("/home/claude/day1/data/ne_10m_admin_0_countries.geojson")
af = ne[ne["CONTINENT"] == "Africa"][["ADMIN", "geometry"]].reset_index(drop=True)
pts = gpd.GeoDataFrame(df.reset_index(drop=True),
                       geometry=gpd.points_from_xy(df["longitude"], df["latitude"]), crs="EPSG:4326")
j = gpd.sjoin(pts, af.set_crs("EPSG:4326"), how="inner", predicate="within")
j = j[~j.index.duplicated()]
rep["after_clip_africa"] = int(len(j))

j["date"] = pd.to_datetime(j["acq_date"])
j["day_of_year"] = j["date"].dt.dayofyear.astype("int16")
j["month"] = j["date"].dt.month.astype("int8")

rep["by_month"] = {int(k): int(v) for k, v in j["month"].value_counts().sort_index().items()}
rep["top5_countries"] = {k: int(v) for k, v in j["ADMIN"].value_counts().head(5).items()}
# hemisphere split, used for the caption
n = j[j["latitude"] > 0]; s = j[j["latitude"] <= 0]
rep["north_of_equator"] = {"count": int(len(n)), "by_month": {int(k): int(v) for k, v in n["month"].value_counts().sort_index().items()}}
rep["south_of_equator"] = {"count": int(len(s)), "by_month": {int(k): int(v) for k, v in s["month"].value_counts().sort_index().items()}}

keep = ["latitude", "longitude", "acq_date", "acq_time", "confidence", "frp", "daynight", "ADMIN", "day_of_year", "month"]
j[keep].rename(columns={"ADMIN": "country"}).to_parquet(f"{OUT}/firms_viirs_snpp_africa_2025_clean.parquet", index=False)
json.dump(rep, open(f"{OUT}/report.json", "w"), indent=2)
print(json.dumps(rep, indent=2))
