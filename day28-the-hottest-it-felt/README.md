# Day 28: Feeling

**The hottest it felt in 2024**

![The highest heat index each place reached in 2024](the-hottest-it-felt-2024.jpg)

Here in Nairobi, the hottest day of 2024 felt like about 30 °C. On the Gulf coast of the United Arab Emirates it felt like 61 °C. That felt-like number is the heat index, which joins the air temperature with the humidity. When the air is humid, sweat dries slowly and the body loses its main way of cooling down, so a hot, sticky afternoon feels hotter than the thermometer says. Jacobabad in Pakistan reached 53 °C on this scale, Kolkata 51 °C and Lagos 41 °C. The darkest red, above 54 °C, is what the US National Weather Service calls extreme danger.

I chose 2024 because Copernicus ranks it the warmest year on record, and the first calendar year more than 1.5 °C above pre-industrial levels.

## How I made it

The data is ERA5-Land, produced by ECMWF for the EU's Copernicus programme. It is a reanalysis: ECMWF runs a weather model back through past decades and feeds it millions of readings from weather stations, satellites, balloons, ships and aircraft, so it can estimate the weather hour by hour even where there's no station.

For each of the 366 days of 2024 I took the day's highest 2 m air temperature and its mean dew point, turned the two into relative humidity, and worked out the heat index with the National Weather Service algorithm: Steadman's simple formula first, then the Rothfusz regression with its two adjustments once the heat index passes 80 °F. The map keeps each place's highest value of the year on a grid of about 25 km (0.25°), coloured in the five NWS bands on an Equal Earth projection. Pairing the day's peak temperature with its average moisture is a simplification, so the peaks are approximate.

## Data

- [ERA5-Land daily aggregates](https://developers.google.com/earth-engine/datasets/catalog/ECMWF_ERA5_LAND_DAILY_AGGR), ECMWF and Copernicus Climate Change Service, 2024
- Heat index: [NOAA National Weather Service equation](https://www.wpc.ncep.noaa.gov/html/heatindex_equation.shtml)

## Files

- [`the-hottest-it-felt-2024.jpg`](the-hottest-it-felt-2024.jpg), the map as posted, 3000 × 1700

## Scripts

- `heat_index_era5land.js` computes the year's highest heat index in Earth Engine and exports it
- `heat.py` draws the map

The Earth Engine step was rebuilt after the original working files were lost. Run on the same data it gives the posted values: 61 °C on the UAE Gulf coast, 53 in Jacobabad, 51 in Kolkata, 41 in Lagos and 30 in Nairobi.

Original post on LinkedIn: [Day 28, Feeling](https://www.linkedin.com/feed/update/urn:li:activity:7532373660972609536/)

© Elias Omondi, 2026
