// Day 6 download step, run in browser tabs (the cloud workspace could not reach these hosts).
// 1) Copernicus DEM GLO-30, tab on https://copernicus-dem-30m.s3.amazonaws.com
//    tiles Copernicus_DSM_COG_10_{S02,S01,N00}_00_{E035,E036}_00_DEM/<same>.tif (6 tiles, ~38 MB each)
// 2) OpenStreetMap lakes via Overpass, tab on https://overpass-api.de, POST /api/interpreter:
//    [out:json];(relation["natural"="water"]["name"~"Naivasha|Elmenteita|Nakuru|Bogoria|Baringo|Solai"](-1.10,35.55,0.95,36.95);
//                way["natural"="water"]["name"~"Naivasha|Elmenteita|Nakuru|Bogoria|Baringo|Solai"](-1.10,35.55,0.95,36.95););out geom;
