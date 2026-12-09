# Day 26: Water

**Great Salt Lake and Lake Bonneville**

![Great Salt Lake in true colour inside the outline of ancient Lake Bonneville](great-salt-lake-and-lake-bonneville.jpg)

The rust and blue-green patch near the top of this map is Great Salt Lake in true colour, as the Sentinel-2 satellites saw it on a clear summer day. A railway causeway runs straight across it and splits it in two. Water still crosses between the halves, seeping through the rock fill and flowing through gaps cut into the causeway, one of which Utah adjusts to manage the salt on each side. All three of its main rivers, the Bear, the Weber and the Jordan, flow into the south arm, which averages about 12 to 15% salt and holds its blue-green. The north arm gets most of its water through the causeway and loses it to the sun, and at 26 to 30% salt it is about as salty as water can get. Only salt-loving microbes live there, and they turn it pink, which from space shows as this deep rust.

The pale blue around it is the ghost of Lake Bonneville, which once filled this whole basin: about 51,800 km² of water, more than 300 m deep, with the mountain ranges of western Utah standing in it as islands. Its old beaches still run along the mountains above Salt Lake City as flat benches, and at its highest it spilled over a pass in Idaho into the Snake River and on to the Pacific. The geologist G. K. Gilbert traced its shorelines on horseback and named it after Captain Benjamin Bonneville, an army officer and explorer of the American West.

## How I made it

The lake is a Sentinel-2 true-colour scene from 27 August 2024, placed on a 120 m grid in UTM zone 12N. The old shoreline is the Historic Lake Bonneville layer mapped by Christine Chen and Adam Maloof and shared by the Utah Geospatial Resource Center, drawn as a pale cool wash over the old lake floor with a fine line along the shore. The relief covers 480 by 600 km and was ray-traced in Blender at true scale, with no vertical exaggeration. The land is a warm taupe so the shading carries the mountains.

## Data

- Lake: [Sentinel-2](https://developers.google.com/earth-engine/datasets/catalog/COPERNICUS_S2_SR_HARMONIZED) surface reflectance, 27 August 2024
- Lake Bonneville: Chen and Maloof, Historic Lake Bonneville, [Utah Geospatial Resource Center](https://gis.utah.gov)
- Relief: satellite elevation data, rendered in [Blender](https://www.blender.org)

## Files

- [`great-salt-lake-and-lake-bonneville.jpg`](great-salt-lake-and-lake-bonneville.jpg), the map as posted, 2400 × 3000

## Scripts

- `layers.py` builds the lake colour layer and the Bonneville layer on the relief grid
- `blender_relief26.py` renders the relief in Blender
- `compose.py` puts the land, the old lake, the new lake and the labels together

Original post on LinkedIn: [Day 26, Water](https://www.linkedin.com/feed/update/urn:li:activity:7531743326371454976/)

© Elias Omondi, 2026
