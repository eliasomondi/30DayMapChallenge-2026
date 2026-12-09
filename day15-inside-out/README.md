# Day 15: Inside out

**Share of plant carbon held underground**

![The share of living plant carbon held in roots](share-underground.png)

▶ [Watch the swipe map (MP4, 28 s)](share-underground.mp4)

In the steppe of Kazakhstan about 81% of the carbon held in living plants sits underground in their roots. In the Congo Basin, the Amazon and Borneo the figure is closer to 19%, because rainforests put most of their carbon into trunks and branches you can see. The swipe map opens on the familiar picture of carbon above ground, with the rainforests as dark green giants, and as the handle moves it turns each place inside out. The rainforests go pale, while the steppes of Central Asia and Mongolia, the Australian outback, the Kalahari at 71% and the savanna belt from the Sahel to the Serengeti come out dark. Across the whole dataset, roots hold about 30% of the carbon in living plants.

The map shows a share. A hectare of Congo rainforest still holds about ten times more carbon in its roots than a hectare of Kazakh steppe, because it holds so much more carbon overall. The steppe simply keeps a bigger part of its smaller store underground.

## How I made it

The data is the Spawn et al. (2020) global maps of above- and below-ground biomass carbon for 2010, which I read through Google Earth Engine. I picked it because it maps roots the same way across forests, grasslands, croplands and tundra. Roots cannot be seen from orbit, so the below-ground layer is modelled from the above-ground maps with root-to-shoot relationships fitted to field measurements for each kind of vegetation. It covers living roots only. Grassland soils hold far more carbon than the roots, so the full underground store in these dry places is bigger still.

The share is below-ground carbon divided by the total, on an Equal Earth projection. Places with under 1.5 tonnes of plant carbon per hectare, mostly deserts and ice, stay grey, since a share means little there, and the percentages written on the map are averages over roughly 200 km around each label. The video sweeps the handle across the world, then across Africa.

## Data

- Spawn, S.A., Sullivan, C.C., Lark, T.J. and Gibbs, H.K. (2020), *Harmonized global maps of above and belowground biomass carbon density in the year 2010*, Scientific Data, via NASA ORNL DAAC and [Earth Engine](https://developers.google.com/earth-engine/datasets/catalog/NASA_ORNL_biomass_carbon_density_v1)
- Coastlines: [Natural Earth](https://www.naturalearthdata.com)

## Files

- [`share-underground.mp4`](share-underground.mp4), the video as posted
- [`share-underground.png`](share-underground.png), the world share map

## Scripts

- `render.py` builds the above-ground and share layers on the Equal Earth grid
- `legend.py` draws the two legends
- `slider.py` draws the swipe frames

Original post on LinkedIn: [Day 15, Inside out](https://www.linkedin.com/feed/update/urn:li:activity:7528008637487878144/)

© Elias Omondi, 2026
