# Project 1 km cells to LAEA canvas grid: today radiance (mean) and dark population (sum)
import numpy as np
from pyproj import Transformer
NEW=np.load('v2/new_rad.npy'); pop=np.load('pop_af.npy'); dnb=np.load('dnb_median.npy'); cid=np.load('cid.npy')
LIT=np.load('lit.npy')
PROJ="+proj=laea +lon_0=18 +lat_0=1 +datum=WGS84 +units=m"
tr=Transformer.from_crs("EPSG:4326",PROJ,always_xy=True)
W,H=2400,3000; KM=3.35
X0=-1200*KM*1000-150e3; Y0=1500*KM*1000+300e3   # canvas top-left in metres (tuned)
np.save('canvas.npy',np.array([X0,Y0,KM*1000,W,H]))
rad_sum=np.zeros(H*W); rad_n=np.zeros(H*W); dark=np.zeros(H*W); allpop=np.zeros(H*W); land=np.zeros(H*W); new_sum=np.zeros(H*W)
rows=pop.shape[0]
for r0 in range(0,rows,400):
    r1=min(rows,r0+400)
    rr,cc=np.mgrid[r0:r1,0:pop.shape[1]]
    lon=-18+(cc+0.5)/120; lat=45-(rr+0.5)/120
    x,y=tr.transform(lon.ravel(),lat.ravel())
    px=((x-X0)/(KM*1000)).astype(int); py=((Y0-y)/(KM*1000)).astype(int)
    ok=(px>=0)&(px<W)&(py>=0)&(py<H)
    i=(py*W+px)[ok]
    d=dnb[r0:r1].ravel()[ok]; p=pop[r0:r1].ravel()[ok]; a=cid[r0:r1].ravel()[ok]>0
    fin=np.isfinite(d)
    np.add.at(rad_sum,i[fin],d[fin]); np.add.at(rad_n,i[fin],1)
    dk=a&(~LIT[r0:r1].ravel()[ok])
    np.add.at(dark,i[dk],p[dk]); nv=NEW[r0:r1].ravel()[ok]; np.add.at(new_sum,i[a],nv[a]); np.add.at(allpop,i[a],p[a]); np.add.at(land,i[a],1)
rad=np.where(rad_n>0,rad_sum/np.maximum(rad_n,1),0)
np.savez_compressed('v2/canvas_grids.npz',new=(new_sum/np.maximum(land,1)).reshape(H,W),rad=rad.reshape(H,W),dark=dark.reshape(H,W),pop=allpop.reshape(H,W),land=land.reshape(H,W))
print('dark total',dark.sum()/1e6,'pop',allpop.sum()/1e6)
