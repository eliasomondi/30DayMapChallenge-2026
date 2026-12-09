# Day 21: OpenStreetMap

**Tree cities**

| | | |
|---|---|---|
| ![](tree-cities-02.jpg) | ![](tree-cities-03.jpg) | ![](tree-cities-04.jpg) |
| ![](tree-cities-05.jpg) | ![](tree-cities-06.jpg) | ![](tree-cities-07.jpg) |

It's pretty cool that you can recognise a city from its trees alone. These six maps draw each city with nothing but its trees, every one a single point, and each city is scaled to fit its own page. Streets, parks and riverbanks do some of the drawing, since that's where so many trees get planted, but each city still comes through in its own shape.

These are only the trees people have added to OpenStreetMap, some mapped by volunteers walking the streets and others shared by cities from their own tree records. That's why some cities look sparse despite their famous street trees. New York keeps its own street tree census with hundreds of thousands of trees, but most of them haven't made it into OpenStreetMap. Dar es Salaam, on the other hand, is impressively mapped after years of organised mapping, including AI tree mapping by Tanzania's Resilience Academy.

We no longer have to rely on someone walking past each tree. Today's segmentation models can pick out individual trees from high-resolution imagery and map and count them well, especially where trees stand apart, and some of that AI mapping is already reaching OpenStreetMap, with the community labelling AI-detected trees and checking uploads for duplicates. At WRI we use a tree count model co-developed with Meta as part of our digital MRV for land restoration.

## How I made it

For each city I pulled every OpenStreetMap node tagged `natural=tree` inside the city's area and kept their coordinates. The points are laid out in local metres around the city's centre and fitted to a square page, trimming the outermost 0.05% on each side so a few stray points don't shrink the city. Each tree is a small glowing dot on a dark green-black page, so dense rows of street trees build up into bright lines. A second script made the cover and laid the pages out as the carousel.

## Data

- Trees: [OpenStreetMap](https://www.openstreetmap.org) contributors, nodes tagged [`natural=tree`](https://wiki.openstreetmap.org/wiki/Tag:natural%3Dtree)

## Files

- [`tree-cities.pdf`](tree-cities.pdf), the carousel as posted
- `tree-cities-01.jpg` to `tree-cities-07.jpg`, the cover and the six cities

## Scripts

- `tree_city.py` draws one city from its tree points
- `compose.py` makes the cover and the carousel pages

Original post on LinkedIn: [Day 21, OpenStreetMap](https://www.linkedin.com/feed/update/urn:li:activity:7529933303378927616/)

© Elias Omondi, 2026
