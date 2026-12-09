"""Where the Hunga Tonga pressure wave front was, hour by hour.

The front distance s(t) follows 315 m/s (Burt 2022, 35 stations in Britain and Ireland) and is pinned
to the eight passages measured at Reading University Observatory, so later laps slow down as observed.
"""
import numpy as np
from pyproj import Geod

R = 6371.0  # km
TONGA = (-175.38, -20.54)  # lon, lat
T0_UTC = 4 + 15 / 60       # 15 Jan 2022, 04:15 UTC
G = Geod(ellps="WGS84")
D_READ = G.inv(*TONGA, -0.94, 51.44)[2] / 1000  # km, Tonga to Reading
C = 2 * np.pi * R
# (hours after eruption, front distance in km): Reading passages I, IA, II, IIA, III, IIIA, IV, IVA
_obs_utc = [(0, 18 + 50 / 60), (1, 0 + 58 / 60), (2, 7.0), (2, 13.0), (3, 18 + 35 / 60), (4, 1 + 15 / 60), (5, 5.5), (5, 11.5)]
_hours = [d * 24 + h - T0_UTC for d, h in _obs_utc]
_dist = [D_READ, C - D_READ, C + D_READ, 2 * C - D_READ, 2 * C + D_READ, 3 * C - D_READ, 3 * C + D_READ, 4 * C - D_READ]
# first passage measured 18:07 to 19:03 across the UK; use the 315 m/s model value there
_hours[0] = D_READ / (0.315 * 3600)
KNOT_H = np.array([0.0] + _hours)
KNOT_S = np.array([0.0] + _dist)


def front_km(t_h):
    """Distance travelled by the front (km) at t hours after the eruption."""
    t_h = np.asarray(t_h, float)
    s = np.interp(t_h, KNOT_H, KNOT_S)
    last_v = (KNOT_S[-1] - KNOT_S[-2]) / (KNOT_H[-1] - KNOT_H[-2])
    return np.where(t_h > KNOT_H[-1], KNOT_S[-1] + (t_h - KNOT_H[-1]) * last_v, s)


def front_angle(t_h):
    """Angular distance from Tonga (radians, 0..pi) of the ring at time t."""
    a = (front_km(t_h) / R) % (2 * np.pi)
    return np.where(a <= np.pi, a, 2 * np.pi - a)


def lap(t_h):
    return front_km(t_h) / C


def passages(lon, lat, t_max=130.0):
    """Hours after the eruption when the front passes a point (all laps)."""
    d = G.inv(*TONGA, lon, lat)[2] / 1000
    out = []
    for k in range(6):
        for s in (k * C + d, (k + 1) * C - d):
            t = float(np.interp(s, KNOT_S, KNOT_H, right=np.nan))
            if not np.isnan(t) and t <= t_max:
                out.append(t)
    return sorted(out)


if __name__ == "__main__":
    print("knots", list(zip(KNOT_H.round(2), KNOT_S.round(0))))
    for name, ll in {"Nairobi": (36.82, -1.29), "Reading": (-0.94, 51.44)}.items():
        print(name, [round(x, 2) for x in passages(*ll)])
