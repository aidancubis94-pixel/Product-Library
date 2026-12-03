"""Match a pitched, yawed camera to the study-corner plate (A: ceiling-corner geometry)."""
import numpy as np
from scipy.optimize import least_squares
W, H = 2688, 1520
D = 0.9  # ceiling above camera (2.6 m ceiling, 1.7 m camera)


def proj(P, p, yaw, f):
    x, y, z = P
    c, s = np.cos(yaw), np.sin(yaw)
    xr = c * x - s * y; yr = s * x + c * y
    cp, sp = np.cos(p), np.sin(p)
    yc = cp * yr + sp * z; zc = -sp * yr + cp * z
    return np.array([W / 2 + f * xr / yc, H / 2 - f * zc / yc])


def edge_v(fun, u0, p, yaw, f):
    best = None
    for t in np.linspace(0, 8, 3201):
        P = proj(fun(t), p, yaw, f)
        if best is None or abs(P[0] - u0) < abs(best[0] - u0):
            best = P
    return best[1]


def res(v):
    p, yaw, f, cx, cy = v
    r = list(proj((cx, cy, D), p, yaw, f) - np.array([1408, 782]))
    r.append(edge_v(lambda t: (cx - t, cy, D), 0, p, yaw, f) - 470)
    r.append(edge_v(lambda t: (cx, cy - t, D), 2688, p, yaw, f) - 340)
    r.append(proj((cx, cy, -1.7), p, yaw, f)[0] - 1408)
    return r


s = least_squares(res, [0.35, 0.5, 1700, 1.5, 2.5], bounds=([0, -1.5, 800, 0.2, 0.2], [1.2, 1.5, 4000, 8, 8]))
p, yaw, f, cx, cy = s.x
print("pitch", np.degrees(p), "yaw", np.degrees(yaw), "f", f, "hfov", 2 * np.degrees(np.arctan(1344 / f)),
      "corner", cx, cy, "res", np.round(res(s.x), 1))
