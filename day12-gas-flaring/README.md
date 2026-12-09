# Day 12: Power

**Global gas flaring, 2012–2025**

![Gas flares around the world in 2025, with close-ups of Basra and Khuzestan, the Niger Delta and Eastern Siberia](global-gas-flaring.png)

▶ [Watch the flares change year by year (MP4, 26 s)](global-gas-flaring.mp4)

The oil fields where southern Iraq meets Iran glow like a great city from space at night. The light comes from gas flares, where oil fields burn off the gas that rises with the oil. Inside one 500 km square around Basra and Khuzestan they burned 42 billion cubic metres of gas in 2025, about a quarter of all the gas flared on Earth. Worldwide, 167 billion cubic metres went up in flames last year, close to what the whole of Africa uses in a year according to the World Bank, and worth about US$54 billion.

Some flaring is needed for safety, but most of it is routine, because capturing the gas costs more than setting it alight. It can be pumped back underground, piped to power plants and homes or used to run the field itself. Over the years on the map, flaring in eastern Siberia grew almost fivefold as new fields came online, the Niger Delta eased from 10 to 7 billion cubic metres, and Kazakhstan, after banning routine flaring and fining companies that broke the ban, cut its flaring by 87% since 2012.

## How I made it

The World Bank's Global Flaring and Methane Reduction Partnership publishes a volume estimate for every individual flare site from 2012 to 2025, built from VIIRS satellite measurements of each flare's heat by the Earth Observation Group at the Colorado School of Mines. Each site is a circle sized by the gas it burned that year, with a slight flicker so the flames read as flames. The video steps through the years with the world total in a bar along the bottom, and the three close-ups use the same scale, 500 km across, so their sizes compare directly.

## Data

- [World Bank Global Gas Flaring data](https://www.worldbank.org/en/programs/gasflaringreduction/global-flaring-data), flare volume estimates by flare location, 2012 to 2025, from VIIRS ([Earth Observation Group](https://eogdata.mines.edu/products/vnf/))
- Countries: [Natural Earth](https://www.naturalearthdata.com)

## Files

- [`global-gas-flaring.mp4`](global-gas-flaring.mp4), the video as posted
- [`global-gas-flaring.png`](global-gas-flaring.png), the 2025 still, 2400 × 3000

## Scripts

- `flares.py` reads the World Bank spreadsheet, draws the map, the close-ups and the yearly bar, and writes both the video and the still

Original post on LinkedIn: [Day 12, Power](https://www.linkedin.com/feed/update/urn:li:activity:7526620240567414784/)

© Elias Omondi, 2026
