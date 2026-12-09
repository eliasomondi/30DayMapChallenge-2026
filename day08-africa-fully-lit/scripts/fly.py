import os, rasterio, numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import distance_transform_edt, gaussian_filter, uniform_filter
from common import *
from cam import ease, lerp, zoom_path
GOLD=np.array([255,196,110.]); TEAL=np.array([90,225,210.]); SOLAR=np.array([225,235,255.]); GRIDC=np.array([110,160,255.])
SITES={}
def load(s, A=None, M=None):
    r=rasterio.open(f'data/site_{s}.tif'); a=r.read().astype(np.float32); T=r.transform
    bld=a[0]/255; light=np.clip((a[2]/255-0.12)/0.5,0,1); tech=a[3].astype(int); grid=a[4]>0
    import os
    if s=='kpk': light=np.clip(gaussian_filter(light,7)*2.2,0,1)
    if os.path.exists(f'data/tech2_{s}.tif'):
        t2=rasterio.open(f'data/tech2_{s}.tif').read(1).astype(int); tech=t2[:tech.shape[0],:tech.shape[1]]
    S_lines=None
    if os.path.exists(f'data/lines_{s}.npz'):
        z=np.load(f'data/lines_{s}.npz'); S_lines=(z['mapped']/255.,z['modelled']/255.)
        grid=(z['mapped']>0)|(z['modelled']>0)
    dgrid=distance_transform_edt(~grid)*T.a*111 if grid.any() else np.full(grid.shape,999.)
    S=dict(bld=bld,light=light,tech=tech,grid=grid,dgrid=dgrid,lon0=T.c,lat0=T.f,res=T.a)
    # precompute static pieces
    S['lightg']=light_layer(light,2.0,0.8)
    S['bv']=np.clip(bld*10,0,1)
    if os.path.exists(f'data/pred_{s}.tif'):
        pr=rasterio.open(f'data/pred_{s}.tif').read().astype(np.float32)/255
        pr=pr[:, :bld.shape[0], :bld.shape[1]]
        lvl=np.clip((pr[0]-0.03)/0.45,0,1)
        S['bf']=gaussian_filter(0.45+1.15*lvl+0.35*pr[1],4)
    if S_lines is not None:
        S['gl']=np.clip(gaussian_filter(S_lines[0],0.7)*1.6,0,1)*1.0+np.clip(gaussian_filter(S_lines[1],0.6)*1.3,0,1)*0.45
        S['gl']=np.clip(S['gl'],0,1); S['gl_mapped']=S_lines[0].any()
    else:
        S['gl']=np.clip(gaussian_filter(grid.astype(float),0.8)*2.5,0,1)
    S['bounds']=(T.c, T.c+T.a*bld.shape[1], T.f+T.e*bld.shape[0], T.f)
    return S
def glow(v): return np.clip(v+gaussian_filter(v,2.5)*1.2,0,1)
def render(S, bld_vis=1.0, show_grid=0.0, t_grid=0.0, t_mg=0.0, t_shs=0.0):
    b=S['bld']; tech=S['tech']; bv=np.clip(S['bv']*S.get('bf',1.0),0,1.6)
    out=np.broadcast_to(BG,(b.shape+(3,))).copy()
    out+=(np.array([62,70,94.])-BG)*np.clip(b*S.get('bgain',6),0,1)[...,None]*bld_vis
    out+=(WARM-out)*S['lightg'][...,None]
    if show_grid>0: out+=(GRIDC-out)*S['gl'][...,None]*show_grid
    if t_grid>0 and (tech==1).any():
        dmax=np.percentile(S['dgrid'][tech==1],99.5)
        m=(tech==1)*np.clip((t_grid*dmax-S['dgrid'])/1.0+1,0,1)
        out+=(GOLD-out)*glow(bv*m)[...,None]
    if t_mg>0: out+=(TEAL-out)*glow(bv*(tech==2)*t_mg)[...,None]
    if t_shs>0: out+=(SOLAR-out)*(glow(bv*(tech==3))*0.8*t_shs)[...,None]
    return Image.fromarray(np.clip(out,0,255).astype(np.uint8))
def view_rgb(im, S, v, w=OW, h=OH):
    cx,cy,dpp=v; res=S['res']
    x0=(cx-w/2*dpp-S['lon0'])/res; x1=(cx+w/2*dpp-S['lon0'])/res
    y0=(S['lat0']-(cy+h/2*dpp))/res; y1=(S['lat0']-(cy-h/2*dpp))/res
    return im.transform((w,h),Image.EXTENT,(x0,y0,x1,y1),Image.BILINEAR)
def site_mask(S, v, w=OW, h=OH):
    cx,cy,dpp=v; L,R,B,T=S['bounds']
    X=(np.arange(w)-w/2)*dpp+cx; Y=cy-(np.arange(h)-h/2)*dpp
    fx=np.clip(np.minimum(X-L,R-X)/(0.08*(R-L)),0,1); fy=np.clip(np.minimum(Y-B,T-Y)/(0.08*(T-B)),0,1)
    return fy[:,None]*fx[None,:]
def site_view(S):
    L,R,B,T=S['bounds']; return ((L+R)/2,(B+T)/2,max((R-L)/OW,(T-B)/OH)*0.98)
def best_view(S, dpp=0.0004):
    b=S['bld']; res=S['res']; h,w=b.shape
    hw=int(OW/2*dpp/res)+2; hh=int(OH/2*dpp/res)+2
    sm=uniform_filter((b>0).astype(float)*(S['tech']>0),size=301)
    sm[:hh,:]=0; sm[-hh:,:]=0; sm[:,:hw]=0; sm[:,-hw:]=0
    iy,ix=np.unravel_index(np.argmax(sm),sm.shape)
    return (S['lon0']+ix*res, S['lat0']-iy*res, dpp)
def best_view_mg(S, dpp=0.0002):
    b=S['bld']; res=S['res']
    hw=int(OW/2*dpp/res)+2; hh=int(OH/2*dpp/res)+2
    sm=uniform_filter((b>0).astype(float)*(S['tech']==2)*2+(b>0)*(S['tech']==3),size=int(OW*dpp/res))
    sm[:hh,:]=0; sm[-hh:,:]=0; sm[:,:hw]=0; sm[:,-hw:]=0
    iy,ix=np.unravel_index(np.argmax(sm),sm.shape)
    return (S['lon0']+ix*res, S['lat0']-iy*res, dpp)
