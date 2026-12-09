// Day 2 download step, run in a browser tab (the cloud workspace could not reach Open-Meteo or AWS).
// 1) ERA5 100 m wind from the Open-Meteo archive API for a 0.5 deg grid (lat -4..12, lon 30..46), July 2025,
//    reduced in the browser to monthly means at 00 UTC, 12 UTC and all hours (u, v, and mean speed).
// 2) AWS Terrain Tiles (terrarium encoding) at zoom 8, x 149..160, y 119..130, stitched into one PNG.
// See the session notes for the full script; key request:
// https://archive-api.open-meteo.com/v1/archive?latitude=<50 lats>&longitude=<50 lons>&start_date=2025-07-01&end_date=2025-07-31
//   &hourly=wind_speed_100m,wind_direction_100m&models=era5&wind_speed_unit=ms&timezone=GMT
// u = -speed*sin(dir), v = -speed*cos(dir) (dir = direction the wind blows FROM)
// Tiles: https://elevation-tiles-prod.s3.amazonaws.com/terrarium/8/{x}/{y}.png ; elevation = R*256 + G + B/256 - 32768
