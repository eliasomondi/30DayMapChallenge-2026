"""Learn how bright a place is from settlement size, local density and roads, using Africa's well-lit countries."""
import numpy as np, geopandas as gpd, rasterio.features as rf, json
from affine import Affine
from scipy.ndimage import uniform_filter
D='/home/claude/day8u/'
T=Affine(1/120,0,-18,0,-1/120,45)
pop=np.load(D+'pop_af.npy'); dnb=np.nan_to_num(np.load(D+'dnb_median.npy')); cid=np.load(D+'cid.npy'); LIT=np.load(D+'lit.npy')
c=gpd.read_file('/home/claude/day8/data/ne_10m_admin_0_countries.geojson'); af=c[c.CONTINENT=='Africa'].reset_index(drop=True)
roads=gpd.read_file(D+'ne/ne_10m_roads.geojson'); roads=roads[roads.continent=='Africa']
road=rf.rasterize([(g,1) for g in roads.geometry],out_shape=pop.shape,transform=T,fill=0,dtype='uint8',all_touched=True)>0
np.save(D+'v2/road.npy',road)
N5=uniform_filter(pop,11,output=np.float32)*121; del c,roads
TRAIN=['Egypt','Morocco','Algeria','Tunisia','Libya','South Africa','Ghana','Gabon','eSwatini']
tid=[af.index[af.NAME==n][0]+1 for n in TRAIN if (af.NAME==n).any()]
inTrain=np.isin(cid,tid)
a=np.clip(np.floor(np.log10(N5+1)/0.25),0,27).astype(np.int16)
ratio=(pop+0.5)/(N5/121+0.5); del N5
b=np.clip(np.floor(np.log2(ratio)/0.5)+12,0,23).astype(np.int16); del ratio
r=road.astype(np.int16)
key=((a*24+b)*2+r).astype(np.int16)
cand=(pop>0.5)|road
tm=inTrain&cand
K=key[tm]; R=dnb[tm]
nk=28*24*2
med=np.full(nk,np.nan); cnt=np.bincount(K,minlength=nk)
order=np.argsort(K); Ks=K[order]; Rs=R[order]; bounds=np.searchsorted(Ks,np.arange(nk+1))
for k in range(nk):
    if bounds[k+1]-bounds[k]>=25: med[k]=np.median(Rs[bounds[k]:bounds[k+1]])
# fallback: by N5 bin and road only
key2=a*2+r; med2=np.full(56,np.nan)
for k in range(56):
    s=key2[tm]==k
    if s.sum()>=25: med2[k]=np.median(dnb[tm][s])
med2=np.where(np.isnan(med2),np.nanmax(med2),med2)
med=med.astype(np.float32); med2=med2.astype(np.float32)
pred=med[key]; nn=np.isnan(pred); pred[nn]=med2[key2[nn]]; del nn
print('road effect (median rad, road vs off-road) by N5 bin in training set:')
for ai in range(0,24,3):
    print(f' N5~10^{ai*0.25:.2f}: off {med2[ai*2]:.2f} road {med2[ai*2+1]:.2f}')
# validation on Africa's lit cells outside training
val=(~inTrain)&(cid>0)&LIT&cand
print('validation corr(log) on lit cells elsewhere:',np.corrcoef(np.log1p(pred[val]),np.log1p(dnb[val]))[0,1], 'total pred/obs',pred[val].sum()/dnb[val].sum())
tr_=tm
print('training self-check total pred/obs',pred[tr_].sum()/dnb[tr_].sum())
# utopia field: keep today's light where lit; predicted light for dark populated cells and dark road cells
dark=(cid>0)&~LIT&cand
pred=np.where(pop>0.5,np.maximum(pred,0.4),pred)
new=np.where(dark,pred,0).astype(np.float32)
np.save(D+'v2/new_rad.npy',new)
s=new[dark&(pop>0.5)]
print('dark populated cells',s.size,'pred rad pct',np.percentile(s,[10,50,90,99,99.9]))
w=pop[dark&(pop>0.5)]
for t in [0.35,1,5,20]: print(f' share of dark people in cells predicted >= {t}: {w[s>=t].sum()/w.sum():.0%}')
json.dump({'train_countries':TRAIN},open(D+'v2/model_info.json','w'))
