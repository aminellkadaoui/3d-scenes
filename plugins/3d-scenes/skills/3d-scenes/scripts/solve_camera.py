#!/usr/bin/env python3
"""3D Scenes — find the camera and the room of a reference picture (normal shell, needs numpy).

    python3 solve_camera.py points.json

Measure points on the picture in pixels, y down. One object of known size gives the scale (a car's wheelbase, a door, a laptop).
{
 "size": [1167, 656],
 "back_base":  [[x, y], ...],      where the back wall meets the floor (2 points or more)
 "side_base":  [[x, y], ...],      where the left or right wall meets the floor (2 or more)
 "corner":     [[x, y], ...],      the vertical edge between both walls (2 or more)
 "object":     [[[X, Y, Z], [x, y], weight], ...]      points of the known object: metres in its own axes, then pixels (4 or more, not all on one plane)
}
Prints: lens for a 36 mm sensor, eye height, yaw (left +), pitch (down +), the walls and the object's place, and the error in pixels.
An error above about 5 px on average means a wrong point: look at the list and measure it again."""
import json
import sys

import numpy as np

N = "f yaw pitch height obj_x obj_y obj_turn side_x back_y".split()


def basis(p):
    yaw, pit = p[1], p[2]
    F = np.array([-np.sin(yaw) * np.cos(pit), np.cos(yaw) * np.cos(pit), -np.sin(pit)])
    R = np.array([np.cos(yaw), np.sin(yaw), 0])
    return F, R, np.cross(R, F), np.array([0, 0, p[3]])


def proj(p, c, X):
    F, R, U, O = basis(p)
    d = np.asarray(X, float) - O
    z = max(d @ F, 1e-3)
    return np.array([c[0] + p[0] * 1000 * (d @ R) / z, c[1] - p[0] * 1000 * (d @ U) / z])


def ray(p, c, u, v):
    F, R, U, O = basis(p)
    return O, F + R * (u - c[0]) / (p[0] * 1000) - U * (v - c[1]) / (p[0] * 1000)


def residuals(p, c, D):
    r = []
    for u, v in D.get("back_base", ()):
        O, d = ray(p, c, u, v)
        X = O + d * (p[8] / (d[1] or 1e-6))
        r.append(proj(p, c, [X[0], p[8], 0])[1] - v)
    for u, v in D.get("side_base", ()):
        O, d = ray(p, c, u, v)
        X = O + d * (p[7] / (d[0] or 1e-6))
        r.append(proj(p, c, [p[7], X[1], 0])[1] - v)
    for u, v in D.get("corner", ()):
        O, d = ray(p, c, u, v)
        X = O + d * (p[8] / (d[1] or 1e-6))
        r.append(proj(p, c, [p[7], p[8], X[2]])[0] - u)
    cs, sn = np.cos(p[6]), np.sin(p[6])
    for (x, y, z), (u, v), *w in D["object"]:
        q = proj(p, c, [p[4] + cs * x - sn * y, p[5] + sn * x + cs * y, z])
        r += [(q[0] - u) * (w[0] if w else 1), (q[1] - v) * (w[0] if w else 1)]
    return np.array(r)


def solve(D):
    W, H = D["size"]
    c = (W / 2, H / 2)
    left = not D.get("side_base") or np.mean([q[0] for q in D["side_base"]]) < W / 2
    best = None
    for f in (.9, 1.4, 2.0, 2.8):
        for turn in np.radians((-150, -90, -45, -15, 15, 45, 90, 150)):
            k = f * 1167 / W
            p = np.array([f * W / 1167, .2 if left else -.2, .12, 1.8, 0, 7 * k, turn, (-4 if left else 4) * k, 11 * k])
            lam, e = 1., (residuals(p, c, D) ** 2).sum()
            for _ in range(200):
                r = residuals(p, c, D)
                J = np.stack([(residuals(p + dp, c, D) - r) / 1e-5 for dp in np.eye(len(p)) * 1e-5], 1)
                A = J.T @ J
                q = p + np.linalg.solve(A + lam * np.diag(np.diag(A) + 1e-9), -J.T @ r)
                e2 = (residuals(q, c, D) ** 2).sum() if q[0] > .1 and q[3] > .02 else np.inf
                if np.isfinite(e2) and e2 < e:
                    done = e - e2 < 1e-9
                    p, e, lam = q, e2, max(lam / 3, 1e-9)
                    if done:
                        break
                else:
                    lam *= 4
                    if lam > 1e9:
                        break
            if best is None or e < best[0]:
                best = (e, p)
    return best[1], residuals(best[1], c, D)


if __name__ == "__main__":
    D = json.load(open(sys.argv[1]))
    p, r = solve(D)
    out = {k: round(float(v), 4) for k, v in zip(N, p)}
    print(json.dumps(out, indent=1))
    print(f"lens {p[0] * 1000 / D['size'][0] * 36:.1f} mm (36 mm sensor, horizontal) | eye {p[3]:.2f} m | yaw {np.degrees(p[1]):.1f} | pitch {np.degrees(p[2]):.1f} | object turned {np.degrees(p[6]):.1f}")
    print("error px: mean %.1f, worst %.1f" % (abs(r).mean(), abs(r).max()), r.round(1).tolist())
    print("Blender: location (0,0,eye), rotation XYZ = (90 - pitch, 0, yaw) degrees; a crop of the picture `w` px wide around (cx, cy): "
          "lens = f*1000/w*36, shift_x = (cx - W/2)/w, shift_y = (H/2 - cy)/w, Sensor Fit Horizontal")
