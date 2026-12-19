"""Racordurile barei 153 și profilul superior 152. Baza este bara montată V18."""
import numpy as np
from solid import shade


def refine(v, n, f, color):
    # Interpolare în planele tangente. Marginile libere și cutele rămân pe contur.
    edges, index, count = np.unique(np.sort(f[:, [[0, 1], [1, 2], [2, 0]]], axis=2).reshape(-1, 2),
                                    axis=0, return_inverse=True, return_counts=True)
    i, j = edges.T
    normal = n[i]+n[j]
    length = np.linalg.norm(normal, axis=1)
    normal[length < .01] = n[i[length < .01]]
    normal /= np.linalg.norm(normal, axis=1)[:, None]
    delta = v[j]-v[i]
    offset = np.sum(delta*(n[j]-n[i]), axis=1)/8
    limit = np.minimum(2.5, np.linalg.norm(delta, axis=1)*.065)
    offset = np.where((count == 2) & (length > 1.86), np.clip(offset, -limit, limit), 0)
    mid = (v[i]+v[j])/2 + normal*offset[:, None]
    a, b, c = f.T
    x, y, z = (index.reshape(-1, 3)+len(v)).T
    return (np.vstack([v, mid]), np.vstack([n, normal]),
            np.vstack([np.c_[a, x, z], np.c_[x, b, y], np.c_[z, y, c], np.c_[x, y, z]]),
            None if color is None else np.vstack([color, (color[i]+color[j])/2]))


def update(atlas):
    for i, k in [(152, 0), (153, 0), (153, 1)]:
        p = atlas.parts(i)[k]
        v, n, f, color, uv = atlas.data_of(p)
        assert uv is None
        # Bombare ușoară a șorțului între returul de jos și banda de protecție.
        if i == 153 and k == 0:
            v[:, 0] += np.interp(v[:, 1], [317, 343, 382], [0, 4, 0])*np.clip((v[:, 0]-2090)/65, 0, 1)
            # Netezim și zona cu normale discontinue deasupra țevii.
            patch = (v[:, 1] < 370) & (v[:, 1] > 313) & (abs(v[:, 2]-398) < 70)
            for j in np.flatnonzero(patch):
                neighbors = np.linalg.norm(v-v[j], axis=1) < .02
                direction = n[neighbors].mean(0)
                n[neighbors] = direction/np.linalg.norm(direction)
        v, n, f, color = refine(*refine(v, n, f, color))
        if i == 152:
            # Închidem profilul deschis cu un retur de 2 mm spre interior.
            e = f[:, [[0, 1], [1, 2], [2, 0]]].reshape(-1, 2)
            _, idx, count = np.unique(np.sort(e, axis=1), axis=0, return_index=True, return_counts=True)
            a, b = e[idx[count == 1]].T
            m = len(v)
            f = np.vstack([f, f[:, ::-1]+m, np.c_[b, a, a+m], np.c_[b, a+m, b+m]])
            v = np.vstack([v+[2.1, 0, 0], v+[.1, 0, 0]])
            # Normale distincte pe cant, fără a pierde culorile de pe față.
            colors = {tuple(pos): col for pos, col in zip(v.round(5), np.vstack([color, color]))}
            v, n, f = shade(v, f, 42)
            color = np.array([colors[tuple(pos)] for pos in v])
        atlas.parts(i)[k] = atlas.primitive(p['material'], v, n, f, color)
    return {152: 'Ornament superior cu retur interior închis',
            153: 'Colțuri rotunjite, bandă profilată și șorț inferior ușor bombat'}
