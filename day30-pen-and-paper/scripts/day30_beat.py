# Original lo-fi beat for the Day 30 time-lapse (synthesised, no samples)
import numpy as np, wave
SR=44100; DUR=1672/30; BPM=92; B=60/BPM; BAR=4*B
N=int(SR*DUR); L=np.zeros(N); R=np.zeros(N)
rng=np.random.default_rng(7)
def midi(m): return 440*2**((m-69)/12)
def add(sig,t,pan=0.0,gain=1.0):
    i=int(t*SR); j=min(N,i+len(sig))
    if i>=N: return
    s=sig[:j-i]*gain; L[i:j]+=s*(1-pan)*0.5+s*0.5*(pan<0)*0; R[i:j]+=s*(1+pan)*0.5
def lowpass(x,a):
    y=np.zeros_like(x); acc=0.0
    for k in range(len(x)): acc+=a*(x[k]-acc); y[k]=acc
    return y
def ep(m,dur,vel=0.25):
    t=np.arange(int(SR*dur))/SR; f=midi(m)
    env=np.exp(-t*2.2)*(1-np.exp(-t*200))
    s=np.sin(2*np.pi*f*t)+0.35*np.sin(2*np.pi*2*f*t+0.3)*np.exp(-t*4)+0.08*np.sin(2*np.pi*3*f*t)
    s*=1+0.004*np.sin(2*np.pi*4.5*t)
    return s*env*vel
def kick():
    t=np.arange(int(SR*0.35))/SR; f=50+90*np.exp(-t*35)
    return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*9)*0.9
def snare():
    t=np.arange(int(SR*0.25))/SR; n=rng.standard_normal(len(t))
    n=n-lowpass(n,0.15); return (n*0.35+0.25*np.sin(2*np.pi*190*t))*np.exp(-t*18)*0.55
def hat(open_=False):
    t=np.arange(int(SR*(0.12 if open_ else 0.05)))/SR; n=rng.standard_normal(len(t))
    n=n-lowpass(n,0.6); return n*np.exp(-t*(25 if open_ else 70))*0.12
chords=[[53,57,60,64],[52,55,59,62],[50,53,57,60],[48,52,55,59]]  # Fmaj7 Em7 Dm7 Cmaj7
bass=[41,40,38,36]
melody=[(0,72),(1.5,69),(2,67),(3,64),(4,69),(5.5,67),(6,64),(7,62),(8,72),(9,74),(9.5,72),(10,69),(12,67),(13,64),(14,62),(15,60)]
nbars=int(DUR/BAR)+1
for bar in range(nbars):
    t0=bar*BAR; c=chords[bar%4]
    for k,m in enumerate(c): add(ep(m,BAR*1.1,0.12),t0+k*0.012,pan=(-0.3+0.2*k))
    add(ep(m,0.01,0),t0)
    tb=np.arange(int(SR*BAR))/SR; bs=np.sin(2*np.pi*midi(bass[bar%4])*tb)*np.minimum(1,tb*40)*np.exp(-tb*0.6)*0.32
    add(bs,t0)
    drums = 2<=bar<int((DUR-6)/BAR)
    if drums:
        for b in range(4):
            tt=t0+b*B
            if b in (0,2): add(kick(),tt)
            if b==2 and bar%2: add(kick(),tt+B*0.5,gain=0.6)
            if b in (1,3): add(snare(),tt+0.01)
            for h in range(2):
                sw=0.0 if h==0 else B*0.58
                add(hat(open_=(b==3 and h==1)),tt+sw,pan=0.35,gain=1.0 if h==0 else 0.7)
    if bar>=4 and bar<int((DUR-6)/BAR):
        for (bt,m) in melody:
            if int(bt//4)==(bar%4):
                add(ep(m,1.2,0.10),t0+(bt%4)*B,pan=0.15)
# vinyl texture
vin=rng.standard_normal(N)*0.004; crack=(rng.random(N)<0.00015)*rng.standard_normal(N)*0.15
L+=vin+crack; R+=vin+crack
mix=np.stack([L,R],1)
t=np.arange(N)/SR; fade=np.clip(t/1.5,0,1)*np.clip((DUR-t)/4.0,0,1)
mix*=fade[:,None]
mix=np.tanh(mix*1.4); mix/=np.abs(mix).max()*1.12
w=wave.open('day30_beat.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((mix*32767).astype(np.int16).tobytes()); w.close(); print(DUR)
