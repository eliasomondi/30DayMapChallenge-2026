"""Day 22 Projections: Dymaxion World.

The globe, wrapped in Fuller's icosahedron, flattened onto its twenty faces and unfolded into
his layout, with the world's night lights from 2023 on top.

Each face uses a gnomonic projection (the sphere seen from the centre of the Earth onto the
face's plane). Fuller used his own transformation to flatten each triangle, so strictly this
is a Dymaxion-style map. The icosahedron sits where Fuller placed it, with the vertex
positions given by Robert W. Gray (1995), and the triangles are laid out the way Fuller laid
them out, with the cuts running almost entirely through the ocean.

Inputs, in this folder:
  nightlights_2023.png   NOAA VIIRS annual night lights 2023 (average_masked), equirectangular
                         4096 x 2048, log scaled to 0-255 (from nightlights_export.js)
  ne_50m_land.geojson    Natural Earth 1:50m land
  fonts/                 Cormorant Garamond 500 and Barlow 400

Usage:
  python dymaxion.py still        final frame only, out/dymaxion_world.png
  python dymaxion.py video        frames and out/dymaxion_world.mp4
"""
import json, os, sys, subprocess
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
from shapely.geometry import shape

W, H, FPS = 1920, 1080, 30
BG = np.array([11, 13, 18], np.float32)
OCEAN = np.array([16, 24, 42], np.float32)
LAND = np.array([50, 58, 72], np.float32)
LIGHT = np.array([255, 206, 128], np.float32)
EDGE = (64, 84, 112)
FONT_T = ImageFont.truetype('fonts/cormorant-garamond-latin-500-normal.woff', 62)
FONT_C = ImageFont.truetype('fonts/barlow-latin-400-normal.woff', 19)

# ---------------------------------------------------------------- the globe as a texture
def lonlat_to_xyz(lon, lat):
    lo, la = np.radians(lon), np.radians(lat)
    return np.stack([np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)], -1)

def xyz_to_lonlat(p):
    p = p / np.linalg.norm(p, axis=-1, keepdims=True)
    return np.degrees(np.arctan2(p[..., 1], p[..., 0])), np.degrees(np.arcsin(np.clip(p[..., 2], -1, 1)))

TW, TH = 4096, 2048
land_geoms = [shape(f['geometry']) for f in json.load(open('ne_50m_land.geojson'))['features']]
land_mask = np.zeros((TH, TW), np.uint8)
for g in land_geoms:
    for poly in getattr(g, 'geoms', [g]):
        for k, ring in enumerate([poly.exterior] + list(poly.interiors)):
            xy = np.array(ring.coords)
            pts = np.stack([(xy[:, 0] + 180) / 360 * TW, (90 - xy[:, 1]) / 180 * TH], 1).astype(np.int32)
            cv2.fillPoly(land_mask, [pts], 1 if k == 0 else 0)
land_mask = cv2.GaussianBlur(land_mask.astype(np.float32), (3, 3), 0)
lights = np.asarray(Image.open('nightlights_2023.png').convert('L'), np.float32) / 255.0
lights = np.clip((lights - 0.12) / 0.88, 0, 1) ** 1.25          # drop the faint background glow
TEX = OCEAN * (1 - land_mask[..., None]) + LAND * land_mask[..., None]
TEX = TEX * (1 - lights[..., None]) + LIGHT * lights[..., None]

def sample(lon, lat):
    x = ((lon + 180) / 360 * TW) % TW
    y = np.clip((90 - lat) / 180 * TH, 0, TH - 1)
    return cv2.remap(TEX, x.astype(np.float32), y.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)

# ---------------------------------------------------------------- Fuller's icosahedron
VLL = [(10.53620, 64.7), (-5.24539, 2.300882), (58.15771, 10.447378), (122.3, 39.1),
       (-143.47849, 50.103201), (-67.13233, 23.717925), (36.5215, -50.1032), (112.86767, -23.717925),
       (174.7546, -2.3009), (-121.84229, -10.447345), (-57.7, -39.1), (-169.4638, -64.7)]
