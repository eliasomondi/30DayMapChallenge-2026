"""Shaded relief in a soft atlas style: sage lowlands to warm tan highlands, pale grey-blue water."""
import numpy as np
from scipy.ndimage import gaussian_filter

STOPS = [(-1, (159, 176, 113)), (0, (159, 176, 113)), (150, (168, 182, 120)), (400, (190, 192, 139)),
         (800, (208, 195, 152)), (1200, (219, 206, 172)), (1700, (234, 228, 214)), (2500, (246, 244, 238))]
SEA = np.array([212, 226, 234.]); LAKE = np.array([190, 212, 226.]); OUT = np.array([247, 241, 226.])


def hypso(z):
    zs = np.array([s[0] for s in STOPS], float); cs = np.array([s[1] for s in STOPS], float)
    return np.stack([np.interp(z, zs, cs[:, i]) for i in range(3)], -1)


def hillshade(z, px, exag=1.0):
    """multi-directional soft hillshade in [0,1]; px = pixel size in metres"""
    gy, gx = np.gradient(z * exag, px)
    slope = np.arctan(np.hypot(gx, gy))
    aspect = np.arctan2(-gx, gy)
    out = 0
    for az, alt, w in [(315, 45, 0.6), (270, 50, 0.2), (345, 50, 0.2)]:
        a = np.radians(az); e = np.radians(alt)
        h = np.sin(e) * np.cos(slope) + np.cos(e) * np.sin(slope) * np.cos(a - aspect)
        out = out + w * h
    return np.clip(out, 0, 1)


def render(z, water, norway, px):
    """z: elevation (m), water: bool, norway: bool (inside Norway), px: pixel size (m). Returns uint8 RGB."""
    zz = np.where(z < -100, 0, z).astype(float)
    # soften noise at the pixel scale, more when pixels are small
    zs = gaussian_filter(zz, 0.8)
    hs = hillshade(zs, px, exag=1.0 if px > 200 else 1.3)
    flat = hillshade(np.zeros((3, 3)), px)[1, 1]          # value of a flat surface
    shade = (hs - flat)                                  # negative in shadow, positive on lit slopes
    shade = gaussian_filter(shade, 0.6)
    col = hypso(zz)
    lit = np.clip(shade, 0, None)[..., None]; dark = np.clip(-shade, 0, None)[..., None]
    col = col + (np.array([255, 250, 236.]) - col) * lit * 0.55        # warm highlights
    col = col * (1 - dark * 0.85) + np.array([60, 66, 52.]) * dark * 0.15   # olive shadows
    # outside Norway: pale, with a whisper of relief
    out = OUT[None, None, :] * (1 - 0.18 * dark[..., 0, None]) + 6 * lit[..., 0, None]
    col = np.where(norway[..., None], col, out)
    sea = (zz <= 0) & water
    col = np.where(water[..., None], np.where(sea[..., None], SEA, LAKE), col)
    return np.clip(col, 0, 255).astype(np.uint8), shade
