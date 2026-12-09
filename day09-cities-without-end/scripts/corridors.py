import numpy as np, sys, json
from scipy import ndimage as ndi
from scipy.spatial import ConvexHull
THR=int(sys.argv[1]) if len(sys.argv)>1 else 10
CLOSE=int(sys.argv[2]) if len(sys.argv)>2 else 1
frac=np.load('frac2km.npy'); pop=np.load('pop2km.npy')
x0,y0,dx,dy,W,H=np.load('grid2km.npy'); W,H=int(W),int(H)
m=frac>=THR
if CLOSE: m=ndi.binary_closing(m,structure=np.ones((3,3)),iterations=CLOSE)
lab,n=ndi.label(m,structure=np.ones((3,3)))
sizes=np.bincount(lab.ravel()); popc=np.bincount(lab.ravel(),weights=pop.ravel())
del m
big=np.nonzero(sizes>=150)[0]; big=big[big>0]
objs=ndi.find_objects(lab)
res=[]
for k in big:
    sl=objs[k-1]; sub=(lab[sl]==k); rr,cc=np.nonzero(sub)
    lat=y0+(rr+sl[0].start+0.5)*dy; lon=x0+(cc+sl[1].start+0.5)*dx
    X=lon*111.32*np.cos(np.radians(lat.mean())); Y=lat*110.57
    pts=np.c_[X,Y]
    try: hv=pts[ConvexHull(pts).vertices]
    except Exception: hv=pts
    D=np.hypot(hv[:,None,0]-hv[None,:,0],hv[:,None,1]-hv[None,:,1]); i,j=np.unravel_index(D.argmax(),D.shape)
    to=lambda p:(round(p[0]/(111.32*np.cos(np.radians(lat.mean()))),3),round(p[1]/110.57,3))
    res.append(dict(id=int(k),cells=int(sizes[k]),area_km2=int(sizes[k]*4),pop_m=round(popc[k]/1e6,2),len_km=int(D.max()),
                    end_a=to(hv[i]),end_b=to(hv[j]),centre=(round(lon.mean(),2),round(lat.mean(),2))))
res.sort(key=lambda r:-r['len_km'])
json.dump(res,open(f'corr_t{THR}_c{CLOSE}.json','w'))
np.save(f'lab_t{THR}_c{CLOSE}.npy',lab.astype(np.int32))
for r in res[:30]: print(r['len_km'],'km',r['pop_m'],'M',r['area_km2'],'km2',r['centre'],r['end_a'],r['end_b'])
