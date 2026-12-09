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
function part(crs){
  var g = b30.reproject({crs: crs, scale: 60}).reduceResolution({reducer: ee.Reducer.mean(), maxPixels: 256}).reproject({crs: crs, scale: S});
  function deep(fb, ob){
    var e = g.select(ob).gte(0.1);
    var dil = e.focal_max({radius: 1, kernelType: 'square', units: 'pixels'}).reproject({crs: crs, scale: S});
    var big = dil.selfMask().connectedPixelCount(100, true).reproject({crs: crs, scale: S}).gte(20).unmask(0);
    var d2 = e.and(big).fastDistanceTransform(32, 'pixels', 'squared_euclidean').reproject({crs: crs, scale: S});
    return g.select(fb).gte(0.5).and(d2.gt(Math.pow(5000/S, 2)));
  }
  return ee.Image.cat([deep('f00','o00'), g.select('f00'), deep('f24','o24'), g.select('f24')]).toFloat()
    .reduceResolution({reducer: ee.Reducer.mean(), maxPixels: 64}).reproject(OUT)
    .rename(['deep2000','forest2000','deep2024','forest2024']).multiply(250).round().toByte();
}
var regs = [["africa", -18, -35, 52, 15, 24.6]];
regs.forEach(function(r){
  Export.image.toDrive({image: part(eqc(r[5])), description: 'df_' + r[0], folder: '30DayMapChallenge', fileNamePrefix: 'df_' + r[0],
    region: ee.Geometry.Rectangle([r[1], r[2], r[3], r[4]], null, false), crs: OUT.crs, crsTransform: OUT.crsTransform,
    maxPixels: 1e10, fileFormat: 'GeoTIFF', shardSize: 128});
});
