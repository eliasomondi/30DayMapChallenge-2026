import numpy as np, sys
from scipy import ndimage as ndi
def lum(a): return a[...,0]*0.3+a[...,1]*0.59+a[...,2]*0.11
def protect_mask(last):
    L=lum(last.astype(float))
    br=L>200
    lab,n=ndi.label(br); sz=ndi.sum(br,lab,range(1,n+1))
    big=np.isin(lab,np.where(sz>12)[0]+1)
    # only text-like bright (white) pixels not cream background: cream is also >200 -> exclude cream by colour
    cream=(np.abs(last.astype(int)-[246,242,234]).sum(2)<25)
    lab2,n2=ndi.label(cream); sz2=ndi.sum(cream,lab2,range(1,n2+1))
    bigcream=np.isin(lab2,np.where(sz2>200)[0]+1)
    text=big&~bigcream
    return ndi.binary_dilation(text,iterations=4), bigcream
def fix(f,prot):
    a=f.astype(float); L=lum(a)
    med=ndi.median_filter(L,size=5)
    cand=(L-med>18)&~prot
    lab,n=ndi.label(cand,structure=np.ones((3,3)))
    if n==0: return f,0
    sz=ndi.sum(cand,lab,range(1,n+1))
    small=np.isin(lab,np.where(sz<=6)[0]+1)
    m=ndi.binary_dilation(small,iterations=1)
    # replacement: median per channel from 7x7 excluding masked -> approximate via median filter on image where masked set to nan-ish: use iterative fill
    out=a.copy()
    for c in range(3):
        ch=a[...,c].copy(); ch[m]=np.nan
        # fill with mean of valid neighbours in 5x5
        v=np.nan_to_num(ch); w=(~np.isnan(ch)).astype(float)
        k=np.ones((5,5))
        num=ndi.convolve(v,k,mode='nearest'); den=ndi.convolve(w,k,mode='nearest')
        fill=num/np.maximum(den,1e-6)
        out[...,c]=np.where(m,fill,a[...,c])
    return out.clip(0,255).astype(np.uint8), int(small.sum())
import numpy as np
from scipy import ndimage as ndi
def lum(a): return a[...,0]*0.3+a[...,1]*0.59+a[...,2]*0.11
def fix(f,prot):
    a=f.astype(float); L=lum(a)
    med=ndi.median_filter(L,size=5)
    C=(L-med>7)&~prot
    lab,n=ndi.label(C,structure=np.ones((3,3)))
    if n==0: return f,0
    sz=ndi.sum(C,lab,range(1,n+1))
    labD=ndi.grey_dilation(lab,size=(3,3))
    R=(labD>0)&~C
    creamish=(L>190)|(np.abs(a-[246,242,234]).sum(2)<60)
    bad=np.unique(labD[R&creamish])
    keep=np.setdiff1d(np.where(sz<=4)[0]+1,bad)
    m=np.isin(lab,keep)
    if not m.any(): return f,0
    out=a.copy(); k=np.ones((3,3))
    w=(~m).astype(float); den=ndi.convolve(w,k,mode='nearest')
    for c in range(3):
        num=ndi.convolve(a[...,c]*w,k,mode='nearest')
        out[...,c]=np.where(m,num/np.maximum(den,1e-6),a[...,c])
    return out.clip(0,255).astype(np.uint8), int(m.sum())
import numpy as np, subprocess, sys
from PIL import Image
from fixholes import protect_mask
from fixholes2 import fix
W,H=1920,1080
src='out/day20_world_sized_by_forests.mp4'
last=np.array(Image.open('full.png').convert('RGB')); prot,_=protect_mask(last)
dec=subprocess.Popen(['ffmpeg','-v','error','-i',src,'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-crf','16','-preset','slow','-pix_fmt','yuv420p','-movflags','+faststart','fixed.mp4'],stdin=subprocess.PIPE)
n=0;tot=0
while True:
    b=dec.stdout.read(W*H*3)
    if len(b)<W*H*3: break
    f=np.frombuffer(b,np.uint8).reshape(H,W,3)
    o,k=fix(f,prot); tot+=k; n+=1
    enc.stdin.write(o.tobytes())
enc.stdin.close(); enc.wait(); print(n,tot)
