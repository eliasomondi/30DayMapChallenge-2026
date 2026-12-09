# Day 22: Projections

**Dymaxion World**

![The world's night lights in 2023 on a Dymaxion-style map](dymaxion-world.png)

▶ [Watch the globe unfold (MP4, 16 s)](dymaxion-world.mp4)

Map projections are a big deal. The Earth's sea-level shape, the geoid, is lumpy, so we smooth it into a slightly squashed ellipsoid, and for a world map it is sometimes rounded off into a plain sphere. Then comes the hard part, because you cannot peel the skin off a sphere and lay it flat without stretching or tearing it somewhere, so a projection is a choice about where the damage goes.

Buckminster Fuller, the American architect who made the geodesic dome famous, wanted a world map with no right way up. In 1943 he published one in *Life* magazine. He set the globe inside an icosahedron, a solid with twenty triangle faces, then unfolded it along cuts that run almost entirely through the ocean, so the continents stay nearly in one piece. The animation does the same: it starts from the globe, wraps it in triangles and lays them out flat, with the world's night lights from 2023 on top.

## How I made it

The icosahedron sits where Fuller placed it, using the vertex positions published by Robert W. Gray. Each face is filled with a gnomonic projection, the view of the sphere from the centre of the Earth onto the face's flat plane, which keeps every great circle straight. Fuller used his own maths to flatten each triangle, so strictly this is a Dymaxion-style map. The triangles are then laid out the way Fuller laid them out.

The film has three moves. The globe turns, with the icosahedron's edges drawn on it as great circles. It then flattens, with every face easing from the curved sphere to its flat triangle. Finally the twenty faces travel to their places in the flat map, one ring of neighbours after another outward from the middle, each turning as a rigid piece. Land is from Natural Earth and the lights from NOAA's VIIRS annual composite for 2023, both sampled straight onto each face.

## Data

- Night lights: [VIIRS annual night lights 2023](https://developers.google.com/earth-engine/datasets/catalog/NOAA_VIIRS_DNB_ANNUAL_V22), Earth Observation Group, Colorado School of Mines
- Land: [Natural Earth](https://www.naturalearthdata.com) 1:50m
- Icosahedron orientation: Robert W. Gray, *Exact Transformation Equations for Fuller's World Map* (1995)

## Files

- [`dymaxion-world.mp4`](dymaxion-world.mp4), the video as posted
- [`dymaxion-world.png`](dymaxion-world.png), the final frame

## Scripts

- `nightlights_export.js` exports the night-lights texture from Earth Engine
- `dymaxion.py` builds the faces, the flattening and the unfolding, and writes the video (`python dymaxion.py still` for the final frame only)

`dymaxion.py` was rebuilt after the original working files were lost. Its final frame lines up triangle for triangle with the posted one, though the globe's opening turn differs a little from the posted film.

Original post on LinkedIn: [Day 22, Projections](https://www.linkedin.com/feed/update/urn:li:activity:7530633849798627328/)

© Elias Omondi, 2026
