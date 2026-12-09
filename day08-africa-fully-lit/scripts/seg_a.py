from seq import *
W=Writer('frames_a')
TU="Africa Fully Lit"; SU="Modelled settlements in 2030 (GHSL population)"
# 1 utopia hold 3.5s
for i in range(int(3.5*FPS)): W.add(overlay(cont_frame(CONT),TU,SU,"2030"))
# 2 rewind 4.5s: lights go off from farthest from grid to nearest
n=int(4.5*FPS)
for i in range(n):
    t=ease(i/(n-1)); cut=64*(1-t)+(-4)*t
    yr="2030" if t<0.2 else ("2025" if t>0.85 else None)
    im=overlay(cont_frame(CONT,distcut=cut,grow=1-t),"Night-time lights, Africa","Rewinding to observed night-time lights",yr)
    W.add(im if yr else rewind_icon(im))
# 3 today hold 2.5s
for i in range(int(2.5*FPS)): W.add(overlay(cont_frame(CONT,0),"Night-time lights, Africa","VIIRS night-time lights, 2025","2025"))
# 4 zoom to Kenya 2s (crossfade to Kenya 2025 data at end)
n=int(2*FPS)
for i in range(n):
    t=i/(n-1); v=zoom_path(CONT,KEN,t)
    im=cont_frame(v,0)
    if t>0.7:
        k=kframe(13,v); im=Image.blend(im,k,(t-0.7)/0.3)
    W.add(overlay(im,"Night-time lights, Kenya" if t>0.6 else "Night-time lights, Africa", "VIIRS Day/Night Band, annual composites" if t>0.6 else "VIIRS night-time lights, 2025", alpha=1))
# 5 Kenya: rewind 2025->2012 quickly then play forward 2012->2025
for y in range(13,-1,-1):
    for i in range(3): W.add(overlay(kframe(y),"Night-time lights, Kenya","VIIRS Day/Night Band, annual composites",str(2012+y)))
for i in range(15): W.add(overlay(kframe(0),"Night-time lights, Kenya","VIIRS Day/Night Band, annual composites","2012"))
for y in range(13):
    for i in range(14):
        a=i/14; im=kframe((y,y+1,ease(a)))
        W.add(overlay(im,"Night-time lights, Kenya","VIIRS Day/Night Band, annual composites",str(2012+y+(1 if a>0.5 else 0))))
for i in range(30): W.add(overlay(kframe(13),"Night-time lights, Kenya","VIIRS Day/Night Band, annual composites","2025"))
print(W.n)
