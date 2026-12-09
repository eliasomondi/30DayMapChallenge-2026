import numpy as np, rasterio, os
from PIL import Image, ImageDraw
from common import *
from cam import *
FPS=30
PRED_LO, PRED_SPAN, PRED_G, VILLAGE_FLOOR = 0.02, 0.45, 1.4, 0.3
def rd(n,rows=3650): return rasterio.open(f'data/{n}.tif').read(1)[:rows].astype(np.float32)/255
import geopandas as gpd
from rasterio.features import rasterize
from rasterio.transform import from_origin
from scipy.ndimage import gaussian_filter as _gf
_c=gpd.read_file('/home/claude/day5l/ne_50m_admin_0_countries.geojson')
_af=_c[_c.CONTINENT.isin(['Africa'])]
AFM=rasterize([(g,1) for g in _af.geometry.buffer(0.15)],out_shape=(3650,3500),transform=from_origin(-18,38.02,0.02,0.02)).astype(np.float32)
AFM=np.clip(_gf(AFM,3)*1.5,0,1)
LT=Layer(np.clip((rd('af_light')-0.15)/0.55,0,1)*AFM,-18,38.02,0.02)
DPa=np.clip((rd('af_darkpop')-0.30)/0.42,0,1)**1.4*AFM
DIST=rasterio.open('data/af_dist.tif').read(1)[:3650].astype(np.float32)
# 2030 brightness: calibrated radiance by GHSL settlement class (new towns brightest), with a soft village floor
if os.path.exists('data/af_pred.tif'):
    _pr=rasterio.open('data/af_pred.tif').read()[:, :3650].astype(np.float32)/255
    _pr=np.pad(_pr,((0,0),(0,max(0,3650-_pr.shape[1])),(0,0)))[:, :3650, :3500]
    NRa=np.clip((_pr[0]-PRED_LO)/PRED_SPAN,0,1)**PRED_G
    DPa=np.maximum(NRa, DPa*VILLAGE_FLOOR)*AFM
    _raw=rd('af_light'); _rad=np.expm1(_raw*np.log(101))*(1+_pr[2][:_raw.shape[0],:_raw.shape[1]])
    LT30=Layer(np.clip((np.log1p(_rad)/np.log(101)-0.15)/0.55,0,1)*AFM,-18,38.02,0.02)
else:
    LT30=None
DP=Layer(DPa,-18,38.02,0.02)
DS=Layer(DIST,-18,38.02,0.02)
NEW=np.array([255,196,110.])
CONT=(17.3,1.5,0.0715); KEN=(38.0,0.3,0.0085)
K=rasterio.open('data/kenya_lights_u8.tif').read().astype(np.float32)/255
K[0]=np.clip(K[0]-np.percentile(K[0],80),0,1)
KL=[Layer(np.clip((K[i]-0.10)/0.6,0,1),33.5,5.5,1/120) for i in range(14)]
HOT=np.array([255,238,212.])
from scipy.ndimage import gaussian_filter as _gf2
def add_new(rgb, nd, col, k=1.0, sig=1.3, core_w=0.85):
    # soft amber for villages, hot white cores for towns and new centres
    b=light_layer(nd,sig,0.8)
    rgb=rgb+(col-rgb)*np.clip(b*1.15*k,0,0.92)[...,None]
    core=np.clip((nd-0.55)/0.4,0,1)*min(k,1.0)
    if core.max()>0:
        c=np.clip(core+_gf2(core,2.2)*1.1,0,1); rgb=rgb+(HOT-rgb)*(c*core_w)[...,None]
    return rgb
def shade(today, new=None, newcol=NEW, sig=1.3):
    a=light_layer(today,sig,0.9)
    rgb=BG[None,None,:]+(WARM-BG)[None,None,:]*a[...,None]
    if new is not None:
        rgb=add_new(rgb,new,newcol,sig=sig)
    return Image.fromarray(np.clip(rgb,0,255).astype(np.uint8))
def overlay(im,title=None,sub=None,corner=None,alpha=1.0):
    if alpha<=0: return im
    d=ImageDraw.Draw(im,'RGBA'); a=int(255*alpha)
    if title: d.text((60,58),title,font=TITLE,fill=(236,230,218,a))
    if sub: d.text((62,112),sub,font=SUB,fill=(170,166,158,a))
    if corner: d.text((OW-60,62),corner,font=YEAR,fill=(236,230,218,a),anchor='ra')
    d.text((OW-40,OH-34),"© Elias Omondi, 2026",font=SMALL,fill=(120,118,112,255),anchor='rs')
    return im
class Writer:
    def __init__(s,d): s.d=d; os.makedirs(d,exist_ok=True); s.n=0
    def add(s,im): im.save(f'{s.d}/{s.n:05d}.jpg',quality=92); s.n+=1
def cont_frame(v, newfrac=1.0, distcut=None, coast=True, grow=None):
    grow = newfrac if grow is None else grow
    t=LT.view(*v)
    if LT30 is not None and grow>0: t=t*(1-grow)+LT30.view(*v)*grow
    nd=DP.view(*v)
    if distcut is not None:
        ds=DS.view(*v); nd=nd*np.clip((distcut-ds)/4.0,0,1)
    im=shade(t, nd*newfrac)
    return draw_lines(im,v,COAST) if coast else im
COAST=[]; BORD=[]
_u=_af.geometry.buffer(0).union_all()
for p in getattr(_u,'geoms',[_u]):
    if p.area>0.05: COAST.append(np.array(p.exterior.coords))
KENYA=[np.array(p.exterior.coords) for p in getattr(_c[_c.ADMIN=='Kenya'].geometry.iloc[0],'geoms',[_c[_c.ADMIN=='Kenya'].geometry.iloc[0]])]
def draw_lines(im, v, lines, col=(46,52,72), width=1):
    cx,cy,dpp=v; d=ImageDraw.Draw(im)
    for xy in lines:
        px=np.c_[(xy[:,0]-cx)/dpp+OW/2, (cy-xy[:,1])/dpp+OH/2]
        d.line([tuple(p) for p in px],fill=col,width=width)
    return im
def rewind_icon(im, x=OW-60, y=74, a=255):
    d=ImageDraw.Draw(im,'RGBA')
    for k in (0,1):
        x1=x-k*22; d.polygon([(x1,y-11),(x1,y+11),(x1-20,y)],fill=(236,230,218,a))
    return im

def kframe(y, v=None):
    v=v or KEN
    if isinstance(y,tuple):
        a,b,t=y; im=Image.blend(shade(KL[a].view(*v)),shade(KL[b].view(*v)),t)
    else: im=shade(KL[y].view(*v))
    draw_lines(im,v,COAST); return draw_lines(im,v,KENYA,col=(70,78,104))
