// Day 4 download step, run in browser tabs (the cloud workspace could not reach these hosts).
// 1) USGS ComCat (CORS-enabled):
//    https://earthquake.usgs.gov/fdsnws/event/1/query?format=csv&starttime=1975-01-01&endtime=2026-01-01
//      &minlatitude=-16&maxlatitude=16&minlongitude=26&maxlongitude=44&minmagnitude=2.5&orderby=time-asc   (2,726 events, under the 20,000 cap)
// 2) Smithsonian GVP Holocene volcanoes, fetched from a tab on webservices.volcano.si.edu (same origin):
//    /geoserver/GVP-VOTW/ows?service=WFS&version=1.0.0&request=GetFeature&typeName=GVP-VOTW:Smithsonian_VOTW_Holocene_Volcanoes&outputFormat=csv
// GEM Global Active Faults and Natural Earth come straight from GitHub.
