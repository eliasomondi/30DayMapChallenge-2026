import rasterio,numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt, gaussian_filter
from common import *
GOLD=np.array([255,196,110.]); TEAL=np.array([110,220,210.]); SOLAR=np.array([235,240,255.]); GRIDC=np.array([120,170,255.])
def load(s):
    r=rasterio.open(f'data/site_{s}.tif'); a=r.read().astype(np.float32); T=r.transform
    bld=a[0]/255; light=np.clip((a[2]/255-0.12)/0.5,0,1); tech=a[3].astype(int); grid=a[4]>0
    dgrid=distance_transform_edt(~grid)*T.a*111  # km approx
    return dict(bld=bld,light=light,tech=tech,grid=grid,dgrid=dgrid,T=T)
def render(S, t_grid=1.0, t_mg=1.0, t_shs=1.0, show_grid=1.0, bld_vis=1.0):
    b=S['bld']; tech=S['tech']
    # base: dark ground, buildings faint grey-blue
    out=np.broadcast_to(BG,(b.shape+(3,))).copy()
    out+= (np.array([70,78,100.])-BG)*np.clip(b*1.6,0,1)[...,None]*bld_vis
    # today's lights
    l=light_layer(S['light'],2.0,0.8); out+= (WARM-out)*l[...,None]
    # new connections
    dmax=S['dgrid'][tech==1].max() if (tech==1).any() else 1
    gmask=(tech==1)&(S['dgrid']<=t_grid*dmax+1e-6)
    for m,col,k in [(gmask,GOLD,1.0),((tech==2)*(t_mg>0),TEAL,t_mg),((tech==3),SOLAR,t_shs)]:
        v=np.clip(b*2.2,0,1)*m*k
        if col is SOLAR: v=v*0.75
        g=np.clip(v+gaussian_filter(v,2.5)*1.2,0,1)
        out+=(col-out)*g[...,None]
    if show_grid>0:
        gl=gaussian_filter(S['grid'].astype(float),0.8); gl=np.clip(gl*2.5,0,1)*show_grid
        out+=(GRIDC-out)*gl[...,None]*0.8
    return Image.fromarray(np.clip(out,0,255).astype(np.uint8))
if __name__=='__main__':
    S=load('ngr')
    for i,(tg,ts) in enumerate([(0,0),(0.5,0),(1,1)]):
        render(S,tg,0,ts).crop((300,200,1380,1550)).resize((540,675)).save(f'sng{i}.png')
    from PIL import Image as I
    c=I.new('RGB',(1620,675)); [c.paste(I.open(f'sng{i}.png'),(i*540,0)) for i in range(3)]; c.save('sng.jpg')
