// Day 29, Raster: the braided rivers of Skeiðarársandur.
// Google Earth Engine Code Editor script. A summer median of Sentinel-2 over the sandur, and a
// hillshade from ÍslandsDEM, Iceland's 10 m national elevation model. Saves ske3.jpg (colour)
// and hs_isl.jpg (hillshade), which day29_enhance_iceland.py blends together.

var region = ee.Geometry.Rectangle([-17.75, 63.75, -16.85, 64.1], null, false);
var centre = ee.Geometry.Point([-17.3, 63.9]);

// July to September 2025, scenes over the sandur with less than 44% cloud: 25 images
var s2 = ee.ImageCollection('COPERNICUS/S2_SR_HARMONIZED')
  .filterDate('2025-07-01', '2025-10-01')
  .filterBounds(centre)
  .filter(ee.Filter.lt('CLOUDY_PIXEL_PERCENTAGE', 44));
print('images in the median', s2.size());

// mask cloud, cloud shadow, cirrus and snow-free saturated pixels with the scene classification
function mask(img) {
  var scl = img.select('SCL');
  var ok = scl.neq(3).and(scl.neq(8)).and(scl.neq(9)).and(scl.neq(10)).and(scl.neq(1));
  return img.updateMask(ok);
}
var colour = s2.map(mask).median().select(['B4', 'B3', 'B2'])
  .visualize({min: 150, max: 2600, gamma: 1.15});

var dem = ee.Image('projects/ee-landmaelingar/assets/IslandsDEMv1_10m_isn93');
var hs = ee.Terrain.hillshade(dem, 315, 40).visualize({min: 0, max: 255});

Map.centerObject(region, 10);
Map.addLayer(colour, {}, 'Sentinel-2 median, summer 2025');
Map.addLayer(hs, {}, 'ÍslandsDEM hillshade', false);

var opts = {region: region, dimensions: '2400x3000', format: 'jpg', crs: 'EPSG:3057'};
print('ske3.jpg', colour.getThumbURL(opts));
print('hs_isl.jpg', hs.getThumbURL(opts));
