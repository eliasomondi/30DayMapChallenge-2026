# Day 29: Raster

**The braided rivers of Skeiðarársandur, Iceland**

![Meltwater braids across Skeiðarársandur, southern Iceland](braided-rivers-skeidararsandur.jpg)

Below the Skeiðarárjökull glacier in southern Iceland (a proper mouthful), meltwater spills across a plain of black volcanic sand and splits into hundreds of braids that part and rejoin on their way to the sea. From up here they look like brushwork. Look up the photos taken from the ground too, they're just as stunning.

Geologists call a plain like this a sandur, an Icelandic word now used the world over, and this one is among the largest anywhere. The braids shift from one summer to the next as the rivers drop their load of sand and gravel and find new ways around it.

## How I made it

The colour is a median of 25 Sentinel-2 images from July to September 2025, every scene over the sandur with less than 44% cloud, with the remaining cloud and shadow masked out pixel by pixel. The median clears away most of the cloud and leaves the summer surface. The relief is ÍslandsDEM, Iceland's national 10 m elevation model, turned into a hillshade and multiplied gently into the colour, so the moraines and the glacier tongue stand up out of the flat sandur. A touch of local contrast (CLAHE on the lightness channel only) then brings out the thinnest braids without changing the colours. The map keeps only what it needs: the title, a small north arrow and a scale bar.

## Data

- Imagery: [Sentinel-2](https://developers.google.com/earth-engine/datasets/catalog/COPERNICUS_S2_SR_HARMONIZED), Copernicus, July to September 2025
- Elevation: ÍslandsDEM v1, 10 m, the national elevation model of Iceland

## Files

- [`braided-rivers-skeidararsandur.jpg`](braided-rivers-skeidararsandur.jpg), the map as posted, 2400 × 3000

## Scripts

- `day29_sentinel2_composite.js` makes the summer median and the ÍslandsDEM hillshade in Earth Engine
- `day29_enhance_iceland.py` blends the ÍslandsDEM hillshade into the colour and adds local contrast
- `day29_compose_closeups.py` lays out the map with the title, north arrow and scale bar

Original post on LinkedIn: [Day 29, Raster](https://www.linkedin.com/feed/update/urn:li:activity:7533094600446676992/)

© Elias Omondi, 2026