V = lonlat_to_xyz(np.array([v[0] for v in VLL]), np.array([v[1] for v in VLL]))
d = np.linalg.norm(V[:, None] - V[None], axis=-1); e = d[d > 1e-6].min()
adj = (np.abs(d - e) < 1e-3)
FACES = sorted({tuple(sorted((i, j, k))) for i in range(12) for j in range(12) for k in range(12)
                if adj[i, j] and adj[j, k] and adj[i, k]})
assert len(FACES) == 20
# make every face counter-clockwise seen from outside
FACES = [f if np.dot(np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]]), V[list(f)].mean(0)) > 0 else (f[0], f[2], f[1]) for f in FACES]
PLANE = [V[list(f)] for f in FACES]          # flat face corners (on the sphere at the corners)

def arc_points(a, b, n=200):
    t = np.linspace(0, 1, n)[:, None]
    return a * (1 - t) + b * t

edges = {}
for fi, f in enumerate(FACES):
    for k in range(3):
        edges.setdefault(tuple(sorted((f[k], f[(k + 1) % 3]))), []).append(fi)

# ---------------------------------------------------------------- Fuller's layout of the triangles
# Where each face lands in the flat map: icosahedron vertex -> (column, row) on a triangular
# lattice, columns in half-edges and rows in triangle heights, read off Fuller's net.
LAYOUT = {
    0: {0: (7, 1), 1: (6, 0), 2: (5, 1)},     1: {0: (7, 1), 5: (8, 0), 1: (6, 0)},
    2: {0: (7, 1), 2: (5, 1), 3: (6, 2)},     3: {0: (7, 1), 3: (6, 2), 4: (8, 2)},
    4: {0: (7, 1), 4: (8, 2), 5: (9, 1)},     5: {1: (6, 0), 6: (4, 0), 2: (5, 1)},
    6: {1: (10, 0), 5: (9, 1), 10: (11, 1)},  7: {1: (10, 0), 10: (11, 1), 6: (12, 0)},
    8: {2: (5, 1), 7: (4, 2), 3: (6, 2)},     9: {6: (2, 2), 7: (4, 2), 2: (3, 1)},
    10: {3: (6, 2), 4: (8, 2), 8: (7, 3)},    11: {3: (6, 2), 7: (4, 2), 8: (5, 3)},
    12: {4: (8, 2), 9: (10, 2), 5: (9, 1)},   13: {4: (8, 2), 9: (10, 2), 8: (9, 3)},
    14: {5: (9, 1), 9: (10, 2), 10: (11, 1)}, 15: {6: (2, 2), 11: (3, 3), 7: (4, 2)},
    16: {6: (2, 2), 10: (1, 3), 11: (3, 3)},  17: {7: (4, 2), 11: (3, 3), 8: (5, 3)},
    18: {9: (10, 2), 11: (12, 2), 8: (11, 3)}, 19: {9: (10, 2), 10: (11, 1), 11: (12, 2)},
}
LAT_E, LAT_H, LAT_X0, LAT_Y0 = 288.1, 249.5, 24.0, 237.0      # lattice size and origin on the 1920 x 1080 frame
def net_px(cr):
    return np.array([LAT_X0 + cr[0] * LAT_E / 2, LAT_Y0 + cr[1] * LAT_H])

# faces that share an edge in the flat map are hinged; the net opens out from the middle face
hinge = {i: [] for i in range(20)}
for a_ in range(20):
    for b_ in range(a_ + 1, 20):
        common = [v for v in LAYOUT[a_] if v in LAYOUT[b_] and LAYOUT[a_][v] == LAYOUT[b_][v]]
        if len(common) == 2: hinge[a_].append(b_); hinge[b_].append(a_)
