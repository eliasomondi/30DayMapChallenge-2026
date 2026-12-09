# Day 19: Smell

**The smell of first rain across Africa**

| 21 September 2023 | 16 October 2023 | 7 June 2024 |
|---|---|---|
| ![21 September](first-rain-21-september.png) | ![16 October](first-rain-16-october.png) | ![7 June](first-rain-7-june.png) |

▶ [Watch the year of first rains (MP4, 26 s)](the-smell-of-first-rain.mp4)

The smell of rain after a long dry spell has a name, petrichor, coined in 1964 by two Australian scientists, Isabel Bear and Richard Thomas. Much of what we smell is geosmin, made by soil bacteria, which the nose picks up at tiny concentrations, and it is strongest when rain finally lands on ground that has been dry for weeks.

The map plays a year of daily rainfall across Africa from September 2023, an El Niño year, to August 2024. A rust bloom marks rain falling after at least 30 dry days, and green is ground still wet from recent rain. You can watch the first rains open over Zambia, Zimbabwe and Madagascar in October, Kenya's short rains arrive alongside them, and from April into July a long front of first rains climbs north across the Sahel. Each bloom is about 25 km across, more like a district than a garden. Somewhere inside each one, someone stepped outside and smelled it.

## How I made it

The rainfall is CHIRPS, a daily rainfall record from the Climate Hazards Center that blends satellite readings with rain gauges. I averaged the 0.05° daily grids up to 0.25° (about 25 km) over Africa. A day counts as dry below 1 mm. A first rain is a day with at least 1 mm when all of the 30 days before it were dry, which is why the export starts at the beginning of August, so September already has a month of history behind it.

In the animation every first rain flares rust and fades over about two weeks. The green is a running soil wetness, where each day's rain is added and then dries off with roughly a ten-day memory. The bar chart along the bottom counts the places getting their first rain each day.

## Data

- Rainfall: [CHIRPS daily](https://developers.google.com/earth-engine/datasets/catalog/UCSB-CHG_CHIRPS_DAILY), [Climate Hazards Center](https://www.chc.ucsb.edu/data/chirps), UC Santa Barbara, 2 August 2023 to 31 August 2024
- Countries and lakes: [Natural Earth](https://www.naturalearthdata.com)

## Files

- [`the-smell-of-first-rain.mp4`](the-smell-of-first-rain.mp4), the video as posted
- Three stills: [21 September](first-rain-21-september.png), [16 October](first-rain-16-october.png), [7 June](first-rain-7-june.png)

## Scripts

- `chirps_daily_export.js` exports the daily CHIRPS grid from Earth Engine
- `first_rain_prep.py` finds the first rains after 30 dry days
- `anim.py` draws the frames and writes the video

The data steps were rebuilt after the original working files were lost. I checked the rebuilt first-rain rule in Earth Engine against the posted frames for 16 October and 7 June, and the rust patches fall in the same places.

Original post on LinkedIn: [Day 19, Smell](https://www.linkedin.com/feed/update/urn:li:activity:7529192714979119104/)

© Elias Omondi, 2026
