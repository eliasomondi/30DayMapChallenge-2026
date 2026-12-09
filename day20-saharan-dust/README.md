# Day 20: Hexagons

**Saharan dust over the Atlantic, 2020**

![Saharan dust crossing the Atlantic on 19 June 2020](saharan-dust-19-june.png)

▶ [Watch the year of dust (MP4, 34 s)](saharan-dust-2020.mp4)

The Sahara and the Amazon sit on opposite sides of an ocean, yet some of the desert ends up in the rainforest. Wind lifts around 182 million tonnes of dust off the Sahara in an average year and carries it out over the Atlantic, and about 27.7 million tonnes settle over the Amazon basin, according to measurements from NASA's CALIPSO satellite. Much of it starts in the Bodélé Depression in Chad, the bed of an ancient lake. In January and February the plume heads south-west towards South America, which is when most of the dust reaches the Amazon, and in summer it arcs north towards the Caribbean. The thickest stretch of 2020 came between 17 and 21 June, when a single plume reached right across the ocean.

Scientists still debate how much this dust does for the forest. Most of that is about phosphorus, a nutrient Amazon soils are short of. NASA estimates the dust delivers about 22,000 tonnes of phosphorus a year, roughly what the forest loses to rain and flooding, while others point out that only a small share of it dissolves in a form plants can use and that smoke from fires in southern Africa may supply more of the usable kind. The journey itself shows up plainly from space.

## How I made it

The dust comes from NASA's MERRA-2, which combines satellite observations with a weather model to estimate the dust in the air over every point. I took the dust aerosol optical thickness, averaged to one value per day for 2020, over 100°W to 45°E and 25°S to 45°N. That grid is binned into hexagons about 140 km wide (1.25° across), and each hexagon glows brighter as the dust above it thickens. The video normally spends 0.075 seconds on each day and eases down to 0.6 seconds a day over 17 to 21 June, so you can watch the plume cross. A last pass cleans up stray bright pixels around the text.

## Data

- Dust: [MERRA-2](https://gmao.gsfc.nasa.gov/reanalysis/MERRA-2/), NASA Global Modeling and Assimilation Office, dust extinction aerosol optical thickness, 2020
- Dust amounts: Yu, H. and others (2015), *The fertilizing role of African dust in the Amazon rainforest: A first multiyear assessment based on data from CALIPSO*, Geophysical Research Letters
- Land: [Natural Earth](https://www.naturalearthdata.com)

## Files

- [`saharan-dust-2020.mp4`](saharan-dust-2020.mp4), the video as posted
- [`saharan-dust-19-june.png`](saharan-dust-19-june.png), the frame for 19 June

## Scripts

- `render.py` bins the daily dust into hexagons and draws a frame
- `par.py` sets the pacing and renders the frames
- `day20_fix_pinholes.py` cleans stray bright pixels in the finished video

Original post on LinkedIn: [Day 20, Hexagons](https://www.linkedin.com/feed/update/urn:li:activity:7529589930117820417/)

© Elias Omondi, 2026
