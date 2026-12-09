import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy.ndimage import gaussian_filter
OW,OH=1080,1350
BG=np.array([7,10,20],float); WARM=np.array([255,232,190],float); AMBER=np.array([255,170,60],float)
FO="/home/claude/fonts/"
def font(n,s,v=None):
    f=ImageFont.truetype(FO+n,int(s))
    if v: f.set_variation_by_name(v)
    return f
TITLE=font("CG.ttf",44,"SemiBold"); SUB=font("Barlow-Light.ttf",22); SMALL=font("Barlow-Light.ttf",17); YEAR=font("Barlow-Medium.ttf",30)
def light_layer(v, sigma=2.5, gain=0.7):
    v=np.clip(v,0,1); return np.clip(v+gaussian_filter(v,sigma)*gain,0,1)
def compose(layers, base=BG):
    """layers: list of (intensity HxW 0..1, color rgb)"""
    out=np.broadcast_to(base,(layers[0][0].shape+(3,))).astype(float).copy()
    for g,col in layers:
        out=out+(np.asarray(col,float)-out)*g[...,None]*0 + np.asarray(col,float)[None,None,:]*g[...,None]
    return np.clip(out,0,255).astype(np.uint8)
def text(img, title=None, sub=None, year=None, sign=True):
    d=ImageDraw.Draw(img)
    if title: d.text((60,58),title,font=TITLE,fill=(236,230,218))
    if sub: d.text((62,112),sub,font=SUB,fill=(170,166,158))
    if year: d.text((OW-60,62),year,font=YEAR,fill=(236,230,218),anchor='ra')
    if sign: d.text((OW-40,OH-34),"© Elias Omondi, 2026",font=SMALL,fill=(120,118,112),anchor='rs')
    return img
