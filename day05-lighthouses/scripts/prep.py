"""Parse African sea lights (OpenStreetMap seamark tags + Wikidata lighthouses) into flash patterns."""
import json, re, math, hashlib
import numpy as np, geopandas as gpd
from shapely.geometry import Point

L = json.load(open("lights_africa.json"))
W = json.load(open("wikidata.json"))
COL = {"white": "W", "red": "R", "green": "G", "yellow": "Y", "blue": "B", "orange": "Y", "violet": "B"}

def num(s):
    try: return float(re.findall(r"[\d.]+", str(s))[0])
    except Exception: return None

def seq_from(char, group, period):
    """Return list of (on_seconds, off_seconds) covering one period."""
    c = (char or "").replace("LFI", "LFl").replace(".", "")
    if c in ("F", ""): return None
    P = period
    if c in ("Q",): return [(0.3, 0.7)]
    if c in ("VQ",): return [(0.2, 0.3)]
    if c in ("UQ",): return [(0.1, 0.15)]
    if c in ("Iso",): P = P or 4; return [(P / 2, P / 2)]
    if c in ("Mo",):
        P = P or 8; s = [(0.5, 0.5), (1.5, 0.5)]; used = sum(a + b for a, b in s); s[-1] = (1.5, max(0.5, P - used + 0.5)); return s
    if c in ("Oc", "AlOc"):
        P = P or 5; n = 1
        g = str(group or "1"); n = sum(int(x) for x in re.findall(r"\d+", g)) or 1
        ecl = 1.0; out = []
        for i in range(n - 1): out.append((1.0, ecl))
        out.append((max(0.5, P - (n - 1) * (1 + ecl) - ecl), ecl))
        return out
    # flashing kinds
    fl = 2.0 if c.startswith("LFl") else 0.5
    P = P or (10 if c.startswith("LFl") else 5)
    g = str(group or "1"); parts = [int(x) for x in re.findall(r"\d+", g)] or [1]
    out = []
    for gi, k in enumerate(parts):
        for i in range(k): out.append([fl, 1.2])
        if gi < len(parts) - 1: out[-1][1] = 2.6
    used = sum(a + b for a, b in out)
    out[-1][1] += max(0.4, P - used)
    return [tuple(x) for x in out]

def from_osm(t):
    pre = None
    for p in ("seamark:light:", "seamark:light:1:"):
        if (p + "character") in t: pre = p; break
    if pre is None: return None
    # prefer a white sector if present
    for p in ("seamark:light:1:", "seamark:light:2:", "seamark:light:3:"):
        if t.get(p + "colour", "").startswith("white") and (p + "character") in t: pre = p; break
    colr = t.get(pre + "colour", "white").split(";")[0]
    char = t.get(pre + "character"); group = t.get(pre + "group"); period = num(t.get(pre + "period")); rng = num(t.get(pre + "range"))
    seq = None
    sq = t.get(pre + "sequence")
    if sq:
        try:
            vals = [(float(a), float(b)) for a, b in re.findall(r"([\d.]+)\s*\+\s*\(\s*([\d.]+)\s*\)", sq)]
            if vals: seq = vals
        except Exception: seq = None
    if seq is None: seq = seq_from(char, group, period)
    return dict(c=COL.get(colr, "W"), char=char, group=group, period=period, range=rng, seq=seq)

def from_wd(s):
    m = re.match(r"\s*([A-Za-z.]+?)\s*(?:\(([\d+]+)\))?\s*([WRGY]+)?\s*(?:([\d.]+)\s*s)?\s*$", s or "")
    if not m: return None
    char, group, colr, period = m.group(1), m.group(2), m.group(3) or "W", m.group(4)
    char = {"FlFl": "Fl"}.get(char, char)
    period = float(period) if period else None
    return dict(c=colr[0], char=char, group=group, period=period, range=None, seq=seq_from(char, group, period))

out = []
for la, lo, t, country in L:
    d = from_osm(t) or dict(c=None, char=None, seq=None, range=None, period=None, group=None)
    d.update(lon=lo, lat=la, name=t.get("seamark:name") or t.get("name") or "", country=country,
             major=t.get("seamark:type") in ("light_major", "lighthouse") or t.get("man_made") == "lighthouse", src="osm")
    out.append(d)
# Wikidata lighthouses not already within 1.5 km of an OSM light
pts = np.array([[o["lon"], o["lat"]] for o in out])
added = 0
for name, coord, ch, country, rng, focal in W:
    m = re.match(r"Point\(([-\d.]+) ([-\d.]+)\)", coord or "")
    if not m: continue
    lo, la = float(m.group(1)), float(m.group(2))
    dd = np.hypot((pts[:, 0] - lo) * math.cos(math.radians(la)), pts[:, 1] - la) * 111
    if dd.min() < 1.5:
        k = int(dd.argmin())
        if out[k]["seq"] is None and out[k]["c"] is None and ch:
            w = from_wd(ch)
            if w: out[k].update(w); out[k]["name"] = out[k]["name"] or name
        continue
    w = from_wd(ch) if ch else None
    d = w or dict(c=None, char=None, seq=None, range=None, period=None, group=None)
    d.update(lon=lo, lat=la, name=name or "", country=country, major=True, src="wd")
    if rng: d["range"] = num(rng)
    out.append(d); added += 1
    pts = np.vstack([pts, [lo, la]])
for o in out:
    o["phase"] = int(hashlib.md5(f"{o['lon']:.4f}{o['lat']:.4f}".encode()).hexdigest()[:8], 16) / 2**32
json.dump(out, open("lights.json", "w"))
import collections
print("total", len(out), "wikidata added", added)
print("with pattern", sum(1 for o in out if o["seq"]), "fixed", sum(1 for o in out if o["c"] and not o["seq"]), "unknown", sum(1 for o in out if not o["c"]))
print(collections.Counter(o["c"] for o in out))
per = [sum(a + b for a, b in o["seq"]) for o in out if o["seq"]]
print("period range", min(per), max(per), np.median(per))
print([(o["name"], o["char"], o["group"], o["period"], o["c"], o["range"]) for o in out if o["country"] == "Kenya"])
