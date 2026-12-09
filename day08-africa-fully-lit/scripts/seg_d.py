from seg_c import *
W = Writer('frames_d')
L = LEG
TT = "Least-cost electrification, 2030"
for i in range(int(1.0 * FPS)):
    W.add(legend(overlay(cont_class(CONT), "Night-time lights, Africa", "VIIRS night-time lights, 2025", "2025"), items=[L[0]]))
# grid extension grows outward from the network by distance (km)
n = int(4.0 * FPS)
for i in range(n):
    t = ease(i / (n - 1)); cut = -4 + 68 * t
    W.add(legend(overlay(cont_class(CONT, distcut=cut, grow=t), "Africa Fully Lit", "Grid extension, settlements within reach of the network", "2030"), items=[L[0], L[1]]))
n = int(1.8 * FPS)
for i in range(n):
    W.add(legend(overlay(cont_class(CONT, 1, ease(i / (n - 1)), grow=1), "Africa Fully Lit", "Mini-grids, clusters beyond economic grid reach", "2030"), items=[L[0], L[1], L[2]]))
n = int(1.8 * FPS)
for i in range(n):
    W.add(legend(overlay(cont_class(CONT, 1, 1, ease(i / (n - 1)), grow=1), "Africa Fully Lit", "Stand-alone solar, dispersed homesteads", "2030"), items=L[:4]))
for i in range(int(2.0 * FPS)):
    W.add(legend(overlay(cont_class(CONT, 1, 1, 1, grow=1), "Africa Fully Lit", TT, "2030"), items=L[:4]))
# merge into one warm palette: the utopia frame that opened the film
n = int(2.0 * FPS)
for i in range(n):
    a = ease(i / (n - 1))
    im = Image.blend(cont_class(CONT, 1, 1, 1, amber=a, grow=1), cont_frame(CONT), a)
    im = legend(im, items=L[:4], alpha=1 - a)
    W.add(overlay(im, "Africa Fully Lit", "Modelled settlements in 2030 (GHSL population)", "2030"))
for i in range(int(4.0 * FPS)):
    W.add(overlay(cont_frame(CONT), "Africa Fully Lit", "Modelled settlements in 2030 (GHSL population)", "2030"))
print(W.n)
