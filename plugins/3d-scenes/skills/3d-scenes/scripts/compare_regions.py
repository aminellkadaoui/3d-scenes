#!/usr/bin/env python3
"""3D Scenes — the reference and the render, region by region (normal shell, needs numpy + Pillow).

    python3 compare_regions.py reference.png render.png regions.json [side_by_side.png]

regions.json: {"wall": [x0, y0, x1, y1], ...} in pixels of the reference; the render is scaled to the same size.
Prints the mean colour of both and how much it varies. Fix the largest difference first; under about 15 of 255 it reads as the same."""
import json
import sys

import numpy as np
from PIL import Image

a = Image.open(sys.argv[1]).convert("RGB")
b = Image.open(sys.argv[2]).convert("RGB").resize(a.size, Image.LANCZOS)
A, B = np.asarray(a).astype(float), np.asarray(b).astype(float)
rows = []
for name, (x0, y0, x1, y1) in json.load(open(sys.argv[3])).items():
    p, q = A[y0:y1, x0:x1], B[y0:y1, x0:x1]
    rows.append((abs(p.mean() - q.mean()), name, p.mean((0, 1)).round().astype(int), q.mean((0, 1)).round().astype(int), p.mean(2).std(), q.mean(2).std()))
for d, name, m, n, s, t in sorted(rows, key=lambda r: -r[0]):
    print(f"{name:16} reference {m}  render {n}  off by {d:4.0f} | varies {s:4.1f} / {t:4.1f}")
if len(sys.argv) > 4:
    W = Image.new("RGB", (a.size[0], a.size[1] * 2 + 6))
    W.paste(a, (0, 0))
    W.paste(b, (0, a.size[1] + 6))
    W.save(sys.argv[4])
