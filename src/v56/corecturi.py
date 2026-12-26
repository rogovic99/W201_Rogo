"""Punctul 39 din docs/GRESELI.md: marginea lonjeronului (307, 299) ieșea cu 2–3 mm prin tabla montantului C și se vedea ca o fantă subțire."""
import numpy as np
from raza import Rays


def parts():
    return {}


def patch(atlas):
    skin = Rays(atlas, [790, 791], 2)
    for i in (307, 299):
        moved = 0
        for k, p in enumerate(atlas.parts(i)):
            v, n, f, *rest = atlas.data_of(p)
            near = np.flatnonzero((v[:, 0] > 600) & (v[:, 0] < 1110) & (v[:, 1] > 990) & (np.abs(v[:, 2]) > 560))
            hit = False
            for j in near:
                s = np.sign(v[j, 2])
                z = [abs(q) for q in skin.all(*v[j, :2]) if q*s > 500]
                if z and max(z)-1.5 < abs(v[j, 2]) < max(z)+6:
                    v[j, 2] = s*(max(z)-1.5)
                    hit, moved = True, moved+1
            if hit:
                atlas.parts(i)[k] = atlas.primitive(p['material'], v, n, f, *rest)
        assert moved, i
        print(f'montant C, {i}: {moved} vârfuri aduse sub tablă')
