import re, numpy as np
from PIL import Image
t=open('raw/colormap.xml').read()
e=re.findall(r'rgb="(\d+),(\d+),(\d+)" transparent="(\w+)" sourceValue="\[([-\d.]+),([-\d.]+)[\)\]]"',t)
lut=np.full(256,np.nan,np.float32)
for r,g,b,tr,lo,hi in e:
    if tr=='true': continue
    lo=float(lo); hi=float(hi); lut[int(r)] = lo if hi>900 else (lo+hi)/2
dates=['2025-01-20','2025-03-10','2025-04-25','2025-06-15','2025-08-05','2025-10-01','2025-11-20']
LONS=range(-18,52,10); LATS=range(-35,38,10)
W=len(LONS)*1200; H=len(LATS)*1200
med=np.full((H,W),np.nan,np.float32); cnt=np.zeros((H,W),np.uint8)
import warnings; warnings.filterwarnings('ignore')
for i,lo in enumerate(LONS):
    for j,la in enumerate(LATS):
        st=np.full((len(dates),1200,1200),np.nan,np.float32)
        for di,d in enumerate(dates):
            a=np.asarray(Image.open(f'raw/{d}_{lo}_{la}.png').convert('RGBA'))
            v=lut[a[...,0]]; v[a[...,3]==0]=np.nan; st[di]=v
        row0=(len(LATS)-1-j)*1200
        med[row0:row0+1200,i*1200:i*1200+1200]=np.nanmedian(st,0)
        cnt[row0:row0+1200,i*1200:i*1200+1200]=np.isfinite(st).sum(0)
np.save('dnb_median.npy',med.astype(np.float32)); np.save('dnb_count.npy',cnt.astype(np.uint8))
print(W,H,'top lat',LATS[-1]+10, np.nanpercentile(med,[50,90,99,99.9]), (cnt==0).mean())
