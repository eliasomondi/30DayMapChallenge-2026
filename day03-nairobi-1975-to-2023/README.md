# Day 3: Polygons

**Nairobi 1975 to 2023**

![Nairobi's 2.1 million buildings coloured by when their ground was first built on](nairobi-1975-to-2023.jpg)

▶ [Watch the map (MP4, 44 s)](nairobi-1975-to-2023.mp4)

Some Nairobi neighbourhoods are nearly as old as the city. Kibra was settled more than a century ago by Nubian soldiers given land at the edge of the forest, and its name is usually traced to the Nubian word for forest. This map tries to show how long people have been living in each part of the city, using all 2.1 million building footprints.

In 1975 the city sat around its old core, from Westlands and Eastleigh down to Kibra, with a few small towns standing apart in the farmland. From there it runs out along Thika Road, east past Utawala and Ruai, and south through Syokimau to Kitengela. Lang'ata was mostly in place by the mid-1980s, while about half of the 92,000 buildings in Utawala and Ruai went up after 2006. Nairobi has grown mostly eastward.

## How I made it

No single satellite record covers all those years, so each building gets its date from the sharpest record that can see it. From 2017 on, I used Google's Open Buildings 2.5D Temporal layer, which is sharp enough to see each building: a 4 m pixel counts as built in year Y when the model was confident nothing stood there in 2016 and a building is present every year from Y to 2023. For 1986 to 2015 I used the German Aerospace Center's World Settlement Footprint Evolution, made from Landsat, which gives the year each 30 m patch of ground first became built up, and a building takes the year of the patch it stands on. Before that, the European Commission's GHSL, in five-year steps, separates the 1975 city from what came after. Landsat only starts in 1985, so the decade from 1976 to 1985 fades in as one.

The footprints themselves are Google Open Buildings v3, streamed from Google's public bucket and cut to the metro area. The video plays the years forward with a colour ramp from pale (earlier) through gold and red to violet (2023), and zooms into a couple of neighbourhoods along the way.

## Data

- Building footprints: [Google Open Buildings v3](https://sites.research.google/gr/open-buildings/)
- 2016 to 2023: [Open Buildings 2.5D Temporal](https://developers.google.com/earth-engine/datasets/catalog/GOOGLE_Research_open-buildings-temporal_v1)
- 1985 to 2015: [DLR World Settlement Footprint Evolution](https://geoservice.dlr.de/web/maps/eoc:wsfevolution)
- 1975 epochs: [GHSL built-up surface](https://human-settlement.emergency.copernicus.eu) (European Commission JRC)
- Place names and roads: [OpenStreetMap](https://www.openstreetmap.org)

## Files

- [`nairobi-1975-to-2023.mp4`](nairobi-1975-to-2023.mp4), the video as posted
- [`nairobi-1975-to-2023.jpg`](nairobi-1975-to-2023.jpg), the still map, 4800 × 6000

## Scripts

- `nairobi_growth_export.js` and `nairobi_appeared_export.js` are the Earth Engine scripts for the dating layers
- `download_day3_browser.js` streams the Open Buildings footprints for the area
- `load_buildings.py`, `assign.py` and `raster.py` date every building and rasterise them
- `motion.py` draws the frames and writes the video

Original post on LinkedIn: [Day 3, Polygons](https://www.linkedin.com/feed/update/urn:li:activity:7523368615652499456/)

© Elias Omondi, 2026
