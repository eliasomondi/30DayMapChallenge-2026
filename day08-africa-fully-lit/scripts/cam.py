import numpy as np, rasterio
from PIL import Image
from common import *
class Layer:
    def __init__(self, arr, lon0, lat0, res):
        self.lon0,self.lat0,self.res=lon0,lat0,res
        self.levels=[(Image.fromarray(arr.astype(np.float32),'F'),res)]
        a=arr.astype(np.float32)
        for k in range(4):
            a=a[:a.shape[0]//2*2,:a.shape[1]//2*2]; a=(a[0::2,0::2]+a[1::2,0::2]+a[0::2,1::2]+a[1::2,1::2])/4
            self.levels.append((Image.fromarray(a,'F'),res*2**(k+1)))
    def view(self, cx, cy, dpp, w=OW, h=OH):
        # cx,cy centre lon/lat, dpp degrees per output pixel
        im,res=self.levels[0]
        for L,r in self.levels:
            if r<=dpp*1.01: im,res=L,r
        x0=(cx-w/2*dpp-self.lon0)/res; x1=(cx+w/2*dpp-self.lon0)/res
        y0=(self.lat0-(cy+h/2*dpp))/res; y1=(self.lat0-(cy-h/2*dpp))/res
        out=im.transform((w,h),Image.EXTENT,(x0,y0,x1,y1),Image.BILINEAR,fillcolor=0)
        return np.asarray(out)
def lerp(a,b,t): return a+(b-a)*t
def ease(t): t=min(max(t,0),1); return t*t*(3-2*t)
def zoom_path(v0,v1,t):
    # v=(cx,cy,dpp); log-interp scale
    t=ease(t); d=np.exp(lerp(np.log(v0[2]),np.log(v1[2]),t))
    s=(d-v0[2])/(v1[2]-v0[2]) if v1[2]!=v0[2] else t
    return (lerp(v0[0],v1[0],s),lerp(v0[1],v1[1],s),d)
