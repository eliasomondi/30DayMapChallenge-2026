import numpy as np
def divider(coords, r):
    """Walk a polyline with dividers of opening r; return the list of step points."""
    P = np.asarray(coords, float); pts = [P[0]]; cur = P[0]; i = 0; n = len(P)
    while i < n - 1:
        # find first segment where distance from cur crosses r
        found = False
        while i < n - 1:
            a, b = P[i], P[i + 1]
            if np.hypot(*(b - cur)) >= r:
                # solve |a + t(b-a) - cur| = r for t in [0,1], take largest-progress root
                d = b - a; f = a - cur
                A = d @ d; B = 2 * f @ d; C = f @ f - r * r
                disc = B * B - 4 * A * C
                t = (-B + np.sqrt(max(disc, 0))) / (2 * A)
                t = min(max(t, 0), 1)
                cur = a + t * d; pts.append(cur); P[i] = cur; found = True; break
            i += 1
        if not found: break
    pts.append(P[-1])
    return np.array(pts)
