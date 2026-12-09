import numpy as np, cv2
from PIL import Image, ImageFont, ImageDraw, ImageFilter
FD='/home/claude/fonts/'
im=Image.open('day18_null_island.png').convert('RGB'); A=np.array(im)
H,W=A.shape[:2]
def font(fn,var,sz):
    f=ImageFont.truetype(FD+fn,sz)
    if var: f.set_variation_by_name(var)
    return f
def tmask(text,f,xy):
    t=Image.new('L',(W,H),0); ImageDraw.Draw(t).text(xy,text,font=f,fill=255); return np.array(t)
B=font('Barlow-Regular.ttf',None,24); BIG=font('CG.ttf','SemiBold',74)
jobs=[ # old, new, font, origin, recentre
 ('1,418,005','1,431,656',BIG,(1540,1094),False),
 ('400,936','401,026',B,(993,1149),True),
 ('214,243','214,423',B,(1372,513),True),
 ('52,998','53,617',B,(747,532),True),
 ('69,157','69,174',B,(748,863),True),
 ('19,472','19,507',B,(2181,535),True),
 ('19,170','19,305',B,(2089,765),True),
 ('147,048 rice plants, 518 bearded dragons,','147,065 rice plants, 518 bearded dragons,',B,(1543,1213),False),
 ('34 roe deer and 3 lions','39 roe deer and 3 lions',B,(1544,1245),False),
]
draws=[]
allmask=np.zeros((H,W),np.uint8)
for old,new,f,(x,y),rc in jobs:
    om=tmask(old,f,(x,y))
    sel=om>128; col=np.percentile(A[sel],90,axis=0).astype(int)
    k=11 if f is BIG else 9
    allmask|=cv2.dilate((om>20).astype(np.uint8)*255,np.ones((k,k),np.uint8))
    if rc: x=x+(f.getlength(old)-f.getlength(new))/2
    draws.append((new,f,(x,y),tuple(col)))
out=cv2.inpaint(A,allmask,6,cv2.INPAINT_TELEA)
img=Image.fromarray(out)
for new,f,xy,col in draws:
    m=Image.fromarray(tmask(new,f,xy)).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(3))
    a=np.array(m).astype(float)/255*0.85
    o=np.array(img).astype(float); o=o*(1-a[...,None])+np.array([12,16,24])*a[...,None]
    img=Image.fromarray(o.astype(np.uint8)); ImageDraw.Draw(img).text(xy,new,font=f,fill=col)
# footer
F=font('Barlow-Regular.ttf',None,23)
pre='Occurrence records with coordinates exactly 0, 0 in GBIF, the Global Biodiversity Information Facility, on '
x0=69+F.getlength(pre)+2
d=ImageDraw.Draw(img); d.rectangle((x0-1,1514,W-1,1552),fill=(13,19,30))
d.text((x0,1520),'18 November 2026. Each line starts in the country the record names.',font=F,fill=(190,193,199))
img.save('day18_null_island_new.png')
img.crop((1300,1050,1900,1290)).save('c1.png'); img.crop((600,480,1500,900)).save('c2.png')
img.crop((850,1100,1200,1200)).save('c3.png'); img.crop((2050,500,2350,800)).save('c4.png')
img.crop((800,1505,1800,1560)).save('c5.png')
