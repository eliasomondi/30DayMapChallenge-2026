# Day 10: Prompting only

**Deep forest**

![Deep forest](deep_forest.png)

This, for me, was peak agentic GIS. Day 10 was prompt only, so no hands on the data. I went for a one-shot: the prompt is printed at the bottom of the map, word for word, and Claude Opus 5.5 took that single prompt and worked for about two and a half hours, most of it waiting on Google Earth Engine to finish the global forest calculations, before handing back the finished map.

Deep forest is forest more than 5 km from any clearing, road or edge. That interior keeps its own damp climate, and it is the part that hunters, fire and drying winds reach last. In 2000 the world had about 5.9 million km² of it, and by 2024 only 2.6 million km² was left. Forest area as a whole fell 15% over those years, while deep forest fell 57%. A road and a scatter of small farms can leave most of the trees standing and still turn the whole interior into edge, as the panels show. In the central Congo Basin, one 400 km square held 147,000 km² of deep forest in 2000 and 22,000 km² in 2024.

## How it was made

I used Claude Opus 5.5 at medium effort in the Claude desktop app, connected to my Google Drive and to the files on my laptop. The app runs its own browser, in which I am signed into Earth Engine, so it found the Hansen forest datasets there and ran the analysis. Earth Engine sent each region's result to my Drive, and Claude pulled the files into my folders, stitched them into one global grid and drew the map.

Forest is land with at least 30% tree cover in 2000, read on a 240 m grid from every second Hansen pixel, and 2024 forest is that minus all loss to 2024. A cell counts as an edge when at least a tenth of it is open or cleared and it belongs to an opening about 1 km or more across. Water is not counted as an edge, and northern forests barely show up because bogs, rock and thin tree cover count as natural edges. Hansen picks up small clearings better in recent years, which may inflate part of the decline. Three quarters of the deep forest left today is in tropical South America.

## Download

- [PNG, full resolution (4800 × 6000)](deep_forest.png)

## Data and method

- Forest and forest loss: Hansen and others, [Global Forest Change 2000 to 2024](https://developers.google.com/earth-engine/datasets/catalog/UMD_hansen_global_forest_change_2024_v1_12) (University of Maryland), v1.12
- Coastlines: [Natural Earth](https://www.naturalearthdata.com)

## Scripts

- `earth_engine_deep_forest_regions.js` computes deep forest in 2000 and 2024, region by region, and exports to Drive
- `earth_engine_deep_forest_panels.js` does the same at full detail for the close-up panels
- `assemble.py` mosaics the regions into one global grid, `pick_panels.py` finds the windows that lost the most
- `worldmap.py` and `render.py` draw the map

Original post on LinkedIn: [Day 10, Prompting only](https://www.linkedin.com/feed/update/urn:li:activity:7525886652062470144/)

© Elias Omondi, 2026