root = 0
depth, queue = {root: 0}, [root]
while queue:
    f = queue.pop(0)
    for g in hinge[f]:
        if g not in depth: depth[g] = depth[f] + 1; queue.append(g)
assert len(depth) == 20

# ---------------------------------------------------------------- face textures
s3 = np.sqrt(3) / 2
TS = 900                                # texture size of one face, in pixels along an edge
def face_texture(fi):
    A, B, C = PLANE[fi]
    yy, xx = np.mgrid[0:int(TS * s3) + 2, 0:TS + 2].astype(np.float32)
    # texture space: A at (0,0), B at (TS,0), C at (TS/2, TS*s3)
    l2 = yy / (TS * s3); l1 = (xx - l2 * TS / 2) / TS; l0 = 1 - l1 - l2
    p = l0[..., None] * A + l1[..., None] * B + l2[..., None] * C     # point on the flat face
    lon, lat = xyz_to_lonlat(p)                                        # gnomonic: straight out from the centre
    return np.clip(sample(lon, lat), 0, 255).astype(np.uint8)
TEXF = [face_texture(i) for i in range(20)]
TPTS = np.float32([[0, 0], [TS, 0], [TS / 2, TS * s3]])

def draw_flat(canvas, fi, dst, alpha=1.0):
    """Paste face fi as one flat triangle with corners dst (3x2 screen points)."""
    M = cv2.getAffineTransform(TPTS, np.float32(dst))
    x0, y0 = np.floor(dst.min(0)).astype(int) - 2; x1, y1 = np.ceil(dst.max(0)).astype(int) + 2
    x0, y0 = max(x0, 0), max(y0, 0); x1, y1 = min(x1, W), min(y1, H)
    if x1 <= x0 or y1 <= y0: return
    M2 = M.copy(); M2[:, 2] -= [x0, y0]
    roi = cv2.warpAffine(TEXF[fi], M2, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR)
    m = np.zeros((y1 - y0, x1 - x0), np.uint8)
    cv2.fillConvexPoly(m, np.int32(np.round((dst - [x0, y0]) * 16)), 255, lineType=cv2.LINE_AA, shift=4)
    a = (m.astype(np.float32) / 255 * alpha)[..., None]
    canvas[y0:y1, x0:x1] = canvas[y0:y1, x0:x1] * (1 - a) + roi * a

# ---------------------------------------------------------------- camera and motion
def rotz(a): c, s = np.cos(a), np.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
def rotx(a): c, s = np.cos(a), np.sin(a); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
def view(spin, tilt=np.radians(-18)):
    # camera looks along -y at the globe; screen x = world x, screen y = -world z
    return rotx(tilt) @ rotz(spin)
R_GLOBE = 330                          # globe radius on screen
CEN = np.array([W / 2 + 60, H / 2 + 30])

def project(P, M, r=R_GLOBE):
    q = P @ M.T
    return np.stack([CEN[0] + q[..., 0] * r, CEN[1] - q[..., 2] * r], -1), q[..., 1]

def render_globe(M):
    img = np.tile(BG, (H, W, 1))
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    x = (xx - CEN[0]) / R_GLOBE; z = -(yy - CEN[1]) / R_GLOBE
    inside = x * x + z * z < 1
    y = -np.sqrt(np.clip(1 - x * x - z * z, 0, 1))                    # the near side faces -y
    p = np.stack([x, y, z], -1) @ M                                    # back to Earth coordinates
    lon, lat = xyz_to_lonlat(p)
    col = sample(lon, lat)
    shade = (0.55 + 0.45 * (-y))[..., None]
    img[inside] = (col * shade)[inside]
    # the icosahedron's edges as great-circle arcs
    out = Image.fromarray(img.astype(np.uint8)); d = ImageDraw.Draw(out)
    for (a, b) in edges:
        pts = arc_points(V[a], V[b], 60); pts = pts / np.linalg.norm(pts, axis=1, keepdims=True)
        s, depth_ = project(pts, M)
        for i in range(len(s) - 1):
            if depth_[i] < 0 and depth_[i + 1] < 0: d.line([tuple(s[i]), tuple(s[i + 1])], fill=EDGE, width=1)
    return np.asarray(out, np.float32)

