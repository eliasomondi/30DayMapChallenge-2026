# Day 13: Interactions

**Bottle drift on ocean currents**

**[Open the interactive map: ocean-bottles.github.io](https://ocean-bottles.github.io)**

![Five years after 3,000 bottles were released across every ocean, those still at sea have gathered in the subtropical gyres](bottle_drift_gyres.png)

▶ [Watch a short run (MP4, 26 s)](bottle-drift.mp4)

It was Friday and it had been all map and no play, so I made a little toy. Click anywhere on the ocean and you drop 15 plastic bottles into the water. They drift for up to five years on actual surface currents, and a small card keeps count of how many have washed up, which countries they reached and how far the farthest one has travelled. Drop some off Mombasa and watch them get swept north into the Great Whirl, a giant eddy that spins up off Somalia each monsoon, then carried out across the Indian Ocean.

The "Release 3,000 bottles" button puts bottles into every ocean at once. Over five simulated years the ones still at sea gather in five places, the subtropical gyres of the North and South Pacific, the North and South Atlantic and the Indian Ocean, and that same pull is why floating plastic piles up in exactly those spots. The OECD estimates that 1.7 million tonnes of plastic flowed into the ocean in 2019 alone, and the best known pile, the Great Pacific Garbage Patch, held about 79,000 tonnes and 1.8 trillion pieces when The Ocean Cleanup surveyed it. Nearly all of those pieces are fragments smaller than half a centimetre. The sea has no bin, so keep your bottles out of it.

## How I made it

The currents come from HYCOM, a global ocean model run by the US Navy and its partners that blends satellite and buoy measurements with ocean physics. In Earth Engine I averaged the surface currents for each calendar month from September 2019 to August 2024 on a 0.25° grid (about 28 km) between 80°N and 78°S, and packed them into small images the page can load. The bottles follow those currents one day at a time, with a small random nudge each day for the swirling eddies that monthly averages smooth out. That nudge is why bottles thrown in together can end up continents apart. A bottle pushed against a coast has a small daily chance of washing up.

It's a toy built on actual ocean data, with two limits. The bottles ride the water and ignore the wind, which also pushes floating things around at sea, and five years is where I stop the clock. In my runs about three in four bottles were still at sea by then, most of them already circling in the gyres. The page uses MapLibre GL JS over NASA's Blue Marble with bathymetry, and the video was recorded from the page itself.

## Data

- Currents: HYCOM global ocean model, surface velocity ([`HYCOM/sea_water_velocity`](https://developers.google.com/earth-engine/datasets/catalog/HYCOM_sea_water_velocity) in Google Earth Engine), monthly means from September 2019 to August 2024
- Basemap: NASA Blue Marble Next Generation with bathymetry. Coastlines and countries: [Natural Earth](https://www.naturalearthdata.com)
- Plastic figures: OECD Global Plastics Outlook, and The Ocean Cleanup's survey of the Great Pacific Garbage Patch

## Files

- [`bottle_drift_gyres.png`](bottle_drift_gyres.png), the 3,000-bottle run after five years
- [`bottle-drift.mp4`](bottle-drift.mp4), the video as posted
- Page code and data: [github.com/ocean-bottles/ocean-bottles.github.io](https://github.com/ocean-bottles/ocean-bottles.github.io)

## Scripts

- `process_i8.py` and `process.py` turn the Earth Engine HYCOM exports into the page's monthly current images and background
- `stream.py` traces current streamlines from the same monthly images
- `capture.js` scripts the video recorded from the running page

Original post on LinkedIn: [Day 13, Interactions](https://www.linkedin.com/feed/update/urn:li:activity:7526966947775950849/)

© Elias Omondi, 2026
