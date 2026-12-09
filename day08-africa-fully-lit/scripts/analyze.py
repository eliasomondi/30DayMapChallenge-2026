import numpy as np, geopandas as gpd, rasterio.features as rf, json, pandas as pd
from affine import Affine
T=Affine(1/120,0,-18,0,-1/120,45)
pop=np.load('pop_af.npy'); dnb=np.load('dnb_median.npy')
from scipy.ndimage import maximum_filter
LIT=maximum_filter(np.nan_to_num(dnb),3)>=0.35; np.save('lit.npy',LIT)
c=gpd.read_file('/home/claude/day8/data/ne_10m_admin_0_countries.geojson')
af=c[c.CONTINENT=='Africa'].reset_index(drop=True)
cid=rf.rasterize([(g,i+1) for i,g in enumerate(af.geometry)],out_shape=pop.shape,transform=T,fill=0,dtype='int16')
np.save('cid.npy',cid)
res={}
for thr in [0]:
    lit=LIT
    tot=pop[cid>0].sum(); dark=pop[(cid>0)&~lit].sum()
    res[thr]=(tot/1e6,dark/1e6)
    print(thr, round(tot/1e6), round(dark/1e6), round(dark/tot*100,1))
lit=LIT; m=cid>0
df=pd.DataFrame({'cid':cid[m],'pop':pop[m],'dark':np.where(lit[m],0,pop[m])}).groupby('cid').sum()
df['name']=af.NAME.values[df.index-1]; df['share']=df.dark/df['pop']
df=df.sort_values('dark',ascending=False); print(df.head(20).round(2).to_string())
print('kenya', df[df.name=='Kenya'].round(3).to_string())
df.to_csv('country_dark.csv')
