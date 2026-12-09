"""Day 12 Power: Burned for nothing. Animated flare map 2012 to 2025 plus three same-scale close-ups.
Data: World Bank GFMR flare volume estimates by individual flare location (VIIRS, Colorado School of Mines EOG).
Usage: python3 flares.py poster  -> poster PNG for 2025
       python3 flares.py frames  -> video frames into frames/
"""
import sys, os, math, numpy as np, pandas as pd, geopandas as gpd
from pyproj import Transformer
from shapely.geometry import box
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FD = '/home/claude/day10/fonts/'
BG = (243, 238, 227); LAND = (226, 219, 203); EDGE = (236, 230, 216)
TXT = (30, 30, 34); SUB = (105, 102, 98); ORANGE = (200, 70, 30); RIM = (214, 72, 28); CORE = (255, 188, 70)
YEARS = list(range(2012, 2026))

df = pd.read_parquet('/home/claude/day12f/data/flares_all.parquet')
piv = df.pivot_table(index='id', columns='Year', values='BCM', aggfunc='sum').reindex(columns=YEARS).fillna(0)
piv = piv[piv.max(axis=1) >= 0.0002]
meta = df.groupby('id')[['lat', 'lon', 'Country']].first().loc[piv.index]
V = piv.values  # sites x years
LAT, LON = meta.lat.values, meta.lon.values
VMAX = V.max()
rng = np.random.default_rng(7)
PHASE = rng.uniform(0, 2 * np.pi, len(LAT)); FREQ = rng.uniform(0.6, 1.4, len(LAT))
TOTALS = df.groupby('Year').BCM.sum().reindex(YEARS).values

PANELS = [('Basra and Khuzestan', 30.50, 48.36), ('Niger Delta', 4.25, 6.51), ('Eastern Siberia', 59.75, 109.47)]
HALF_KM = 250.0

countries = gpd.read_file('/home/claude/day8/data/ne_10m_admin_0_countries.geojson')
countries = countries[countries['CONTINENT'] != 'Antarctica']


def values_at(t):
    """t in years (float), 2012..2025, linear interpolation between annual values."""
    t = min(max(t, 2012), 2025)
    i = int(math.floor(t - 2012)); f = (t - 2012) - i
    if i >= 13: return V[:, 13], TOTALS[13]
    v = V[:, i] * (1 - f) + V[:, i + 1] * f
    return v, TOTALS[i] * (1 - f) + TOTALS[i + 1] * f


