import rasterio,numpy as np
from PIL import Image,ImageDraw
from common import *
def rd(n): return rasterio.open(f'data/{n}.tif').read(1)[:3650].astype(float)/255
S=0.30
def td(a):
    im=Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)); w,h=im.size
    return np.asarray(im.resize((int(w*S),int(h*S)),Image.LANCZOS)).astype(float)/255
L=rd('af_light'); DP=rd('af_darkpop')
LT=td(np.clip((L-0.15)/0.55,0,1))
DPT=td(np.clip((DP-0.30)/0.42,0,1)**1.4)
NEW=np.array([255,196,110.])
MAPW,MAPH=LT.shape[1],LT.shape[0]; X0=(OW-MAPW)//2; Y0=OH-MAPH-30
def base_rgb(today=1.0, new=None, newcol=NEW):
    a=light_layer(LT*today,1.2,0.9)
    rgb=BG[None,None,:]+(WARM-BG)[None,None,:]*a[...,None]
    if new is not None:
        b=light_layer(new,1.2,0.8)
        rgb=rgb+(newcol-rgb)*np.clip(b*1.15,0,1)[...,None]
    return rgb
def to_frame(rgb):
    im=Image.new('RGB',(OW,OH),tuple(BG.astype(int)))
    im.paste(Image.fromarray(np.clip(rgb,0,255).astype(np.uint8)),(X0,Y0)); return im
if __name__=='__main__':
    for t in (0,1):
        im=to_frame(base_rgb(1,DPT*t)); text(im,"Africa at night","VIIRS night-time lights, 2025" if t==0 else "Universal access, GHSL population 2030"); im.save(f'cont_{t}.png')
