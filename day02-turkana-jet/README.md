# Day 2: Lines

**The Turkana jet**

![The Turkana jet, mean wind 100 m above the ground at 3 a.m. in July 2025](turkana-jet.jpg)

▶ [Watch the map (MP4, 14 s)](turkana-jet.mp4)

Lake Turkana sits in hot volcanic country in northern Kenya, and the wind over it hardly lets up. The Turkana jet is a river of air squeezed between the Ethiopian Highlands and the East African Highlands, and it blows hardest at night. It is the reason one of Africa's largest wind farms stands on the lake's south-eastern shore at Loiyangalani.

At 3 a.m. in July 2025 the wind 100 m above the ground in the Turkana gap averaged 7.3 m/s and reached about 11.8 m/s (roughly 42 km/h) at its strongest, while the same spot managed under 5 m/s at 3 in the afternoon. The bright streaks follow that night flow as it comes in off the Indian Ocean, fed by the Somali jet, and pours through the gap towards South Sudan.

## How I made it

I took ERA5 wind at 100 m from the Open-Meteo archive on a half-degree grid from 4°S to 12°N and 30°E to 46°E, for every hour of July 2025, and averaged the 00 UTC hour (3 a.m. in Kenya) over all 31 nights. Wind direction and speed were turned into east and north components, so the field is the typical July night and not any one of them. The terrain under it is from AWS Terrain Tiles at zoom 8, shaded in a dark style.

For the motion version, 10,000 particles drift through that average field, each leaving a trail that fades by about a tenth every frame. Their speed on screen is tied to the wind speed, so the gap lights up where the air runs fastest. I built it in Python with Claude Code.

## Data

- Wind: [ERA5](https://cds.climate.copernicus.eu) (Copernicus Climate Change Service) through the [Open-Meteo historical weather API](https://open-meteo.com/en/docs/historical-weather-api), July 2025
- Terrain: [AWS Terrain Tiles](https://registry.opendata.aws/terrain-tiles/)
- Borders and lakes: [Natural Earth](https://www.naturalearthdata.com)

## Files

- [`turkana-jet.mp4`](turkana-jet.mp4), the video as posted
- [`turkana-jet.jpg`](turkana-jet.jpg), the still map, 2400 × 3000

## Scripts

- `download_day2_browser.js` notes the Open-Meteo request and the terrain tiles used
- `render_v3.py` builds the wind field, the shaded terrain and the still map
- `anim.py` moves the particles through the field and writes the video

Original post on LinkedIn: [Day 2, Lines](https://www.linkedin.com/feed/update/urn:li:activity:7523036006451769344/)

© Elias Omondi, 2026
