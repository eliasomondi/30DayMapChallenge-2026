import sys, numpy as np
from seq import *
import fly
from fly import GOLD, TEAL, SOLAR, GRIDC

# continental class fractions (grid, mini-grid, solar) of dark 2030 population
_fr = rasterio.open('data/af_frac2.tif').read()[:, :3650].astype(np.float32) / 255
FG = Layer(_fr[0], -18, 38.02, 0.02); FM = Layer(_fr[1], -18, 38.02, 0.02); FS = Layer(_fr[2], -18, 38.02, 0.02)

def cont_class(v, tg=0., tm=0., ts=0., amber=0., distcut=None, coast=True, grow=0.):
    """today's lights + new connections coloured by technology; amber=1 merges to the utopia palette"""
    t = LT.view(*v); nd = DP.view(*v)
    if LT30 is not None and grow > 0: t = t * (1 - grow) + LT30.view(*v) * grow
    a = light_layer(t, 1.3, 0.9)
    rgb = BG[None, None, :] + (WARM - BG)[None, None, :] * a[..., None]
    g = FG.view(*v); m = FM.view(*v); s = FS.view(*v)
    if distcut is not None:
        ds = DS.view(*v); g = g * np.clip((distcut - ds) / 4.0, 0, 1)
    else:
        g = g * tg
    for f, col, k in [(g, GOLD, 1.0), (m * tm, TEAL, 1.0 + 0.9 * (1 - amber)), (s * ts, SOLAR, 1.0)]:
        c = col * (1 - amber) + NEW * amber
        rgb = add_new(rgb, nd * f, c, k=k, core_w=0.3 + 0.55 * amber)
    im = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8))
    return draw_lines(im, v, COAST) if coast else im

LEG = [("Lit today, VIIRS 2025", WARM), ("Grid extension", GOLD), ("Mini-grid", TEAL),
       ("Stand-alone solar", SOLAR), ("Modelled grid (gridfinder)", GRIDC * 0.55 + BG * 0.45), ("Mapped grid (OpenStreetMap)", GRIDC)]
def legend(im, upto=5, alpha=1.0, items=None):
    d = ImageDraw.Draw(im, 'RGBA'); a = int(255 * alpha)
    items = items or LEG[:upto]
    y0 = OH - 70 - 34 * len(items)
    d.rounded_rectangle([44, y0 - 16, 430, OH - 62], 10, fill=(7, 10, 20, int(190 * alpha)))
    for i, (lab, col) in enumerate(items):
        y = y0 + i * 34; c = tuple(int(x) for x in col)
        if "grid (" in lab:
            d.line([(60, y + 11), (86, y + 11)], fill=c + (a,), width=4 if lab.startswith("Mapped") else 2)
        else:
            d.ellipse([66, y + 4, 80, y + 18], fill=c + (a,))
        d.text((98, y), lab, font=SUB, fill=(200, 196, 188, a))
    return im

def blend_site(cont_im, site_im, S, v, w):
    if w <= 0: return cont_im
    m = fly.site_mask(S, v) * w
    a = np.asarray(cont_im, np.float32); b = np.asarray(site_im, np.float32)
    return Image.fromarray((a + (b - a) * m[..., None]).astype(np.uint8))

def site_seq(W, key, title, back_to=CONT, T_BLD="Open Buildings 2.5D Temporal, 2023", start=None, bgain=None):
    start = start or back_to
    S = fly.load(key)
    if bgain: S["bgain"] = bgain; S["bv"] = np.clip(S["bld"] * bgain * 1.6, 0, 1)
    sv = fly.best_view(S)
    base = fly.render(S)
    # zoom in 3 s
    n = int(3.0 * FPS)
    for i in range(n):
        t = i / (n - 1); v = zoom_path(start, sv, t)
        im = cont_class(v)
        if start is KEN and t < 0.35: im = Image.blend(kframe(13, v), im, ease(t / 0.35))
        w = np.clip((np.log(0.03) - np.log(v[2])) / (np.log(0.03) - np.log(0.008)), 0, 1)
        if w > 0: im = blend_site(im, fly.view_rgb(base, S, v), S, v, w)
        W.add(overlay(im, ("Night-time lights, Kenya" if start is KEN else "Night-time lights, Africa") if t < 0.6 else title, "VIIRS night-time lights, 2025" if t < 0.6 else T_BLD))
    def frame(sub, items, **kw):
        im = fly.view_rgb(fly.render(S, **kw), S, sv)
        return legend(overlay(im, title, sub), items=items)
    L = LEG
    G = ([L[5]] if S.get('gl_mapped') else []) + [L[4]]
    for i in range(int(1.2 * FPS)): W.add(frame(T_BLD, [L[0]]))
    if S['grid'].any():
        n = int(1.0 * FPS)
        for i in range(n): W.add(frame("Grid network, OpenStreetMap and gridfinder along roads", [L[0]] + G, show_grid=ease(i / (n - 1))))
        n = int(2.2 * FPS)
        for i in range(n): W.add(frame("Grid extension, settlements within reach of the network", [L[0]] + G + [L[1]], show_grid=1, t_grid=ease(i / (n - 1))))
    else:
        for i in range(int(1.6 * FPS)): W.add(frame("No modelled grid network within 50 km", [L[0]]))
    n = int(1.2 * FPS)
    for i in range(n): W.add(frame("Mini-grids, clusters beyond economic grid reach", [L[0]] + G + [L[1], L[2]], show_grid=1, t_grid=1, t_mg=ease(i / (n - 1))))
    n = int(1.2 * FPS)
    for i in range(n): W.add(frame("Stand-alone solar, dispersed homesteads", [L[0]] + G + [L[1], L[2], L[3]], show_grid=1, t_grid=1, t_mg=1, t_shs=ease(i / (n - 1))))
    full = fly.render(S, show_grid=1, t_grid=1, t_mg=1, t_shs=1)
    for i in range(int(1.5 * FPS)):
        W.add(legend(overlay(fly.view_rgb(full, S, sv), title, "Least-cost electrification, 2030"), items=[L[0]] + G + [L[1], L[2], L[3]]))
    # zoom out 2.2 s to continent showing the classes everywhere
    n = int(2.2 * FPS)
    for i in range(n):
        t = i / (n - 1); v = zoom_path(sv, back_to, t)
        im = cont_class(v)
        w = np.clip((np.log(0.03) - np.log(v[2])) / (np.log(0.03) - np.log(0.008)), 0, 1)
        if w > 0: im = blend_site(im, fly.view_rgb(full, S, v), S, v, w)
        W.add(overlay(im, title if t < 0.4 else "Night-time lights, Africa", "Least-cost electrification, 2030" if t < 0.4 else "VIIRS night-time lights, 2025"))

if __name__ == '__main__':
    SITES = {'kpk': ("West Pokot and Trans Nzoia, Kenya", dict(T_BLD="Open Buildings v3 footprints", start=KEN, bgain=15)),
             'ngr': ("Kano and Jigawa, Nigeria", {}), 'cod': ("Tshikapa, Kasaï, DR Congo", {})}
    k = sys.argv[1]; ttl, kw = SITES[k]
    W = Writer('frames_c_' + k); site_seq(W, k, ttl, **kw); print(k, W.n)
