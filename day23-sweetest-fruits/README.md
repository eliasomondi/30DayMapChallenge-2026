# Day 23: Taste

**Africa's sweetest fruits**

![Records of four sweet-protein fruits over West and Central Africa's forests](africas-sweetest-fruits.png)

In the forests of Gabon and Cameroon grows a small red berry that people call j'oublie, French for "I forget", from an old saying that a baby who tastes it forgets its mother's milk. Its sweetness comes from a protein called brazzein, between 500 and 2,000 times sweeter than sugar. The berry, better known as oubli, is one of four fruits on this map, all growing wild mainly in the forests of West and Central Africa. Katemfe carries thaumatin, about 3,000 times sweeter than sugar, and the serendipity berry carries monellin, which is about as sweet. The miracle berry tastes of very little on its own, but its protein, miraculin, makes anything sour you eat afterwards taste sweet, so a lemon starts to taste like lemonade.

Food companies have chased these proteins as sugar substitutes for decades, and some now grow them in yeast so they no longer need the fruit at all. The plants themselves still grow wild mainly here.

## How I made it

The dots are GBIF records, plant sightings and dried herbarium specimens from museums, universities and naturalists. The oldest is a sprig of oubli collected in 1896 at Coquilhatville, now Mbandaka in DR Congo. The thick blue cluster in southern Benin comes from one survey in 2013 that logged more than two hundred miracle berry plants. Places nobody has surveyed are empty on the map, even where the fruit grows.

The forest layer is MODIS tree cover for 2025, averaged from 250 m to 1 km and drawn in layered greens. The Congo Basin is still a deep block of green, while along the West African coast many of these records now sit among farms and towns. The relief was ray-traced in Blender from SRTM elevation with a low sun from the north-west, then blended under the forest with the contrast lifted.

## Data

- Fruit records: [GBIF](https://www.gbif.org), *Pentadiplandra brazzeana* (oubli), *Thaumatococcus daniellii* (katemfe), *Dioscoreophyllum cumminsii* (serendipity berry) and *Synsepalum dulcificum* (miracle berry)
- Tree cover: [MODIS Vegetation Continuous Fields, MOD44B](https://developers.google.com/earth-engine/datasets/catalog/MODIS_061_MOD44B), 2025
- Relief: SRTM, NASA
- Coastlines and countries: [Natural Earth](https://www.naturalearthdata.com)

## Files

- [`africas-sweetest-fruits.png`](africas-sweetest-fruits.png), the map as posted, 2400 × 1200

## Scripts

- `blender_relief.py` renders the shaded relief in Blender
- `render2.py` draws the forest, the relief, the records and the legend

Original post on LinkedIn: [Day 23, Taste](https://www.linkedin.com/feed/update/urn:li:activity:7530914819345076225/)

© Elias Omondi, 2026
