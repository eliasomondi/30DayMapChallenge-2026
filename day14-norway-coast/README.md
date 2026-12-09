# Day 14: Borgesian map

**How long is Norway's coast?**

![Norway's mainland coast measured with a 100 m ruler](how-long-is-norways-coast.png)

▶ [Watch the ruler shrink (MP4, 31 s)](how-long-is-norways-coast.mp4)

In 2011 Norway's coastline grew by 17,634 km without a single rock moving. Kartverket, the national mapping agency, remeasured it on more detailed charts and maps, and the official length went from 83,281 km to 100,915 km.

I measured the mainland coast the old way, walking a pair of dividers along the shoreline. With the dividers set 200 km apart the coast comes out at 2,333 km. Shrink them to 100 m and it becomes 24,216 km, ten times longer, and the curve in the corner of the video is still climbing when the ruler runs out. This is the coastline paradox, made famous by Benoit Mandelbrot's 1967 paper asking how long the coast of Britain is. Borges wrote a one-paragraph story about cartographers who drew a map of the empire at the size of the empire, and a coastline only gets a final length on a map like that. Any coastline figure tells you about the coast and about the ruler used to measure it.

## How I made it

The shoreline is the Global Shoreline Vector, traced from 30 m Landsat imagery. I joined its mainland pieces into one line, kept the stretch that belongs to Norway, and walked it with dividers of 200, 100, 50, 20, 10, 5, 2, 1, 0.5, 0.2 and 0.1 km. Each walk steps from the last point to the next place where the shoreline sits exactly one ruler length away, and the length is the number of steps times the ruler. The camera zooms into a fjord as the ruler shrinks, over a soft shaded-relief base made from the Copernicus DEM.

Islands are left out of my count. I found 26,774 Norwegian islands in the same data, but most of the country's islets and skerries are narrower than a 30 m pixel and vanish into the water. Kartverket's figure includes the islands, which is why it sits so far above mine.

## Data

- Shoreline: Global Shoreline Vector, Sayre et al. (2019), *A new 30 meter resolution global shoreline vector and associated global islands database*, Journal of Operational Oceanography
- Official figures: [Kartverket](https://www.kartverket.no) and Statistics Norway
- Relief: [Copernicus DEM](https://registry.opendata.aws/copernicus-dem/)

## Files

- [`how-long-is-norways-coast.mp4`](how-long-is-norways-coast.mp4), the video as posted
- [`how-long-is-norways-coast.png`](how-long-is-norways-coast.png), the last frame
- [`scripts/ruler_lengths_km.json`](scripts/ruler_lengths_km.json), the length measured with each ruler

## Scripts

- `mainland.py` and `build_coast.py` build Norway's mainland coastline, `islands.py` counts the islands
- `divider.py` walks a line with a pair of dividers
- `style.py` makes the shaded relief, `coast_atlas.py` and `coast_anim.py` draw the frames

Original post on LinkedIn: [Day 14, Borgesian map](https://www.linkedin.com/feed/update/urn:li:activity:7527302937463889920/)

© Elias Omondi, 2026