def mesh_face(fi, n):
    """Small triangles of face fi: texture corners and barycentric corners."""
    tris = []
    for i in range(n):
        for j in range(n - i):
            for tri in (((i, j), (i + 1, j), (i, j + 1)), ((i + 1, j), (i + 1, j + 1), (i, j + 1))):
                if tri[1][0] + tri[1][1] > n: continue
                bc = np.array([[1 - (a + b) / n, a / n, b / n] for a, b in tri])
                tris.append(bc)
    return np.array(tris)
MESH = mesh_face(0, 10)

def render_inflated(M, s):
    """Morph from the sphere (s=0) to the flat icosahedron (s=1), drawn as small triangles."""
    img = np.tile(BG, (H, W, 1)); items = []
    for fi in range(20):
        A, B, C = PLANE[fi]
        p = MESH @ np.stack([A, B, C])                                # (ntri, 3, 3) on the flat face
        sph = p / np.linalg.norm(p, axis=-1, keepdims=True)
        q = sph * (1 - s) + p * s
        scr, dep = project(q, M)
        tex = MESH[..., 1:2] * TPTS[1] + MESH[..., 2:3] * TPTS[2]
        for k in range(len(MESH)):
            if dep[k].mean() < 0.05: items.append((dep[k].mean(), fi, tex[k], scr[k]))
    items.sort(key=lambda t: -t[0])
    for _, fi, src, dst in items:
        M2 = cv2.getAffineTransform(np.float32(src), np.float32(dst))
        x0, y0 = np.floor(dst.min(0)).astype(int) - 1; x1, y1 = np.ceil(dst.max(0)).astype(int) + 2
        x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, W), min(y1, H)
        if x1 <= x0 or y1 <= y0: continue
        M2[:, 2] -= [x0, y0]
        roi = cv2.warpAffine(TEXF[fi], M2, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR)
        m = np.zeros((y1 - y0, x1 - x0), np.uint8)
        cv2.fillConvexPoly(m, np.int32(np.round((dst - [x0, y0]) * 16)), 255, shift=4)
        m = cv2.dilate(m, np.ones((2, 2), np.uint8)) > 0
        img[y0:y1, x0:x1][m] = roi[m]
    out = Image.fromarray(img.astype(np.uint8)); d = ImageDraw.Draw(out)
    for (a, b) in edges:
        fa = edges[(a, b)][0]
        pa, pb = V[a], V[b]
        s_, dep = project(np.array([pa, pb]), M)
        if dep.mean() < 0: d.line([tuple(s_[0]), tuple(s_[1])], fill=EDGE, width=1)
    return np.asarray(out, np.float32)

def kabsch(Pa, Pb):
    ca, cb = Pa.mean(0), Pb.mean(0)
    Hm = (Pa - ca).T @ (Pb - cb); U, S, Vt = np.linalg.svd(Hm)
    D = np.diag([1, 1, np.sign(np.linalg.det(Vt.T @ U.T))])
    sc = np.linalg.norm(Pb - cb) / np.linalg.norm(Pa - ca)          # the net is drawn at its own scale
    return Vt.T @ D @ U.T, ca, cb, sc

def slerp_rot(R, t):
    rv, _ = cv2.Rodrigues(R)
    Rt, _ = cv2.Rodrigues(rv * t)
    return Rt

