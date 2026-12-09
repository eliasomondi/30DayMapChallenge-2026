# Day 9: Urban-rural

**Cities without end**

![The world's longest unbroken urban corridors](cities-without-end.png)

In some parts of the world you can drive for hours and never leave town. Cities there have grown into each other until the farmland between them is gone, and geographers call these stretches corridors. This map finds the longest ones on Earth.

Shanghai to Nanjing is 415 km of unbroken buildings and about 100 million people. New York stretches 328 km, from the Jersey Shore up to Springfield, Massachusetts. In Europe one built-up belt runs 296 km from northern France through Belgium to Amsterdam, across three countries, and Cairo and the Nile Delta pack 49 million people into 252 km. Africa has three corridors on the list: Cairo and the Delta, Johannesburg to Pretoria, and a lesser-known one in south-east Nigeria, where Onitsha, Owerri and Umuahia have grown into a single 130 km belt of 12 million people.

## How I made it

Built-up land is counted in 2 km squares where buildings cover at least 10% of the ground, from the GHSL built-up surface for 2020. Squares that touch are joined into one area, and a corridor may jump a gap of up to 2 km, such as a river or a park, without being broken. For each area the script measures its longest stretch and sums the GHSL 2025 population inside it, then ranks them. The bottom panel draws twelve of these corridors at the same scale so they can be compared side by side.

## Data

- Built-up surface 2020 and population 2025: [GHSL](https://human-settlement.emergency.copernicus.eu) (European Commission JRC)
- Countries and coastlines: [Natural Earth](https://www.naturalearthdata.com)

## Files

- [`cities-without-end.png`](cities-without-end.png), the map as posted, 4800 × 6000

## Scripts

- `prep.py` reads the GHSL rasters onto the 2 km grid
- `corridors.py` finds and measures the corridors
- `render_day9c.py` draws the world map and the same-scale panel

Original post on LinkedIn: [Day 9, Urban-rural](https://www.linkedin.com/feed/update/urn:li:activity:7525607632250998784/)

© Elias Omondi, 2026
