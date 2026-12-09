// Day 28, Feeling: the hottest the air felt in 2024.
// Google Earth Engine Code Editor script. Exports d28.tif, which heat.py turns into the map.
//
// For every day of 2024 it takes ERA5-Land's highest 2 m air temperature and the day's mean
// 2 m dew point, works out the heat index with the US National Weather Service algorithm
// (Steadman's simple formula, then the Rothfusz regression with its two adjustments once the
// heat index passes 80 °F), and keeps the highest value of the year.
// Output: heat index in tenths of a degree Celsius, int16, on a 0.25° grid from 84°N, 180°W.
// Sea and missing pixels are 0.
//
// Checked against the published map: the Gulf coast of the UAE peaks at 61 °C, Jacobabad 53,
// Kolkata 51, Lagos 41 and Nairobi 30 (values of the 0.25° cells holding each city).

var year = ee.ImageCollection('ECMWF/ERA5_LAND/DAILY_AGGR')
  .filterDate('2024-01-01', '2025-01-01');

function heatIndex(tK, tdK) {
  var t = tK.subtract(273.15), td = tdK.subtract(273.15);
  // relative humidity from temperature and dew point (Magnus formula)
  var rh = td.expression('100 * exp(17.625 * td / (243.04 + td)) / exp(17.625 * t / (243.04 + t))',
    {td: td, t: t}).min(100);
  var F = t.multiply(1.8).add(32);
  var simple = F.expression('0.5 * (F + 61 + (F - 68) * 1.2 + R * 0.094)', {F: F, R: rh});
  var roth = F.expression(
    '-42.379 + 2.04901523*F + 10.14333127*R - 0.22475541*F*R - 0.00683783*F*F' +
    ' - 0.05481717*R*R + 0.00122874*F*F*R + 0.00085282*F*R*R - 0.00000199*F*F*R*R', {F: F, R: rh});
  var dry = F.expression('((13 - R) / 4) * sqrt((17 - abs(F - 95)) / 17)', {F: F, R: rh});
  var humid = F.expression('((R - 85) / 10) * ((87 - F) / 5)', {F: F, R: rh});
  roth = roth.where(rh.lt(13).and(F.gte(80)).and(F.lte(112)), roth.subtract(dry))
             .where(rh.gt(85).and(F.gte(80)).and(F.lte(87)), roth.add(humid));
  var hiF = roth.where(simple.add(F).divide(2).lt(80), simple);
  return hiF.subtract(32).divide(1.8);
}

var hottest = year.map(function (d) {
  return heatIndex(d.select('temperature_2m_max'), d.select('dewpoint_temperature_2m')).rename('hi');
}).max();

var out = hottest.multiply(10).round().unmask(0).toInt16();

Map.addLayer(hottest, {min: 20, max: 60, palette: ['d6dcde', 'f7dea0', 'f0a85c', 'ce5434', '6e141e']}, 'Hottest heat index 2024');
print('UAE Gulf coast peak (°C)', hottest.reduceRegion({
  reducer: ee.Reducer.max(), geometry: ee.Geometry.Rectangle([51.5, 22.5, 56.5, 26.2]),
  crs: 'EPSG:4326', crsTransform: [0.25, 0, -180, 0, -0.25, 84]}));

Export.image.toDrive({
  image: out,
  description: 'd28',
  fileNamePrefix: 'd28',
  crs: 'EPSG:4326',
  crsTransform: [0.25, 0, -180, 0, -0.25, 84],
  region: ee.Geometry.Rectangle([-180, -60, 180, 84], null, false),
  maxPixels: 1e9
});
