// Day 3 download step, run in a browser tab opened on https://storage.googleapis.com (same origin avoids CORS).
// Streams Google Open Buildings v3 S2 level-4 cell 183 (1.76 GB gzip, covers Nairobi) and keeps only rows whose
// centroid lies within ~830 m of one of nine tile centres. Exact 1 km clipping happens later in process_tiles.py.
const tiles = {"Karen":[-1.3197,36.7076],"Runda":[-1.2180,36.8070],"Kileleshwa":[-1.2817,36.7820],"South B":[-1.3080,36.8370],
  "Eastleigh":[-1.2740,36.8510],"Kawangware":[-1.2850,36.7470],"Mathare":[-1.2610,36.8580],"Kibera":[-1.3133,36.7869],"Githurai 45":[-1.2050,36.9150]};
const H = 0.0075, boxes = Object.entries(tiles).map(([n,[la,lo]])=>[n,la-H,la+H,lo-H,lo+H]);
const out = ['tile,latitude,longitude,area_in_meters,confidence,geometry,full_plus_code'];
const res = await fetch('/open-buildings-data/v3/polygons_s2_level_4_gzip/183_buildings.csv.gz');
const reader = res.body.pipeThrough(new DecompressionStream('gzip')).pipeThrough(new TextDecoderStream()).getReader();
let carry = '';
while (true) {
  const {value, done} = await reader.read(); if (done) break;
  const parts = (carry + value).split('\n'); carry = parts.pop();
  for (const line of parts) {
    const c1 = line.indexOf(','), c2 = line.indexOf(',', c1+1), la = +line.slice(0,c1), lo = +line.slice(c1+1,c2);
    for (const [n,a,b,c,d] of boxes) if (la>=a && la<=b && lo>=c && lo<=d) { out.push('"'+n+'",'+line); break; }
  }
}
const a = document.createElementNS('http://www.w3.org/1999/xhtml','a');
a.href = URL.createObjectURL(new Blob([out.join('\n')+'\n'],{type:'text/csv'})); a.download = 'day3_open_buildings_v3_nairobi_9tiles.csv';
document.documentElement.appendChild(a); a.click(); a.remove();
