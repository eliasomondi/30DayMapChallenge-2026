# Day 8: Utopia

**Africa Fully Lit**

![Africa at night in 2030, with every settlement given electricity](africa-fully-lit-2030.jpg)

▶ [Watch the film (MP4, 79 s)](africa-fully-lit.mp4)

The picture at the start of this film was taken from space in 2030, on a night when the whole of Africa finally had power. No satellite has flown that far ahead yet, of course, but I wanted to see that night badly enough to build it. About 566 million people in sub-Saharan Africa had no electricity in 2023, roughly 85% of everyone on Earth without a connection.

Thomas More's utopia was a place that could never be found on a map. I think this one could become an actual night-time picture within the next decade. Mission 300, run by the World Bank and the African Development Bank, aims to connect 300 million Africans by 2030, about half the gap.

## How I made it

In another life I built GIS data for Kenya's national power company, so the middle of the film plays back Kenya's own change in satellite night lights, from about 38% of people with electricity in 2012 to about 77% in 2024.

For 2030, the continent is split into 1 km squares. Each square gets a 2030 population from the GHSL projections, and the squares where VIIRS saw no light at night in 2025 are marked dark. Many homes there have some power, from a solar lamp to a grid connection without street lights, but too faint or switched off when the satellite passes at about 1:30 a.m. About 800 million people will live in those dark squares by 2030, more than today's official figure because of population growth and because the satellite counts some connected homes as dark, so read it as an upper bound.

Each dark square then gets the cheapest of three options, loosely following OnSSET, the open-source model behind the World Bank's electrification platform: grid extension close to the network, mini-grids where people cluster beyond its reach and stand-alone solar for everyone else. Mine weighs only distance to the grid and how many people live nearby. The split comes out at about 45% grid, 9% mini-grids and 46% solar. Brightness in 2030 is learned from Africa's well-lit countries (Egypt, Morocco, Algeria, Tunisia, South Africa and others), by settlement size, local density and roads, with the brightest new lights on places expected to grow from villages into towns. The blue lines are mapped power lines from OpenStreetMap, and the fainter ones are gridfinder's predicted lines, re-routed along roads.

## Data

- Night lights: [VIIRS nighttime lights](https://eogdata.mines.edu/products/vnl/), Earth Observation Group, Colorado School of Mines
- Population and settlements: [GHSL](https://human-settlement.emergency.copernicus.eu) (European Commission JRC)
- Power lines: [OpenStreetMap](https://www.openstreetmap.org) and [gridfinder](https://gridfinder.org)
- Least-cost method, loosely: [OnSSET](https://www.onsset.org)

## Files

- [`africa-fully-lit.mp4`](africa-fully-lit.mp4), the film as posted
- [`africa-fully-lit-2030.jpg`](africa-fully-lit-2030.jpg), the closing frame

## Scripts

The film was made in segments, then joined with `build.sh`.

- `mosaic.py`, `analyze.py` and `grid_v2.py` build the 1 km grid of today's light and the dark population
- `model.py` learns 2030 brightness from the well-lit countries, `route.py` routes the modelled lines along roads
- `seq.py`, `common.py` and `cam.py` hold the shared layers and camera moves
- `seg_a.py`, `kenya_test.py`, `cont.py`, `fly.py`, `site.py`, `seg_c.py` and `seg_d.py` draw the segments
- `render_v3.py` draws the still poster version

Original post on LinkedIn: [Day 8, Utopia](https://www.linkedin.com/feed/update/urn:li:activity:7525511173878738945/)

© Elias Omondi, 2026
