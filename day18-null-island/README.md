# Day 18: Null

**Biodiversity lost at sea**

![Records of plants and animals that landed at 0° latitude, 0° longitude](null-island.png)

There's a busy island in the Gulf of Guinea that holds 1,431,656 records of plants and animals (as of 18 November 2026), and it doesn't exist. It sits at 0° latitude, 0° longitude, where there is only open sea. Mapmakers call it Null Island, because it's where data lands when its true location goes missing and the software fills in zeros.

Brazil has sent the most records there, 401,026, much of it from one herbarium, followed by Spain at 214,423, mostly from a bird-ringing scheme. Among the stranded records are 147,065 rice plants, 518 bearded dragons, 39 roe deer and 3 lions, all floating together a few hundred kilometres off the coast of Ghana. None of this is a scandal, since GBIF flags these records and careful users filter them out. It's a nice reminder that a missing value has to go somewhere on a map, even if that's the open sea.

## How I made it

I asked GBIF for every occurrence record with coordinates of exactly 0, 0 and counted them by the country the record says it came from, which GBIF keeps separately from the coordinates. Each line on the map runs from that country to Null Island, with its weight set by the number of records, so the arcs bunch up into a fan over the Atlantic. The map was drawn a few days before posting, so on the day I refreshed the counts and updated the numbers on the map to the totals of 18 November.

Robert Mesibov wrote a short note on the GBIF community forum about the oddities in this pile. In the replies, David Shorthouse noted that Null Island appears richly biodiverse, with a history of rampant parachute science, and proposed holding a future TDWG meeting there to work out best practices for data repatriation in situ.

## Data

- Occurrence records: [GBIF](https://www.gbif.org), records at 0° latitude, 0° longitude, counted on 18 November 2026
- Land and countries: [Natural Earth](https://www.naturalearthdata.com)

## Files

- [`null-island.png`](null-island.png), the map as posted, 3000 × 1600

## Scripts

- `nullisland.py` draws the map from the GBIF counts
- `upd.py` writes the refreshed counts of 18 November onto the finished map

Original post on LinkedIn: [Day 18, Null](https://www.linkedin.com/feed/update/urn:li:activity:7528808307294384129/)

© Elias Omondi, 2026
