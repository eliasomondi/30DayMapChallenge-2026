"""Route modelled (gridfinder) lines along OSM roads; keep mapped power lines as observed.
Output: data/lines_<key>.npz with two rasters at site resolution: mapped (OSM power, plus OSM-sourced lines in the
global power dataset) and modelled (gridfinder routed along roads, or smoothed where no road fits)."""
import sys, json, numpy as np, rasterio, networkx as nx
from shapely.geometry import LineString, shape, Point, box
from shapely.ops import unary_union
from PIL import Image, ImageDraw

key = sys.argv[1]
src = rasterio.open(f'data/site_{key}.tif'); T = src.transform; H, W = src.height, src.width
gj = json.load(open(f'data/osm_{key}.geojson'))
roads, power, gpp = [], [], []
for f in gj['features']:
    g = shape(f['geometry']); p = f['properties']
    if g.is_empty: continue
    parts = list(getattr(g, 'geoms', [g]))
    for ln in parts:
        if p['kind'] == 'road': roads.append((ln, p['cls']))
        elif p['kind'] == 'power': power.append(ln)
        else: gpp.append((ln, p['cls']))
KM = 111.0
# road graph, weighted by length and road class (bigger roads preferred, like gridfinder's cost)
W_CLS = {'motorway': .6, 'trunk': .6, 'primary': .7, 'secondary': .75, 'tertiary': .8, 'unclassified': .9,
         'residential': 1.0, 'track': 1.1}
G = nx.Graph()
def node(c): return (round(c[0], 5), round(c[1], 5))
for ln, cls in roads:
    cs = list(ln.coords); w = W_CLS.get(cls.replace('_link', ''), 1.0)
    for a, b in zip(cs[:-1], cs[1:]):
        d = np.hypot(a[0] - b[0], a[1] - b[1]) * KM
        G.add_edge(node(a), node(b), w=d * w, d=d)
nodes = np.array(list(G.nodes)); from scipy.spatial import cKDTree
tree = cKDTree(nodes)
def nearest(pt, maxkm=3.0):
    d, i = tree.query(pt)
    return tuple(nodes[i]) if d * KM <= maxkm else None

def route(line):
    """split a modelled line into ~3 km pieces and route each between its ends along roads"""
    L = line.length * KM; n = max(1, int(L / 3))
    pts = [line.interpolate(i / n, normalized=True) for i in range(n + 1)]
    out = []
    for a, b in zip(pts[:-1], pts[1:]):
        seg = LineString([a, b]); na, nb = nearest((a.x, a.y)), nearest((b.x, b.y))
        ok = False
        if na and nb and na != nb:
            try:
                path = nx.shortest_path(G, na, nb, weight='w')
                pl = LineString(path)
                # accept if not much longer and stays close to the modelled line
                if pl.length <= 2.2 * max(seg.length, 1e-6) + 1.0 / KM and pl.hausdorff_distance(seg) * KM <= 3.5:
                    out.append(('road', pl)); ok = True
            except nx.NetworkXNoPath:
                pass
        if not ok: out.append(('straight', seg))
    return out

# current OSM power lines are the observed network; older dataset lines (gridfinder and its 2019 OSM copy,
# which is stored as raster-traced steps) are routed along roads like the predictions
mapped = power
modelled_src = [ln for ln, c in gpp]
# drop modelled lines that duplicate a mapped line
if mapped:
    mu = unary_union(mapped).buffer(0.01)
    modelled_src = [ln for ln in modelled_src if ln.difference(mu).length > 0.2 * ln.length]
from shapely.geometry import MultiLineString
from shapely.ops import nearest_points, substring
bld = src.read(1)
L0, B0, R0, T0 = src.bounds.left, src.bounds.bottom, src.bounds.right, src.bounds.top
EPS = 0.05 / KM          # 50 m: counts as touching
def inside(p, m=0.3 / KM): return L0 + m < p.x < R0 - m and B0 + m < p.y < T0 - m
def has_bld(p, km=1.0, need=40):
    c = int((p.x - T.c) / T.a); r = int((p.y - T.f) / T.e); w = int(km / KM / T.a)
    if not (0 <= r < H and 0 <= c < W): return True
    return (bld[max(0, r - w):r + w, max(0, c - w):c + w] > 0).sum() >= need
def connector(p, q):
    """join two points, along roads when a short road path exists"""
    na, nb = nearest((p.x, p.y), 1.0), nearest((q.x, q.y), 1.0)
    straight = LineString([p, q])
    if na and nb and na != nb:
        try:
            pl = LineString(nx.shortest_path(G, na, nb, weight='w'))
            if pl.length <= 2.5 * straight.length + 0.5 / KM:
                return [LineString([p, na]), pl, LineString([nb, q])]
        except nx.NetworkXNoPath: pass
    return [straight]

