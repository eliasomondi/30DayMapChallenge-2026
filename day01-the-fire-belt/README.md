# Day 1: Points

**The fire belt**

![The fire belt in November, with the burning south of the equator](the-fire-belt-november.jpg)

▶ [Watch the map (MP4, 26 s)](the-fire-belt.mp4)

Every fire that NASA's Suomi NPP satellite picked up over Africa in 2025, all 8.4 million of them, played back one day at a time. Each point flares on the day it was seen and cools to an ember over the following week, so what you see is a belt of fire that follows the dry season. In January it runs across the savannas from Senegal to South Sudan. By June it has crossed the equator, and from late August it covers Angola, Zambia, the southern DRC and Mozambique, which are the busiest burning days of the year. Then the southern rains come and it drifts north again.

Most of these fires are set on purpose, by farmers clearing land and burning old stalks before planting, by herders bringing up fresh grass for their cattle and by rangers lighting early, cooler fires so the late ones have less to burn. Africa burns more land than any other continent, more than half of the world's burned area in a typical year.

## How I made it

The VIIRS sensor on Suomi NPP passes over twice a day, around lunchtime and in the middle of the night, and reads the heat coming off the ground in squares about 375 m across. A square that glows much hotter than its neighbours in the infrared is logged as an active fire, with its position, time and fire radiative power. I pulled the whole of 2025 for the Africa bounding box from NASA FIRMS in 5-day chunks, kept only nominal and high confidence detections, clipped them to the continent and Madagascar, and took out the hot spots that are not vegetation, such as the gas flares of the Niger Delta and the lava lake of Nyiragongo.

The animation runs at two frames per day on a Lambert azimuthal equal-area projection centred on Africa. Each fire fades over about a week, and the small chart at the bottom splits the daily count into fires north and south of the equator so you can watch the season swap hemispheres. This was the first map of the series and was built with Claude Code doing the orchestration, with me steering over two rounds of iteration.

## Data

- Active fires: [NASA FIRMS](https://firms.modaps.eosdis.nasa.gov), VIIRS S-NPP 375 m standard product, 1 January to 31 December 2025
- Coastlines and countries: [Natural Earth](https://www.naturalearthdata.com)

## Files

- [`the-fire-belt.mp4`](the-fire-belt.mp4), the video as posted
- [`the-fire-belt-november.jpg`](the-fire-belt-november.jpg), a still from November

## Scripts

- `download_firms_browser.js` downloads the year from FIRMS in 5-day chunks (it needs your own FIRMS MAP_KEY)
- `process_firms.py` cleans and clips the detections and drops the non-vegetation hot spots
- `fire_motion.py` draws the frames and the north/south chart and writes the video

The scripts keep the folder paths of the machine they ran on, so point them at your own folders before running.

Original post on LinkedIn: [Day 1, Points](https://www.linkedin.com/feed/update/urn:li:activity:7522923261089873920/)

© Elias Omondi, 2026
