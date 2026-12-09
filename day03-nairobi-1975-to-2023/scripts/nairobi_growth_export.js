// Nairobi growth, 1985-2023: exports two rasters to your Google Drive for #30DayMapChallenge Day 3.
// Paste into the Earth Engine Code Editor (code.earthengine.google.com), click Run,
// then open the Tasks tab and click RUN on both tasks. Files land in Drive folder "30DayMapChallenge".

// Area: Nairobi County plus the growth edges (Ruiru, Juja, Kitengela, Ngong, Kikuyu, Syokimau)
var aoi = ee.Geometry.Rectangle([36.60, -1.50, 37.10, -1.05]);
Map.centerObject(aoi, 10);
Map.addLayer(aoi, {color: 'red'}, 'Export area', true, 0.3);

// ---------- 1. Google Open Buildings 2.5D Temporal, 2016 to 2023 (4 m) ----------
// For each 4 m pixel: the first year from which a building is present every year up to 2023.
// 0 means no building in 2023.
var col = ee.ImageCollection('GOOGLE/Research/open-buildings-temporal/v1').filterBounds(aoi);
var THRESH = 0.5;   // building_presence confidence threshold
var first = ee.Image(0).toUint16();
var stay = ee.Image(1);
for (var y = 2023; y >= 2016; y--) {
  var built = col.filterDate(y + '-01-01', (y + 1) + '-01-01')
                 .select('building_presence').mosaic()
                 .gte(THRESH).unmask(0);
  stay = stay.and(built);
  first = first.where(stay, y);
}
first = first.rename('first_year').clip(aoi);
Map.addLayer(first.selfMask(), {min: 2016, max: 2023, palette: ['fff3c4', 'f39a4c', 'ff2e63']}, 'First year built (Google)');

Export.image.toDrive({
  image: first,
  description: 'nairobi_buildings_first_year_2016_2023',
  folder: '30DayMapChallenge',
  fileNamePrefix: 'nairobi_buildings_first_year_2016_2023',
  region: aoi,
  scale: 4,
  crs: 'EPSG:32737',
  maxPixels: 1e10,
  fileFormat: 'GeoTIFF',
  formatOptions: {cloudOptimized: true}
});

// ---------- 2. World Settlement Footprint Evolution, 1985 to 2015 (30 m) ----------
// Pixel value is the year settlement was first detected; 0 means not settled by 2015.
var wsf = ee.ImageCollection('projects/sat-io/open-datasets/WSF/WSF_EVO')
            .filterBounds(aoi).mosaic().unmask(0).toUint16().rename('wsf_year').clip(aoi);
Map.addLayer(wsf.selfMask(), {min: 1985, max: 2015, palette: ['f3ebdd', 'f4cf86', 'ec5f45']}, 'WSF Evolution');

Export.image.toDrive({
  image: wsf,
  description: 'nairobi_wsf_evolution_1985_2015',
  folder: '30DayMapChallenge',
  fileNamePrefix: 'nairobi_wsf_evolution_1985_2015',
  region: aoi,
  scale: 30,
  crs: 'EPSG:32737',
  maxPixels: 1e10,
  fileFormat: 'GeoTIFF'
});
