// Nairobi: year each building first appeared, 2017 to 2023 (Google Open Buildings 2.5D Temporal, 4 m).
// A pixel counts as appeared in year Y when the model was confident nothing stood there in 2016
// (building_presence below 0.25) and a building is present (0.5 or more) every year from Y to 2023.
var aoi = ee.Geometry.Rectangle([36.60, -1.50, 37.10, -1.05]);
var col = ee.ImageCollection('GOOGLE/Research/open-buildings-temporal/v1').filterBounds(aoi);
function pres(y) { return col.filterDate(y + '-01-01', (y + 1) + '-01-01').select('building_presence').mosaic().unmask(0); }
var absent2016 = pres(2016).lt(0.25);
var appeared = ee.Image(0).toUint16();
var stay = ee.Image(1);
for (var y = 2023; y >= 2017; y--) {
  stay = stay.and(pres(y).gte(0.5));
  appeared = appeared.where(stay.and(absent2016), y);
}
appeared = appeared.rename('appeared').clip(aoi);
Map.centerObject(aoi, 11);
Map.addLayer(appeared.selfMask(), {min: 2017, max: 2023, palette: ['fde0dd', 'f768a1', '7a0177']}, 'Appeared 2017-2023');
Export.image.toDrive({image: appeared, description: 'nairobi_buildings_appeared_2017_2023', folder: '30DayMapChallenge',
  fileNamePrefix: 'nairobi_buildings_appeared_2017_2023', region: aoi, scale: 4, crs: 'EPSG:32737', maxPixels: 1e10, fileFormat: 'GeoTIFF'});
