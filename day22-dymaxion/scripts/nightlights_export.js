// Day 22, Projections: the night-lights texture for dymaxion.py.
// Google Earth Engine Code Editor script. NOAA VIIRS annual night lights for 2023 (Earth
// Observation Group, Colorado School of Mines), stray light and background removed, on a
// plain longitude-latitude grid, log scaled to 0-255 and saved as an 8-bit PNG, 4096 x 2048.

var lights = ee.ImageCollection('NOAA/VIIRS/DNB/ANNUAL_V22')
  .filterDate('2023-01-01', '2024-01-01').first()
  .select('average_masked').unmask(0).max(0);

// radiance in nW/cm²/sr: log10(1 + r) / log10(61) puts 60 and above at full brightness
var scaled = lights.add(1).log10().divide(Math.log10(61)).multiply(255).min(255).toByte();

var url = scaled.getThumbURL({
  region: ee.Geometry.Rectangle([-180, -90, 180, 90], null, false),
  dimensions: '4096x2048', format: 'png', crs: 'EPSG:4326'
});
print('Save this as nightlights_2023.png:', url);
Map.addLayer(scaled, {min: 0, max: 255}, 'night lights 2023');
