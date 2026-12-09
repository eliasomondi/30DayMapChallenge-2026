import numpy as np, rasterio
from rasterio.windows import Window
B=rasterio.open('raw/GHS_BUILT_S_E2020_GLOBE_R2023A_4326_30ss_V1_0.tif')
P=rasterio.open('/home/claude/day8u/GHS_POP_E2025_GLOBE_R2023A_4326_30ss_V1_0.tif')
H2=B.height//2; W2=B.width//2
frac=np.zeros((H2,W2),np.uint8); pop=np.zeros((H2,W2),np.float32)
poff=round((B.transform.c-P.transform.c)/P.transform.a)  # column offset of pop vs built
print('pop col offset',poff, P.width, B.width)
for r0 in range(0,H2*2,2000):
    n=min(2000,H2*2-r0)
    b=B.read(1,window=Window(0,r0,W2*2,n)).astype(np.float32)
    lat=B.transform.f+(r0+np.arange(n)+0.5)*B.transform.e
    area=(B.transform.a*111320)**2*np.cos(np.radians(lat))
    f=b/area[:,None]
    f2=f.reshape(n//2,2,W2,2).mean(axis=(1,3))
    frac[r0//2:r0//2+n//2]=np.clip(f2*100,0,100).astype(np.uint8)
    p=P.read(1,window=Window(poff,r0,W2*2,n),boundless=True,fill_value=0).astype(np.float32); p[p<0]=0
    pop[r0//2:r0//2+n//2]=p.reshape(n//2,2,W2,2).sum(axis=(1,3))
np.save('frac2km.npy',frac); np.save('pop2km.npy',pop)
T=B.transform
np.save('grid2km.npy',np.array([T.c,T.f,T.a*2,T.e*2,W2,H2]))
print('done', pop.sum()/1e9, (frac>=10).sum())
