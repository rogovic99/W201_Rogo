"""Ce piese din interior, motor sau portbagaj se văd din exterior prin goluri, cu geamurile opace.

24 de vederi ortografice (8 azimuturi × 3 înălțimi), 1800 × 900 px, 2,67 mm/px. Durează câteva minute.
python src/v21/gaps.py                                        # V21
python src/v21/gaps.py src/v20/generated/W201_V20.html        # comparație cu altă versiune
"""
import csv
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

from base import Atlas, OUT

PATH = Path(sys.argv[1]) if len(sys.argv) > 1 else OUT/'W201_V21.html'
OUTSIDE = {'Caroserie', 'Echipamente exterioare', 'Geamuri', 'Roți'}
W, H, WIDTH = 1800, 900, 4800


def load():
    global TRI, NODE, GROUP
    with (OUT/'Geometrie_V21.csv').open(encoding='utf-8-sig', newline='') as f:
        GROUP = {int(r[0]): r for r in list(csv.reader(f, delimiter=';'))[1:]}
    atlas, tri, node = Atlas(PATH), [], []
    for i, n in enumerate(atlas.g['nodes']):
        if 'mesh' in n:
            for p in atlas.parts(i):
                d = atlas.data_of(p)
                tri.append(d[0].astype('f4')[d[2]])
                node.append(np.full(len(d[2]), i))
    TRI, NODE = np.concatenate(tri), np.concatenate(node)


def view(direction):
    """Raster cu tampon de adâncime. Întoarce pixelii din interior, pe noduri."""
    o = np.array(direction)/np.linalg.norm(direction)
    right = np.cross([0, 1, 0], o)
    right /= np.linalg.norm(right)
    up, k, target = np.cross(o, right), W/WIDTH, np.array([0, 750, 0])
    f = lambda u: TRI@u.astype('f4')-float(target@u)
    x, y, z = f(right)*k+W/2, H/2-f(up)*k, f(o)
    x0, x1 = np.maximum(np.ceil(x.min(1)-.5), 0).astype(int), np.minimum(np.floor(x.max(1)-.5), W-1).astype(int)
    y0, y1 = np.maximum(np.ceil(y.min(1)-.5), 0).astype(int), np.minimum(np.floor(y.max(1)-.5), H-1).astype(int)
    den = (x[:, 1]-x[:, 0])*(y[:, 2]-y[:, 0])-(x[:, 2]-x[:, 0])*(y[:, 1]-y[:, 0])
    n = np.where((x1 >= x0) & (y1 >= y0) & (abs(den) > 1e-9), (x1-x0+1)*(y1-y0+1), 0)
    depth, best, total, start = np.full(H*W, -1e9), np.full(H*W, -1), np.cumsum(n), 0
    while start < len(n):
        end = max(np.searchsorted(total, (total[start-1] if start else 0)+4_000_000, side='right'), start+1)
        t = np.arange(start, end)
        t, start = t[n[t] > 0], end
        if not len(t):
            continue
        r = np.repeat(t, n[t])
        off = np.arange(len(r))-np.repeat(np.cumsum(n[t])-n[t], n[t])
        w = (x1-x0+1)[r]
        px, py = x0[r]+off % w, y0[r]+off//w
        gx, gy = px+.5-x[r, 0], py+.5-y[r, 0]
        b = (gx*(y[r, 2]-y[r, 0])-(x[r, 2]-x[r, 0])*gy)/den[r]
        c = ((x[r, 1]-x[r, 0])*gy-gx*(y[r, 1]-y[r, 0]))/den[r]
        e = (b >= 0) & (c >= 0) & (b+c <= 1)
        r, b, c, q = r[e], b[e], c[e], (py*W+px)[e]
        d = z[r, 0]+b*(z[r, 1]-z[r, 0])+c*(z[r, 2]-z[r, 0])
        e = d > depth[q]
        r, q, d = r[e], q[e], d[e]
        s = np.argsort(d)
        depth[q[s]], best[q[s]] = d[s], r[s]
    hit = best[best >= 0]
    hit = hit[TRI[hit][:, :, 1].mean(1) > 330]                     # fără partea de jos a mașinii
    ids, count = np.unique(NODE[hit], return_counts=True)
    return {int(i): int(c) for i, c in zip(ids, count) if c > 3 and GROUP[i][1] not in OUTSIDE}


if __name__ == '__main__':
    load()
    angles = [np.radians((a, e)) for a in range(0, 360, 45) for e in (8, 35, 62)]
    total = {}
    with ProcessPoolExecutor(4, initializer=load) as pool:
        for part in pool.map(view, [(np.cos(a)*np.cos(e), np.sin(e), np.sin(a)*np.cos(e)) for a, e in angles]):
            for i, c in part.items():
                total[i] = total.get(i, 0)+c
    for i, c in sorted(total.items(), key=lambda q: -q[1])[:25]:
        print(i, GROUP[i][1], '•', GROUP[i][3], c)
    print(PATH.name, '• pixeli din grupul Interior:', sum(c for i, c in total.items() if GROUP[i][1] == 'Interior'))
