# Day 5: Sight

**Landfall, Africa's Lighthouses**

![Africa's sea lights, coloured by the colour they shine](landfall-africas-lighthouses.png)

▶ [Watch the lights flash (MP4, 30 s)](landfall-africas-lighthouses.mp4)

Well, merry Christmas Africa. That was my first thought when these lights started blinking. Each one flashes at the rhythm printed on the sea charts, so a light charted to flash three times every twenty seconds does exactly that here. More than 90% of what Africa buys and sells travels by sea, and for the crews on those ships the first flash on the horizon is landfall. Lights near each other are given different patterns, so a navigator can count the flashes in the dark and know which headland they are looking at.

White lights are drawn in gold, since white would vanish on the pale background. Red and green keep their own colours. They mark the two sides of harbour entrances, so the busy ports glow in pairs. Another 315 lighthouses show as small grey dots, because their signals are not recorded in the open data.

## How I made it

The official List of Lights went offline for maintenance that day, so I built the map from OpenStreetMap's sea-light (seamark) tags and Wikidata's lighthouses. For each light I read its character (flashing, occulting, isophase and so on), group, period and colour, and turned that into a sequence of on and off seconds covering one period. The video then plays every light on its own clock on a Lambert azimuthal equal-area map of Africa, each with a soft glow.

The Mediterranean and the Cape are mapped beautifully. Stretches of West Africa and our own Kenyan coast are thin, with only seven lights recorded between Vanga and Kiunga. Anyone can add the missing ones to OpenStreetMap.

## Data

- Sea lights: [OpenStreetMap](https://www.openstreetmap.org) [seamark tags](https://wiki.openstreetmap.org/wiki/Seamarks/Lights)
- Lighthouses: [Wikidata](https://www.wikidata.org)
- Coastlines and countries: [Natural Earth](https://www.naturalearthdata.com)

## Files

- [`landfall-africas-lighthouses.mp4`](landfall-africas-lighthouses.mp4), the video as posted
- [`landfall-africas-lighthouses.png`](landfall-africas-lighthouses.png), a still

## Scripts

- `prep.py` parses the seamark tags and Wikidata into flash patterns
- `lights.py` draws the frames

Original post on LinkedIn: [Day 5, Sight](https://www.linkedin.com/feed/update/urn:li:activity:7524128969625858048/)

© Elias Omondi, 2026
