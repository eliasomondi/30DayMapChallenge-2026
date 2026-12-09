# Day 6: Vintage

**The Great Rift Valley, from Naivasha to Baringo**

![The Great Rift Valley from Naivasha to Baringo, drawn in hachures](the-rift-in-hachures.jpg)

This vintage map is a gift to the restoration champions across Africa who work to bring degraded land back to life, and to my colleagues at World Resources Institute who work alongside them. It shows a stretch of the Great Rift Valley from Lake Naivasha in the south to Lake Baringo in the north, part of the Greater Rift Valley landscape where restoration champions plant trees in its most degraded corners.

Before contour lines, this is how surveyors drew hills. Hachuring shades each slope with short pen strokes that run straight down it, heavier where the ground is steeper. From the top of the Mau to the shore of Lake Nakuru the ground drops 1,280 m, and you can follow the hachures down that whole descent. The Kerio Valley in the north-west and the Aberdares in the south-east carry some of the darkest ink on the sheet.

## How I made it

The heights are from the Copernicus GLO-30 elevation model (30 m), reprojected to UTM zone 37S. From the slope and aspect of the ground, the script lays down strokes in the style of Lehmann's hachures: each stroke follows the line of steepest descent and gets heavier where the slope is steeper. The lakes are from OpenStreetMap, filled in a flat grey-blue the way old survey sheets did water.

The sheet itself, with its border, title cartouche, scale and locator inset, is set to look engraved, on a warm paper tone. A small second script added the final touches: the sign-off, a larger north needle and the Kenya locator.

## Data

- Elevation: [Copernicus DEM GLO-30](https://registry.opendata.aws/copernicus-dem/)
- Lakes: [OpenStreetMap](https://www.openstreetmap.org) through the Overpass API

## Files

- [`the-rift-in-hachures.jpg`](the-rift-in-hachures.jpg), the map as posted, 2400 × 3000

## Scripts

- `download_day6_browser.js` notes the elevation tiles and the Overpass query
- `hachures.py` draws the hachures and the sheet
- `edit6.py` adds the sign-off, the north needle and the locator inset

Original post on LinkedIn: [Day 6, Vintage](https://www.linkedin.com/feed/update/urn:li:activity:7524394930593771520/)

© Elias Omondi, 2026
