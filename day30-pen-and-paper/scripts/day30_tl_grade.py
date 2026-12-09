import numpy as np, cv2, glob, os, sys
from PIL import Image
# Grade: B (warm and rich) + stronger light on hands; fixed white balance gains for no flicker
def tint(a,m): return np.clip(a*np.array(m,np.float32),0,1)
def sat(a,s):
    g=a.mean(2,keepdims=True); return np.clip(g+(a-g)*s,0,1)
def curve(a,c=1.0,gamma=1.0,lift=0.0):
    a=np.clip(a,0,1)**gamma; a=np.clip((a-0.5)*c+0.5,0,1); return lift+(1-lift)*a
def wb_gains(a, target=(0.96,0.955,0.94)):
    a=tint(a,(1.0,0.955,0.99)); L=a.mean(2); thr=np.quantile(L,0.97); m=(L>thr)&(L<0.995)
    return np.array(target)/a[m].mean(0)
def skinmask(b):
    hsv=cv2.cvtColor((b*255).astype(np.uint8),cv2.COLOR_RGB2HSV).astype(np.float32)
    h,s,v=hsv[...,0],hsv[...,1]/255,hsv[...,2]/255
    m=((h<=22)|(h>=172))&(s>0.25)&(v<0.62)&(v>0.04)
    m=cv2.morphologyEx(m.astype(np.uint8),cv2.MORPH_OPEN,np.ones((5,5),np.uint8))
    m=cv2.GaussianBlur(m.astype(np.float32),(0,0),6); return np.clip(m*1.4,0,1)
def grade(a, gains, lift=0.66, s=1.3):
    b=np.clip(tint(a,(1.0,0.955,0.99))*gains,0,1)
    b=curve(sat(tint(b,(1.05,1.0,0.93)),1.25),c=1.15,gamma=0.95)
    m=skinmask(b)[...,None]
    hb=b**lift; g=hb.mean(2,keepdims=True); hb=np.clip(g+(hb-g)*s,0,1); hb=tint(hb,(1.03,1.0,0.97))
    return b*(1-m)+hb*m

# Version 2: B + gentle hands, softer highlights so faint pencil shows
def grade2(a, gains, lift=0.78, s=1.2):
    b=np.clip(tint(a,(1.0,0.955,0.99))*gains*0.95,0,1)
    b=curve(sat(tint(b,(1.05,1.0,0.93)),1.22),c=1.06,gamma=1.0)
    lab=cv2.cvtColor((b*255).astype(np.uint8),cv2.COLOR_RGB2LAB)
    L=lab[...,0]; cl=cv2.createCLAHE(clipLimit=2.0,tileGridSize=(8,8)).apply(L)
    lab[...,0]=(0.5*cl+0.5*L).astype(np.uint8)
    b=cv2.cvtColor(lab,cv2.COLOR_LAB2RGB).astype(np.float32)/255
    b=np.minimum(b, 0.94)  # keep paper off pure white
    m=skinmask(b)[...,None]
    hb=b**lift; g=hb.mean(2,keepdims=True); hb=np.clip(g+(hb-g)*s,0,1); hb=tint(hb,(1.03,1.0,0.97))
    return b*(1-m)+hb*m