RES = []
def render_unfold(M, t):
    """Faces travel from the icosahedron to the net. t from 0 to 1."""
    img = np.tile(BG, (H, W, 1)); items = []
    maxd = max(depth.values())
    for fi in range(20):
        P3 = (PLANE[fi] @ M.T) * R_GLOBE                               # screen-scale 3D, x right, y depth, z up
        P3 = np.stack([P3[:, 0] + CEN[0], P3[:, 1], CEN[1] - P3[:, 2]], 1)   # to screen x, depth, screen y
        tgt2 = np.array([net_px(LAYOUT[fi][v]) for v in FACES[fi]])
        T3 = np.stack([tgt2[:, 0], np.full(3, 0.0), tgt2[:, 1]], 1)
        R, ca, cb, sc = kabsch(P3, T3)
        RES.append(np.abs(sc * (P3 - ca) @ R.T + cb - T3).max())
        # faces deeper in the tree start later, so the net opens out from its root
        k = np.clip((t - 0.45 * depth[fi] / maxd) / 0.55, 0, 1); k = k * k * (3 - 2 * k)
        Rk = slerp_rot(R, k)
        Q = (1 + (sc - 1) * k) * (P3 - ca) @ Rk.T + ca * (1 - k) + cb * k
        items.append((Q[:, 1].mean(), fi, Q[:, [0, 2]]))
    items.sort(key=lambda x: -x[0])
    for _, fi, dst in items:                                   # far faces first, each with its own outline
        draw_flat(img, fi, dst)
        cv2.polylines(img, [np.int32(np.round(dst * 16))], True, EDGE, 1, cv2.LINE_AA, shift=4)
    return img

def labels(arr):
    im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    d.text((30, 18), 'Dymaxion World', font=FONT_T, fill=(236, 232, 222))
    d.text((30, H - 66), 'NOAA VIIRS night lights 2023 (Earth Observation Group), Natural Earth coastlines.', font=FONT_C, fill=(132, 136, 148))
    d.text((30, H - 40), '© Elias Omondi, 2026', font=FONT_C, fill=(132, 136, 148))
    return im

# the globe turns until it faces the way the net will lie, then wraps, flattens and unfolds
SPIN0, SPIN1 = np.radians(-110), np.radians(-200)    # starts on Africa, turns east to Asia
T_SPIN, T_WRAP, T_UNFOLD, T_HOLD = 4.5, 2.5, 5.0, 4.3
def frame(sec):
    if sec < T_SPIN:
        a = sec / T_SPIN; return render_globe(view(SPIN0 + (SPIN1 - SPIN0) * a))
    sec -= T_SPIN
    if sec < T_WRAP:
        s = sec / T_WRAP; s = s * s * (3 - 2 * s)
        return render_inflated(view(SPIN1 + np.radians(-20) * s), s)
    sec -= T_WRAP
    M = view(SPIN1 + np.radians(-20))
    if sec < T_UNFOLD: return render_unfold(M, sec / T_UNFOLD)
    return render_unfold(M, 1.0)

if __name__ == '__main__':
    os.makedirs('out', exist_ok=True)
    print('tree depth', max(depth.values()))
    if sys.argv[1:] == ['still']:
        labels(render_unfold(view(SPIN1 + np.radians(-20)), 1.0)).save('out/dymaxion_world.png'); print('fit residual px', max(RES))
    elif sys.argv[1:2] == ['frames']:
        a, b = int(sys.argv[2]), int(sys.argv[3]); os.makedirs('frames', exist_ok=True)
        for i in range(a, b):
            f = f'frames/f{i:04d}.png'
            if not os.path.exists(f): labels(frame(i / FPS)).save(f)
    else:
        n = int((T_SPIN + T_WRAP + T_UNFOLD + T_HOLD) * FPS); os.makedirs('frames', exist_ok=True)
        for i in range(n):
            f = f'frames/f{i:04d}.png'
            if not os.path.exists(f): labels(frame(i / FPS)).save(f)
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(FPS), '-i', 'frames/f%04d.png',
                        '-c:v', 'libx264', '-crf', '18', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-movflags', '+faststart',
                        'out/dymaxion_world.mp4'], check=True)
