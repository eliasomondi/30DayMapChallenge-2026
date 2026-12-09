# Day 24: Network

**Elephant paths**

![Two years of elephant movements in Kruger National Park](elephant-paths-kruger.jpg)

Fourteen elephant herds in Kruger National Park wore GPS collars from August 2007 to August 2009. The collars logged a position every 30 minutes, almost 284,000 in all across the southern and central parts of the park, a bit under 60% of what two perfect years would give, because some collars stopped early and others missed fixes. The lines on this map are the herds' walking routes over those two years.

The bright starbursts are waterholes. A herd walks out to feed and comes back to the same water again and again, so the routes pile up into spokes around each one. The long glowing lines are riverbanks, mainly the smaller rivers around Satara such as the Mavumbaye, the Sweni and the N'wanetsi. The study behind the data, by Maria Thaker and colleagues in *Frontiers in Ecology and Evolution* (2019), found that the elephants time these trips around the heat of the day. They reached water by late morning, stayed through the hottest hours and left in the early afternoon, moving fastest on the last stretch before the water. About a fifth of all their positions were within 200 m of a water source.

## How I made it

Each herd's positions are joined in the order they were recorded, leaving out the few jumps longer than 2.5 km where a collar had missed fixes. The lines are drawn into a fine grid by sampling densely along each segment, so every pass along the same path adds light, and a soft glow and a warm colour ramp turn the busiest paths almost white. The coordinates are scaled for latitude so the park keeps its shape.

## Data

- Slotow, R., Thaker, M. and Vanak, A.T. (2019), *ThermochronTracking Elephants Kruger 2007*, [Movebank Data Repository](https://www.movebank.org), public domain (CC0)
- Thaker, M. and others (2019), *Fine-scale tracking of ambient temperature and movement reveals shuttling behavior of elephants to water*, Frontiers in Ecology and Evolution

## Files

- [`elephant-paths-kruger.jpg`](elephant-paths-kruger.jpg), the map as posted, 1920 × 2400

## Scripts

- `elephants.py` joins the fixes into paths and draws them into the light grid
- `ele_compose.py` colours the grid and adds the title and labels

Original post on LinkedIn: [Day 24, Network](https://www.linkedin.com/feed/update/urn:li:activity:7531011782392508418/)

© Elias Omondi, 2026
