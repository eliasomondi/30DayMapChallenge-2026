"""Day 19 Smell: turn the CHIRPS export into the two arrays anim.py reads.

raw/rain.npy    daily rainfall in mm, 1 September 2023 to 31 August 2024 (366 days x rows x cols)
raw/events.npy  1 where rain landed after a dry spell, else 0

A day counts as dry below 1 mm. A first rain is a day with at least 1 mm when every one of the
30 days before it was dry. Sea and missing cells stay at 0.

Usage: python first_rain_prep.py chirps_africa_daily_0p25.tif
"""
import os, sys, numpy as np, rasterio

DRY_MM = 1.0      # below this a day counts as dry
SPELL = 30        # dry days needed before the rain
HISTORY = 30      # the export starts 30 days before 1 September 2023

with rasterio.open(sys.argv[1]) as src:
    r = src.read().astype(np.float32) / 10.0          # tenths of a mm to mm
r[r < 0] = 0

dry = r < DRY_MM
# number of dry days in the 30 days before each day, from a running sum
c = np.concatenate([np.zeros((1,) + dry.shape[1:], np.int32), np.cumsum(dry, 0, dtype=np.int32)])
n = r.shape[0]
events = np.zeros_like(r, dtype=np.uint8)
for t in range(SPELL, n):
    dry_before = c[t] - c[t - SPELL]                 # dry days among t-30 .. t-1
    events[t] = (r[t] >= DRY_MM) & (dry_before == SPELL)

rain, ev = r[HISTORY:], events[HISTORY:]
os.makedirs('raw', exist_ok=True)
np.save('raw/rain.npy', rain.astype(np.float16))
np.save('raw/events.npy', ev)
print('days', rain.shape[0], 'grid', rain.shape[1:], 'first-rain cells', int(ev.sum()))
