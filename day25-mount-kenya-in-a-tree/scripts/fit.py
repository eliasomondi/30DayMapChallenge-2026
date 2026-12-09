import numpy as np, rasterio
from rasterio.merge import merge
from scipy.ndimage import gaussian_filter, map_coordinates
from PIL import Image
a=np.array(Image.open('/mnt/user-data/uploads/Downloads/30DayMapChallenge_Day25/day25_mount_kenya_in_a_tree.png').convert('RGB')).astype(float)
step=3
ys,xs=np.mgrid[560:2560:step,200:2200:step]
px,py=1200.,1560.
rr=np.hypot(xs-px,ys-py); keep=rr<900
img=a[ys,xs]; L=img.mean(2)
# line mask: darker than local tan
from scipy.ndimage import uniform_filter
Lf=uniform_filter(a.mean(2),25)[ys,xs]
line=((Lf-L)>12)&keep
print('line frac',line[keep].mean())
fs=[rasterio.open('/mnt/user-data/uploads/Downloads/day5_Copernicus_DSM_COG_30_%s_DEM.tif'%t) for t in ['N00_00_E037_00','S01_00_E037_00']]
dem,T=merge(fs,bounds=(36.9,-0.6,37.72,0.3)); dem=dem[0].astype(float)
lat0,lon0=-0.1521,37.3084
kx=111.32*np.cos(np.radians(lat0)); ky=110.57
best=[]
for sig in [0,1,2,3,4,6]:
    d=gaussian_filter(dem,sig) if sig else dem
    for s in np.arange(30,52,1.0):
        ekm=(xs-px)/s; nkm=-(ys-py)/s
        lon=lon0+ekm/kx; lat=lat0+nkm/ky
        c=(lon-T.c)/T.a-0.5; r=(lat-T.f)/T.e-0.5
        z=map_coordinates(d,[r[keep],c[keep]],order=1)
        # predicted line: distance to nearest 50 m multiple in metres scaled by gradient: use frac near 0
        g=np.hypot(*np.gradient(d))  # m per pixel(90m)
        gz=map_coordinates(g,[r[keep],c[keep]],order=1)
        # metres per image pixel = gz/90 * (1000/s)
        mpp=gz/90*(1000/s)+1e-6
        dist_px=np.abs(((z+25)%50)-25)/mpp
        pred=dist_px<2.0
        lk=line[keep]
        score=np.corrcoef(pred,lk)[0,1]
        best.append((score,sig,s))
best.sort(reverse=True); print(best[:8])
