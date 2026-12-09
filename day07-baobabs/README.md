# Day 7: A ten-minute map

**The Baobabs of Mainland Africa and Madagascar**

![The Baobabs of Mainland Africa and Madagascar](baobabs_of_mainland_africa_and_madagascar.png)

▶ [Watch it being made in RustGIS (MP4, 42 s)](baobabs-rustgis-timelapse.mp4)

Some trees outlive the kingdoms that grow up around them, and the baobab is one of them. This map has 16,284 GBIF records covering all eight species. Mainland Africa has one, *Adansonia digitata*, running in a gold band across the Sahel and down the east and south. Madagascar holds six, and the eighth grows in north-west Australia, which sits in its own small frame.

I built it in [RustGIS](https://github.com/opengeos/RustGIS), the free browser GIS that Qiusheng Wu released in October 2026, which let me cover two days at once: a ten-minute map and a new tool (Day 27). It took 14 minutes, new tool things. The time-lapse shows the whole build.

## How I made it

This one was made the click-through way. I loaded the GBIF download for the genus *Adansonia*, styled the points by species, and set up three map frames in the RustGIS layout view: the main map in plate carrée, an inset for Madagascar in UTM 38S and one for north-west Australia in UTM 52S. The legend, title and credits were added in the same layout, and the map was exported straight from there as a 300 dpi PNG and a vector PDF.

RustGIS also has an MCP server that lets AI agents drive the software and a built-in assistant that runs commands on the map, so it is ready for the agentic way of making maps that runs through the rest of this series.

## Downloads

- [PNG, 300 dpi, US Letter](baobabs_of_mainland_africa_and_madagascar.png)
- [PDF, vector, US Letter](baobabs_of_mainland_africa_and_madagascar.pdf)
- [Time-lapse of the build (MP4)](baobabs-rustgis-timelapse.mp4), as posted

## Data

- Baobab records (genus *Adansonia*, all eight species): [GBIF](https://www.gbif.org), specimens from the 1700s to sightings logged in 2026
- Country borders: [Natural Earth](https://www.naturalearthdata.com)

Original post on LinkedIn: [Day 7, 10-minute map](https://www.linkedin.com/feed/update/urn:li:activity:7524846380885139457/)

© Elias Omondi, 2026
