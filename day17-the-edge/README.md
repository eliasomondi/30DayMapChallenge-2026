# Day 17: Light and dark

**Edge**

![The edge of the Uru-Eu-Wau-Wau Indigenous Territory, Rondônia, Brazil](the-edge-of-uru-eu-wau-wau.png)

This is one corner of the Uru-Eu-Wau-Wau Indigenous Territory in Rondônia, Brazil. The forest is the textured grey, like poured concrete catching the light, and it stops at a ruler-drawn edge. Past that edge the ground turns black, cut into rectangles and fishbone roads, with a few islands of trees left in the fields. The roads arrived in the 1970s and 80s and the farms pressed right up to the boundary. Inside the stretch I mapped, less than 1% of the forest has been lost since 2001. Just outside, 57% of it is gone. The canopy averages about 18 m inside and 3 m outside, where most of the land is now pasture.

The forest is lived in. Around 200 Uru-Eu-Wau-Wau people and their neighbours call its 1.8 million hectares home. They grow cassava in small gardens the forest soon takes back, and they hunt, fish and gather Brazil nuts, which leaves almost no lasting mark on the canopy. The big clearings come from outside, through illegal mining, arson, land grabbing and the theft of nuts and felling of nut trees. The forest is still standing on one side of that line because people chose to defend it. Alex Pritz's 2022 documentary *The Territory* follows the Uru-Eu-Wau-Wau and the young leader Bitaté as they patrol this edge, and it is worth watching with this map in mind.

## How I made it

The map is drawn from the Meta and WRI 1 m global canopy height map, seen from straight above in dark mode. Trees taller than 13 m show as a textured grey surface lit by a low sun, trees between 5 and 13 m fade in, and anything under about 5 m stays black, so pasture and fields read as darkness. The forest loss figures come from Hansen's Global Forest Change for 2001 to 2024, measured separately inside and outside the territory boundary from the World Database on Protected Areas, and the canopy averages are taken from the same height map on each side.

## Data

- Canopy height: Meta and WRI, [High Resolution 1m Global Canopy Height Maps](https://registry.opendata.aws/dataforgood-fb-forests/)
- Forest loss: Hansen and others, [Global Forest Change 2001 to 2024](https://developers.google.com/earth-engine/datasets/catalog/UMD_hansen_global_forest_change_2024_v1_12)
- Territory boundary: [World Database on Protected Areas](https://www.protectedplanet.net)

## Files

- [`the-edge-of-uru-eu-wau-wau.png`](the-edge-of-uru-eu-wau-wau.png), the map as posted, 2160 × 2700

## Scripts

- `render_v2.py` shades the canopy heights into the textured surface and draws the map

Original post on LinkedIn: [Day 17, Light and dark](https://www.linkedin.com/feed/update/urn:li:activity:7528388535356198912/)

© Elias Omondi, 2026
