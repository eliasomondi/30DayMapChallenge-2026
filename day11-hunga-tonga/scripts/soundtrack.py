"""Soundtrack for Day 11: boom, rumble and city chimes timed to the wave."""
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt
import render
from hunga import front_angle

SR = 48000; DUR = render.OUTRO_END; N = int(SR * DUR); t = np.arange(N) / SR
rng = np.random.default_rng(7)
out = np.zeros(N)
secs = np.linspace(0, DUR, 20000); hrs = np.array([render.hours_at(s) for s in secs])
def sec_of(h):  # first video second when the clock reaches h
    i = np.searchsorted(hrs, h); return float(secs[min(i, len(secs) - 1)]) if h <= hrs.max() else None
def lp(x, f, o=4): return sosfilt(butter(o, f, 'low', fs=SR, output='sos'), x)
def bp(x, a, b, o=2): return sosfilt(butter(o, [a, b], 'band', fs=SR, output='sos'), x)
def env(t0, att, dec, length):
    e = np.zeros(N); i0 = int(t0 * SR); n = int(length * SR); tt = np.arange(n) / SR
    seg = np.minimum(tt / att, 1) * np.exp(-tt / dec); e[i0:i0 + n] = seg[:max(0, min(n, N - i0))]; return e

# 1. eruption boom at 2.0 s
e0 = render.ERUPT
noise = rng.standard_normal(N)
boom = lp(noise, 180) * env(e0, 0.004, 0.9, 6) * 2.2 + lp(noise, 1200) * env(e0, 0.002, 0.12, 1.5) * 0.6
tt = np.clip(t - e0, 0, None); sub = np.sin(2 * np.pi * (46 * tt - 6 * tt ** 2 / 2)) * env(e0, 0.003, 1.4, 6) * 1.1
out += np.tanh(boom * 1.4) * 0.8 + sub * 0.9
# 2. rumble that follows the wave, swelling where the ring closes in (antipode, back at Tonga)
h_t = np.interp(t, secs, hrs)
ang = np.array([float(front_angle(h)) for h in np.linspace(0, hrs.max(), 4000)])
ang_t = np.interp(h_t, np.linspace(0, hrs.max(), 4000), ang)
focus = np.clip(1 / np.sqrt(np.maximum(np.sin(ang_t), 0.15)), 1, 2.6) - 1
alive = (t > e0) * np.exp(-h_t / 70) * np.clip((t - e0) / 1.5, 0, 1) * np.clip((render.OUTRO_END - 1 - t) / 4, 0, 1)
rumble = lp(rng.standard_normal(N), 90) * 1.6 + np.sin(2 * np.pi * 41 * t) * 0.25 + np.sin(2 * np.pi * 61.5 * t) * 0.12
out += rumble * alive * (0.18 + 0.55 * focus)
air = bp(rng.standard_normal(N), 300, 1400) * alive * (0.02 + 0.06 * focus)
out += air
# 3. chimes at each city's first passage, deeper and longer for Nairobi
def bell(t0, f0, amp, dec):
    s = np.zeros(N); i0 = int(t0 * SR); n = min(int(dec * 6 * SR), N - i0); tt = np.arange(n) / SR
    for ratio, a, d in [(1, 1, 1), (2.0, 0.45, 0.6), (2.76, 0.3, 0.45), (5.4, 0.12, 0.25)]:
        s[i0:i0 + n] += a * np.sin(2 * np.pi * f0 * ratio * tt) * np.exp(-tt / (dec * d)) * np.minimum(tt / 0.004, 1)
    return s * amp
pent = [523.25, 587.33, 659.25, 783.99, 880.0, 1046.5, 1174.7, 1318.5]
k = 0
for name, lo, la, off, star in render.CITIES:
    tf = render.CITY_T[name][0]; s0 = sec_of(tf)
    if s0 is None or s0 > render.LAPS_END_S: continue
    if star:
        out += bell(s0, 220.0, 0.55, 1.6) + bell(s0, 329.63, 0.35, 1.4) + bell(s0, 440.0, 0.2, 1.2)
    else:
        out += bell(s0, pent[k % len(pent)], 0.16, 0.9); k += 1
# 4. soft knocks each later time the wave passes back over Nairobi
for tf in render.CITY_T["Nairobi"][1:]:
    s0 = sec_of(tf)
    if s0 and s0 < render.LAPS_END_S:
        out += lp(rng.standard_normal(N), 140) * env(s0, 0.003, 0.18, 1.0) * 0.9 + bell(s0, 110.0, 0.25, 0.6)
# 5. closing chord under the end card
cs = render.LAPS_END_S + 0.3
for f, a in [(110, 0.25), (164.81, 0.18), (220, 0.14), (277.18, 0.1)]:
    out += np.sin(2 * np.pi * f * t) * a * np.clip((t - cs) / 2.0, 0, 1) * np.clip((DUR - t) / 2.5, 0, 1) * (t > cs)
out = lp(out, 9000)
out /= np.max(np.abs(out)) * 1.12
stereo = np.stack([out, np.roll(out, 24) * 0.97], 1)
wavfile.write("soundtrack.wav", SR, (stereo * 32767).astype(np.int16))
print("wav ok", DUR)
