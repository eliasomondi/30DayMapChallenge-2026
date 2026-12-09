import numpy as np, cv2
from PIL import Image
rgb = np.asarray(Image.open('ske3.jpg').convert('RGB')).astype(np.float32)/255
hs = np.asarray(Image.open('hs_isl.jpg').convert('L')).astype(np.float32)/255
flat = np.median(hs[1800:2600, 1400:2300])
nod = cv2.dilate((hs < 0.02).astype(np.uint8), np.ones((5,5),np.uint8)) > 0
hs[nod] = flat
mult = np.clip(hs/flat, 0.55, 1.35)
mult = cv2.GaussianBlur(mult, (0,0), 0.8)
rgb = np.clip(rgb * (1 + 0.5*(mult-1))[...,None], 0, 1)
lab = cv2.cvtColor((rgb*255).astype(np.uint8), cv2.COLOR_RGB2LAB)
cl = cv2.createCLAHE(clipLimit=1.6, tileGridSize=(10,12))
L = lab[...,0]; lab[...,0] = (0.55*cl.apply(L) + 0.45*L).astype(np.uint8)
Image.fromarray(cv2.cvtColor(lab, cv2.COLOR_LAB2RGB)).save('ske3_enh_isl.jpg', quality=96)