# 1. route each modelled source line into one continuous chain
chains = []; nroad = nstr = 0
for ln in modelled_src:
    parts = []; prev = None
    for kind, g in route(ln):
        st = Point(g.coords[0])
        if prev is not None and prev.distance(st) > 1e-9: parts.append(LineString([prev, st]))
        parts.append(g); prev = Point(g.coords[-1])
        if kind == 'road': nroad += 1
        else: nstr += 1
    chains.append(parts)
mapped_geom = unary_union(mapped) if mapped else None
def chain_geom(i): return unary_union(chains[i])
def others(i):
    gs = [chain_geom(j) for j in range(len(chains)) if j != i]
    if mapped_geom is not None: gs.append(mapped_geom)
    return unary_union(gs) if gs else None
# 2. close loose ends
def chain_ends(i):
    cnt = {}
    for q in chains[i]:
        for c in (q.coords[0], q.coords[-1]):
            k = (round(c[0], 6), round(c[1], 6)); cnt[k] = cnt.get(k, 0) + 1
    ends = []
    for k, v in cnt.items():
        if v == 1:
            p = Point(k)
            # an end lying on another piece of the same chain is a junction, not an end
            if sum(1 for q in chains[i] if q.distance(p) < 1e-7) <= 1: ends.append(p)
    return ends
from shapely.ops import linemerge
nconn = ntrim = ndrop = 0
# 2a. trim ends that are far from every other line and do not reach a village
for i in range(len(chains)):
    o = others(i)
    for p in chain_ends(i):
        if not inside(p) or has_bld(p): continue
        if o is not None and p.distance(o) * KM <= 5.0: continue
        g0 = chain_geom(i); m = g0 if g0.geom_type == 'LineString' else linemerge(g0)
        if m.geom_type != 'LineString': continue
        Lm = m.length; far = m.project(p); step = 0.25 / KM
        ts = np.arange(0, Lm, step); ts = ts if far < Lm / 2 else ts[::-1]
        cut = next((t for t in ts if has_bld(m.interpolate(t))), None)
        if cut is None:
            # no settlement anywhere on it: keep only the part that reaches another line
            chains[i] = []; ndrop += 1; break
        kept = substring(m, cut, Lm) if far < Lm / 2 else substring(m, 0, cut)
        if kept.length * KM < 1.5: chains[i] = []; ndrop += 1; break
        chains[i] = [kept]; ntrim += 1
chains = [c for c in chains if c]
# 2b. snap every remaining loose end inside the frame to the nearest other line
for i in range(len(chains)):
    for p in chain_ends(i):
        if not inside(p): continue
        o = others(i)
        if o is None: continue
        d = p.distance(o)
        if d <= EPS: continue
        if d * KM <= 5.0 or not has_bld(p):
            q = nearest_points(p, o)[1]; chains[i] += connector(p, q); nconn += 1
# 3. join islands: any group of lines that neither touches the frame edge nor the rest gets linked to its nearest neighbour
def groups():
    geoms = [chain_geom(i) for i in range(len(chains))] + ([mapped_geom] if mapped_geom is not None else [])
    Gc = nx.Graph(); Gc.add_nodes_from(range(len(geoms)))
    for i in range(len(geoms)):
        for j in range(i + 1, len(geoms)):
            if geoms[i].distance(geoms[j]) <= EPS: Gc.add_edge(i, j)
    return geoms, list(nx.connected_components(Gc))
frame = box(L0, B0, R0, T0).boundary
nisl = 0
for it in range(40):
    geoms, comps = groups()
    if len(comps) <= 1: break
    loose = None
    for c in comps:
        g = unary_union([geoms[k] for k in c])
        if g.distance(frame) > 0.3 / KM and not all(not inside(Point(x)) for x in []): loose = (c, g); break
    if loose is None: break
    c, g = loose
    rest = unary_union([geoms[k] for cc in comps if cc is not c for k in cc])
    p, q = nearest_points(g, rest)
    k = min(x for x in c if x < len(chains)) if any(x < len(chains) for x in c) else None
    if k is None: break
    chains[k] += connector(p, q); nisl += 1
modelled = [g for parts in chains for g in parts]
def rast(lines, width):
    im = Image.new('L', (W, H), 0); d = ImageDraw.Draw(im)
    for ln in lines:
        xy = [((x - T.c) / T.a, (y - T.f) / T.e) for x, y in ln.coords]
        d.line(xy, fill=255, width=width, joint='curve')
    return np.asarray(im)
np.savez_compressed(f'data/lines_{key}.npz', mapped=rast(mapped, 3), modelled=rast(modelled, 2))
print(key, 'mapped', len(mapped), 'modelled lines', len(modelled_src), 'on road', nroad, 'straight', nstr, 'ends joined', nconn, 'trimmed', ntrim, 'islands joined', nisl)
# verification: inside-frame line ends that neither touch another line nor sit at a village
bad = 0
for i in range(len(chains)):
    o = others(i)
    for p in chain_ends(i):
        if inside(p) and (o is None or p.distance(o) > EPS) and not has_bld(p): bad += 1
print(key, 'loose ends left', bad, 'dropped', ndrop)
