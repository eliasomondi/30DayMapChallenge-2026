# Day 25: Is this a map?

**Mount Kenya in a tree**

![Mount Kenya's contours drawn as the rings of a tree trunk](mount-kenya-in-a-tree.jpg)

A lot of my work is with people who plant trees on mountains (mostly hills and escarpments, but allow me the poetry), so for this one I turned it around and planted a mountain in a tree.

Seen from above, Mount Kenya's contour lines become the rings of a tree trunk, 62 of them at 50 m steps of height, out to 26 km from the summit. The lowest ring sits at 1,950 m and the highest at 5,000 m. Batian climbs another 199 m to 5,199 m, a sharp rock tip that gets averaged away by the 90 m grid, and it sits where the pith, the tree's centre, would be. The valleys running down from the summit show up as the dark streaks you'd find in wood.

## How I made it

The heights are the Copernicus 90 m elevation model, lightly smoothed with a Gaussian filter so the rings flow like grain. The slice is a circle 26 km in radius centred on Batian. For each pixel in it the script reads the height and measures how far it is from the nearest 50 m step, scaled by the local slope, so every ring line comes out the same width whether the ground is steep or gentle. A ragged bark edge wraps the slice.

## Data

- Elevation: [Copernicus DEM GLO-90](https://registry.opendata.aws/copernicus-dem/)

## Files

- [`mount-kenya-in-a-tree.jpg`](mount-kenya-in-a-tree.jpg), the map as posted, 1920 × 2400

## Scripts

- `rings.py` cuts the slice, draws the rings and the bark and writes the map
- `fit.py` is a small helper that compares the drawn ring lines with the 50 m steps

Original post on LinkedIn: [Day 25, Is this a map?](https://www.linkedin.com/feed/update/urn:li:activity:7531326280219389952/)

© Elias Omondi, 2026
