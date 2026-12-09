# Day 11: Sound

**The loudest sound of our time**

![The Hunga Tonga pressure wave crossing the globe](the-loudest-sound-of-our-time.jpg)

▶ [Watch with the sound on (MP4, 48 s)](the-loudest-sound-of-our-time.mp4). Headphones help.

On the evening of 15 January 2022, barometers across Britain twitched at about 7 p.m. Fourteen and a half hours earlier and 16,500 km away, the underwater volcano Hunga Tonga–Hunga Haʻapai had exploded. Its pressure wave went around the planet at about 315 metres a second, four times one way and three times the other. People in Alaska heard it as booms, 10,000 km from the volcano. By my timing it crossed Nairobi around 9 p.m. that night, while most of us carried on with our evening.

The eruption and the tsunami it set off took six lives, four in Tonga and two in Peru, and destroyed homes across Tonga's islands. Tonga has since rebuilt, and Hunga Tonga is helping scientists build better tsunami warnings.

## How I made it

The wave front is a circle on the globe centred on the volcano, so all I needed was how far it had travelled at each moment. I started from the 315 m/s speed measured across 35 barometer stations in Britain and Ireland (Burt 2022), then pinned the timing to the eight passages recorded at the University of Reading's observatory, four going out and four coming back the long way round. Between those passages the distance is interpolated, so the later laps slow down the way they were observed. A city's passage times follow from its great-circle distance to Tonga.

The globe is an orthographic view that turns to follow the ring, with local times labelled at each city's first passage. The soundtrack is made from scratch in Python and timed to the same clock: a boom at the eruption, a rumble that swells where the ring closes in on the far side of the Earth and back at Tonga, a chime as the wave reaches each city, and a soft knock every time it passes back over Nairobi.

## Data

- Wave speed and timing: Burt, S. (2022), *Multiple airwaves crossing Britain and Ireland following the eruption of Hunga Tonga–Hunga Haʻapai on 15 January 2022*, Weather; passage times from the University of Reading Atmospheric Observatory
- Land: [Natural Earth](https://www.naturalearthdata.com)

## Files

- [`the-loudest-sound-of-our-time.mp4`](the-loudest-sound-of-our-time.mp4), the video with its soundtrack, as posted
- [`the-loudest-sound-of-our-time.jpg`](the-loudest-sound-of-our-time.jpg), a still

## Scripts

- `hunga.py` gives the distance the front had travelled at any time after the eruption
- `render.py` and `make_frames.py` draw the globe frames
- `soundtrack.py` builds the audio from the same timeline

Original post on LinkedIn: [Day 11, Sound](https://www.linkedin.com/feed/update/urn:li:activity:7526239723280064512/)

© Elias Omondi, 2026