class Layout:
    def __init__(self, S):
        self.S = S; W, H = int(1080 * S), int(1350 * S); self.W, self.H = W, H
        # world map
        self.wtr = Transformer.from_crs('EPSG:4326', '+proj=eqearth +lon_0=11', always_xy=True)
        world = countries.to_crs('+proj=eqearth +lon_0=11')
        minx, miny, maxx, maxy = world.total_bounds
        x0, x1 = 14 * S, W - 14 * S
        s = (x1 - x0) / (maxx - minx); top = 205 * S
        self.wmap = (x0, s, minx, top + s * maxy)
        self.map_bottom = top + s * (maxy - miny)
        bg = Image.new('RGB', (W, H), BG); d = ImageDraw.Draw(bg)
        for g in world.geometry:
            for p in (g.geoms if g.geom_type == 'MultiPolygon' else [g]):
                xs, ys = self.wxy(*p.exterior.xy)
                d.polygon(list(zip(xs, ys)), fill=LAND, outline=EDGE)
        # panels
        n = 3; gap = 24 * S; pw = (W - 2 * 40 * S - (n - 1) * gap) / n
        self.ptop = self.map_bottom + 70 * S; self.pw = pw; self.panels = []
        for k, (name, la, lo) in enumerate(PANELS):
            px0 = 40 * S + k * (pw + gap)
            tr = Transformer.from_crs('EPSG:4326', f'+proj=aeqd +lat_0={la} +lon_0={lo} +units=km', always_xy=True)
            sc = pw / (2 * HALF_KM)
            clip = box(lo - 9, la - 6, lo + 9, la + 6)
            sub = countries[countries.intersects(clip)]
            img = Image.new('RGB', (int(pw), int(pw)), BG); pd_ = ImageDraw.Draw(img)
            for g in sub.geometry:
                g = g.intersection(clip)
                for p in (g.geoms if g.geom_type == 'MultiPolygon' else [g] if g.geom_type == 'Polygon' else []):
                    X, Y = tr.transform(*p.exterior.xy)
                    pts = [(pw / 2 + sc * a, pw / 2 - sc * b) for a, b in zip(X, Y)]
                    pd_.polygon(pts, fill=LAND, outline=EDGE)
            bg.paste(img, (int(px0), int(self.ptop)))
            d.rectangle((px0, self.ptop, px0 + pw, self.ptop + pw), outline=(200, 192, 176), width=max(1, int(S)))
            X, Y = tr.transform(LON, LAT)
            inside = (np.abs(X) < HALF_KM) & (np.abs(Y) < HALF_KM)
            self.panels.append(dict(name=name, x0=px0, idx=np.where(inside)[0],
                                    px=px0 + pw / 2 + sc * X[inside], py=self.ptop + pw / 2 - sc * Y[inside]))
        self.bg = bg
        X, Y = self.wtr.transform(LON, LAT); self.sx, self.sy = self.wxy(X, Y)
        f = lambda n, z: ImageFont.truetype(FD + n, int(z * S))
        self.ft, self.fbig, self.fyear = f('CG-SemiBold.ttf', 66), f('CG-SemiBold.ttf', 33), f('CG-SemiBold.ttf', 66)
        self.fp, self.fpv, self.fc, self.fk = f('Barlow-Medium.ttf', 19), f('Barlow-Regular.ttf', 17), f('Barlow-Regular.ttf', 13.5), f('Barlow-Medium.ttf', 15)
        self.kz = self.wxy(*self.wtr.transform(np.array([53.0]), np.array([47.5])))

    def wxy(self, X, Y):
        x0, s, minx, oy = self.wmap
        return x0 + s * (np.asarray(X) - minx), oy - s * np.asarray(Y)

    def frame(self, t, tsec=0.0):
        S = self.S; v, tot = values_at(t)
        flick = 1 + 0.07 * np.sin(2 * np.pi * FREQ * tsec * 1.7 + PHASE)
        layer = Image.new('RGBA', (self.W, self.H), (0, 0, 0, 0)); ld = ImageDraw.Draw(layer, 'RGBA')
        core = Image.new('RGBA', (self.W, self.H), (0, 0, 0, 0)); cd = ImageDraw.Draw(core, 'RGBA')
        RW = 15.5 * S; RP = 30 * S
        def disc(x, y, r):
            if r < 0.35 * S: return
            ld.ellipse((x - r, y - r, x + r, y + r), fill=RIM + (150,))
            c = r * 0.45
            cd.ellipse((x - c, y - c, x + c, y + c), fill=CORE + (215,))
        r = RW * np.sqrt(v / VMAX) * flick
        for i in np.argsort(-r)[: (r > 0.35 * S).sum()]:
            disc(self.sx[i], self.sy[i], max(r[i], 0.5 * S))
        for p in self.panels:
            rr = RP * np.sqrt(v[p['idx']] / VMAX) * flick[p['idx']]
            for j in np.argsort(-rr):
                if rr[j] > 0.35 * S: disc(p['px'][j], p['py'][j], max(rr[j], 0.6 * S))
        img = self.bg.convert('RGBA')
        halo = layer.filter(ImageFilter.GaussianBlur(5 * S)); halo.putalpha(halo.getchannel('A').point(lambda a: a // 2))
        img = Image.alpha_composite(img, halo); img = Image.alpha_composite(img, layer); img = Image.alpha_composite(img, core)
        d = ImageDraw.Draw(img)
        # panel frames redrawn on top of discs that spill
        for p in self.panels:
            x0 = p['x0']; pw = self.pw; yb = self.ptop + pw
            d.rectangle((x0 - 30 * S, self.ptop - 2 * S, x0 - 0.5, yb + 2 * S), fill=BG) if p is self.panels[0] else None
        for k, p in enumerate(self.panels):
            x0 = p['x0']; pw = self.pw
            # mask spill outside panels
            if k < 2: d.rectangle((x0 + pw + 1, self.ptop - 2 * S, self.panels[k + 1]['x0'] - 1, self.ptop + pw + 2 * S), fill=BG)
        d.rectangle((self.panels[-1]['x0'] + self.pw + 1, self.ptop - 2 * S, self.W, self.ptop + self.pw + 2 * S), fill=BG)
        d.rectangle((0, self.ptop - 40 * S, self.W, self.ptop - 1), fill=BG)
        d.rectangle((0, self.ptop + self.pw + 1, self.W, self.ptop + self.pw + 40 * S), fill=BG)
        for p in self.panels:
            x0 = p['x0']; pw = self.pw
            d.rectangle((x0, self.ptop, x0 + pw, self.ptop + pw), outline=(200, 192, 176), width=max(1, int(S)))
            pv = v[p['idx']].sum()
            d.text((x0, self.ptop + pw + 12 * S), p['name'], font=self.fp, fill=TXT)
            d.text((x0, self.ptop + pw + 38 * S), f'{pv:.1f} billion m³', font=self.fpv, fill=ORANGE)
        d.text((40 * S, 34 * S), 'Burned for nothing', font=self.ft, fill=TXT)
        yr = int(round(t)) if abs(t - round(t)) < 0.25 else int(math.floor(t))
        d.text((42 * S, 128 * S), f'{tot:.0f} billion cubic metres of gas flared in', font=self.fbig, fill=ORANGE)
        wtxt = d.textlength(f'{tot:.0f} billion cubic metres of gas flared in ', font=self.fbig)
        d.text((42 * S + wtxt, 128 * S), str(yr), font=self.fbig, fill=TXT)
        # Kazakhstan label
        kzv = v[meta.Country.values == 'Kazakhstan'].sum()
        kx, ky = self.kz[0][0], self.kz[1][0]
        d.line((kx + 8 * S, ky + 2 * S, kx + 150 * S, ky + 12 * S), fill=SUB, width=max(1, int(S)))
        d.text((kx + 154 * S, ky + 2 * S), f'Kazakhstan {kzv:.1f}', font=self.fk, fill=SUB)
        # yearly totals strip
        by0 = self.ptop + self.pw + 92 * S; by1 = self.H - 92 * S
        bx0, bx1 = 40 * S, self.W - 40 * S; n = len(YEARS); bw = (bx1 - bx0) / n
        d.text((bx0, by0), 'World total by year', font=self.fpv, fill=SUB)
        top = by0 + 30 * S; hmax = by1 - top - 22 * S; tmax = TOTALS.max()
        for k, yv in enumerate(YEARS):
            h = hmax * TOTALS[k] / tmax; xa = bx0 + k * bw + 3 * S; xb = xa + bw - 6 * S; yb = top + hmax
            frac = min(max(t - yv + 1, 0), 1) if yv > 2012 else 1.0
            if frac >= 1: d.rectangle((xa, yb - h, xb, yb), fill=RIM)
            else:
                d.rectangle((xa, yb - h, xb, yb), outline=(205, 196, 178), width=max(1, int(S)))
                if frac > 0: d.rectangle((xa, yb - h * frac, xb, yb), fill=RIM)
            if yv in (2012, 2016, 2020, 2025):
                d.text((xa, yb + 4 * S), str(yv), font=self.fc, fill=SUB)
        d.text((40 * S, self.H - 62 * S), 'Each disc is one flare, sized by the gas it burned that year. Close-ups are 500 km across, at one scale.', font=self.fc, fill=SUB)
        d.text((40 * S, self.H - 40 * S), 'Data: World Bank GFMR flare estimates from VIIRS (Colorado School of Mines). © Elias Omondi, 2026', font=self.fc, fill=SUB)
        return img.convert('RGB')


def timeline(fps=30):
    """returns list of (t_year, t_sec)"""
    out = []; INTRO, HOLD, MORPH, END = 1.5, 0.55, 1.0, 5.0
    sec = 0.0
    for k in range(int(INTRO * fps)): out.append((2012.0, k / fps))
    sec = INTRO
    for y in range(2012, 2025):
        for k in range(int(MORPH * fps)):
            u = k / (MORPH * fps); u = u * u * (3 - 2 * u)
            out.append((y + u, sec + k / fps))
        sec += MORPH
        for k in range(int(HOLD * fps)): out.append((y + 1.0, sec + k / fps))
        sec += HOLD
    for k in range(int(END * fps)): out.append((2025.0, sec + k / fps))
    return out


if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == 'poster':
        L = Layout(2400 / 1080); L.frame(2025.0, 0.0).save('day12_power_burned_for_nothing.png'); print('poster')
    elif mode == 'test':
        L = Layout(1.0)
        for t in [2012.0, 2018.0, 2025.0]: L.frame(t, 0.0).save(f'test_{int(t)}.png')
    elif mode == 'frames':
        from multiprocessing import Pool
        os.makedirs('frames', exist_ok=True); tl = timeline()
        def work(chunk):
            L = Layout(2.0)
            for k in chunk:
                t, s = tl[k]
                L.frame(t, s).resize((1080, 1350), Image.LANCZOS).save(f'frames/f{k:05d}.png')
            return len(chunk)
        n = os.cpu_count() or 4
        chunks = [list(range(i, len(tl), n)) for i in range(n)]
        with Pool(n) as p: print(sum(p.map(work, chunks)), 'frames')
