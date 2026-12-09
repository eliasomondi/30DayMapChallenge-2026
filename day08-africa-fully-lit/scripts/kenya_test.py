import rasterio,numpy as np,geopandas as gpd
from PIL import Image,ImageDraw
from common import *
r=rasterio.open('data/kenya_lights_u8.tif'); A=r.read().astype(float)/255  # log-scaled 0..1
T=r.transform
# 2012 monthly product: remove background
A[0]=np.clip(A[0]-np.percentile(A[0],80),0,1)*1.0
def frame(i):
    v=np.clip((A[i]-0.12)/0.6,0,1)
    g=light_layer(v,2.0,0.8)
    rgb=(BG[None,None,:]+(WARM-BG)[None,None,:]*g[...,None]).clip(0,255).astype(np.uint8)
    im=Image.new('RGB',(OW,OH),tuple(BG.astype(int)))
    y0=(OH-rgb.shape[0])//2+30
    im.paste(Image.fromarray(rgb),(0,y0))
    # country outline
    c=gpd.read_file('/home/claude/day5l/ne_50m_admin_0_countries.geojson'); k=c[c.ADMIN=='Kenya'].geometry.iloc[0]
    d=ImageDraw.Draw(im)
    for poly in getattr(k,'geoms',[k]):
        xy=[((x-T.c)/T.a, (y-T.f)/T.e + y0) for x,y in poly.exterior.coords]
        d.line(xy,fill=(60,66,84),width=1)
    return im
for i in (0,1,13):
    im=frame(i); text(im,"Night-time lights, Kenya","VIIRS Day/Night Band, annual composite",str(2012+i)); im.save(f'k{2012+i}.png')
