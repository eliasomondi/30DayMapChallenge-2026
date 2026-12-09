import numpy as np
from PIL import Image, ImageDraw, ImageFont
S=2; W=1080
INK=(36,34,31); SUB=(118,112,103); LANDBG=(229,225,216)
GREEN=[(0,LANDBG),(0.08,(214,222,186)),(0.3,(150,185,110)),(0.6,(62,128,70)),(1,(16,66,44))]
ROOT=[(0,LANDBG),(0.08,(232,212,178)),(0.3,(205,156,98)),(0.6,(150,90,48)),(1,(78,42,24))]
def ramp(stops,v):
    t=np.array([s[0] for s in stops]); c=np.array([s[1] for s in stops],float)
    return np.stack([np.interp(v,t,c[:,i]) for i in range(3)],-1)
def bar(stops,gamma,w,h):
    p=(np.arange(w)+0.5)/w
    col=ramp(stops,p**gamma).astype(np.uint8)
    return Image.fromarray(np.repeat(col[None],h,0)).convert('RGBA')
f=ImageFont.truetype('/home/claude/fonts/Barlow-Medium.ttf',13*S)
im=Image.new('RGBA',(W*S,W*S),(0,0,0,0)); d=ImageDraw.Draw(im)
cy=236*S; bh=7*S; bw=110*S
def txt(x,s,anchor='lm'): d.text((x,cy),s,font=f,fill=INK,anchor=anchor)
# left: share
x=46*S; txt(x,'0%'); x+=int(d.textlength('0%',font=f))+6*S
im.paste(bar(ROOT,1.6,bw,bh),(x,cy-bh//2)); x+=bw+6*S
txt(x,'100%'); x+=int(d.textlength('100%',font=f))+22*S
d.rectangle((x,cy-bh//2,x+bh*2,cy+bh//2),fill=LANDBG,outline=(200,193,180),width=S); x+=bh*2+6*S
txt(x,'under 1.5 t C/ha')
# right: above ground, right-aligned to 1034
xr=1034*S; lab='150+ t C/ha'; lw=int(d.textlength(lab,font=f))
txt(xr,lab,'rm'); xb=xr-lw-6*S-bw
im.paste(bar(GREEN,0.5,bw,bh),(xb,cy-bh//2))
txt(xb-6*S,'0','rm')
im.resize((W,W),Image.LANCZOS).save('/tmp/d15/legend.png')
