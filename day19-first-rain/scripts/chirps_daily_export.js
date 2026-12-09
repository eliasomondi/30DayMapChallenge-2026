// Day 19, Smell: daily rainfall over Africa, September 2023 to August 2024.
// Google Earth Engine Code Editor script. Exports one GeoTIFF of daily CHIRPS rainfall on a
// 0.25° grid (20°W to 55°E, 38°N to 36°S), one band per day, in tenths of a millimetre.
// It starts on 2 August 2023 so the first days of September already have 30 days of history
// behind them. first_rain_prep.py turns the file into raw/rain.npy and raw/events.npy for anim.py.

var chirps = ee.ImageCollection('UCSB-CHG/CHIRPS/DAILY');
var proj = chirps.first().projection();
var grid = {crs: 'EPSG:4326', crsTransform: [0.25, 0, -20, 0, -0.25, 38]};
var region = ee.Geometry.Rectangle([-20, -36, 55, 38], null, false);

// CHIRPS is 0.05°; average each day up to 0.25°, about 25 km
var days = chirps.filterDate('2023-08-02', '2024-09-01').map(function (img) {
  return img.setDefaultProjection(proj)
    .reduceResolution({reducer: ee.Reducer.mean(), maxPixels: 64})
    .reproject(grid)
    .multiply(10).round().toInt16()
    .rename(ee.Date(img.get('system:time_start')).format('YYYYMMdd'));
});
var stack = days.toBands();
print('days in the stack', days.size());   // 396

Export.image.toDrive({
  image: stack,
  description: 'chirps_africa_daily_0p25',
  fileNamePrefix: 'chirps_africa_daily_0p25',
  crs: grid.crs,
  crsTransform: grid.crsTransform,
  region: region,
  maxPixels: 1e9
});
