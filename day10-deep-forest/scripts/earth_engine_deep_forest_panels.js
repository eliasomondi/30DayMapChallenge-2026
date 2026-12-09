// Deep forest (Day 10). Hansen GFC v1.12, every second 30 m pixel sampled, 240 m working grid.
// Forest: tree cover >= 30% in 2000. 2024: 2000 forest minus all loss to 2024.
// Edge: a 240 m cell that is at least 10% open (non-forest land or lost), counted only when it belongs to an
// opening cluster about 1 km or more across. Deep forest: forest cell more than 5 km from any edge.
var h = ee.Image('UMD/hansen/global_forest_change_2024_v1_12');
var land = h.select('datamask').eq(1);
var f00 = h.select('treecover2000').gte(30);
var f24 = f00.and(h.select('lossyear').unmask(0).eq(0));
var b30 = ee.Image.cat([f00, f24, land.and(f00.not()), land.and(f24.not())]).unmask(0).toFloat().rename(['f00','f24','o00','o24']);
function eqc(lat){ return 'PROJCS["eqc",GEOGCS["WGS 84",DATUM["WGS_1984",SPHEROID["WGS 84",6378137,298.257223563]],PRIMEM["Greenwich",0],UNIT["degree",0.0174532925199433]],PROJECTION["Equirectangular"],PARAMETER["standard_parallel_1",'+lat+'],PARAMETER["central_meridian",0],PARAMETER["false_easting",0],PARAMETER["false_northing",0],UNIT["metre",1]]'; }
var S = 240, OUT = {crs: 'EPSG:4326', crsTransform: [1/120, 0, -180, 0, -1/120, 76]};
function partFine(crs){
  var g = b30.reproject({crs: crs, scale: 60}).reduceResolution({reducer: ee.Reducer.mean(), maxPixels: 256}).reproject({crs: crs, scale: S});
  function deep(fb, ob){
    var e = g.select(ob).gte(0.1);
    var dil = e.focal_max({radius: 1, kernelType: 'square', units: 'pixels'}).reproject({crs: crs, scale: S});
    var big = dil.selfMask().connectedPixelCount(100, true).reproject({crs: crs, scale: S}).gte(20).unmask(0);
    var d2 = e.and(big).fastDistanceTransform(32, 'pixels', 'squared_euclidean').reproject({crs: crs, scale: S});
    return g.select(fb).gte(0.5).and(d2.gt(Math.pow(5000/S, 2)));
  }
  return ee.Image.cat([deep('f00','o00'), g.select('f00'), deep('f24','o24'), g.select('f24')]).toFloat()
    .rename(['deep2000','forest2000','deep2024','forest2024']).multiply(250).round().toByte();
}
var wins = [["congo", 19.023, -1.529, 22.617, 2.089], ["para", -56.231, -9.129, -52.609, -5.511], ["chaco", -61.72, -20.829, -57.92, -17.211], ["liberia", -11.128, 4.711, -7.512, 8.329], ["borneo", 113.423, -0.259, 117.017, 3.359]];
wins.forEach(function(w){
  Export.image.toDrive({image: partFine(eqc(24.6)), description: 'dfp_' + w[0], folder: '30DayMapChallenge', fileNamePrefix: 'dfp_' + w[0],
    region: ee.Geometry.Rectangle([w[1], w[2], w[3], w[4]], null, false), crs: 'EPSG:4326', crsTransform: [1/480, 0, -180, 0, -1/480, 90],
    maxPixels: 1e10, fileFormat: 'GeoTIFF', shardSize: 256});
});
