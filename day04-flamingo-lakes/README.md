# Day 4: Clusters

**The flamingo lakes**

![Sightings of the Lesser Flamingo, 1990 to 2025, clustered on the soda lakes of Kenya and Tanzania](the-flamingo-lakes.png)

On any given morning somewhere in the Rift, a lake is turning pink at its edges. Lesser flamingos wade through it with their heads upside down, sieving the water for the blue-green algae that gives them their colour. That algae thrives in hot, salty soda lakes where little else lives, so the birds gather on a short chain of them from Kenya into Tanzania.

Lake Bogoria stands out, with a typical flock of about a thousand birds per sighting. Nakuru and Ngorongoro get the most visitors, so they collect the most sightings, while Lake Natron, where most of East Africa's lesser flamingos hatch, has only a couple of hundred because so few people make the trip. Go early, and log what you see. Those sightings are how a map like this gets made.

## How I made it

I took 13,225 GBIF records of the Lesser Flamingo (*Phoeniconaias minor*) logged between 1990 and 2025, most of them from eBird, and grouped them wherever they sat within 7 km of one another, keeping clusters of at least 20 sightings. The clusters fall almost exactly on the lakes. Each dot is a 500 m patch of ground, sized by how many sightings were logged there, and under each lake's name is the number of sightings and the typical flock size people reported.

Each lake portrait is drawn at its own scale, from 13 km across at the Momella lakes to 60 km at Natron, with water from the JRC Global Surface Water map and soft relief from SRTM.

## Data

- Sightings: [GBIF](https://www.gbif.org) occurrence records, mostly from [eBird](https://ebird.org), 1990 to 2025
- Lake outlines: [JRC Global Surface Water](https://global-surface-water.appspot.com)
- Terrain: SRTM, NASA

## Files

- [`the-flamingo-lakes.png`](the-flamingo-lakes.png), the map as posted, 1080 × 1350

## Scripts

- `download_day4_browser.js` notes the downloads made in the browser
- `flamingo.py` clusters the sightings and draws the lake portraits

Original post on LinkedIn: [Day 4, Clusters](https://www.linkedin.com/feed/update/urn:li:activity:7523783889845235712/)

© Elias Omondi, 2026
