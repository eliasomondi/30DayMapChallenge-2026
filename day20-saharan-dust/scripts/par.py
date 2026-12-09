import os, numpy as np
from multiprocessing import Pool
import render as R
FPS=30
# seconds per day: 0.075 normally, eased up to 0.6 s/day for 17-21 June 2020 (days 168-172)
def spd(t):
    base, slow = 0.075, 0.6
    def ease(x): x=min(1,max(0,x)); return x*x*(3-2*x)
    if t < 165 or t >= 176: return base
    if t < 168: return base + (slow-base)*ease((t-165)/3)
    if t < 173: return slow
    return slow + (base-slow)*ease((t-173)/3)
ts=[]; t=0.0
while t < 364.999:
    ts.append(t); t += (1/FPS)/spd(t)
ts += [364.999]*int(2.5*FPS)
os.makedirs('frames',exist_ok=True)
def job(i):
    R.frame(ts[i]).save(f'frames/f{i:04d}.png',compress_level=1)
if __name__=='__main__':
    print(len(ts), len(ts)/FPS)
    with Pool(2) as p: list(p.imap_unordered(job,range(len(ts)),chunksize=10))
