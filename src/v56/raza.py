"""Locul unei fețe din model: razele de-a lungul unei axe, prin triunghiurile pieselor date."""
import numpy as np

AXES = ((1, 2), (0, 2), (0, 1))                            # X: (y, z); Y: (x, z); Z: (x, y)


class Rays:
    def __init__(self, atlas, ids, axis=1, material=None):
        t = [q[0][q[2]] for q in (atlas.data_of(p) for i in ids for p in atlas.parts(i) if material in (None, p['material']))]
        self.t, self.axis = np.concatenate(t).astype(float), axis

    def all(self, u, v):
        """Toate intersecțiile, în ordine crescătoare."""
        i, j = AXES[self.axis]
        a, b, c = self.t[:, 0], self.t[:, 1], self.t[:, 2]
        d = (b[:, i]-a[:, i])*(c[:, j]-a[:, j])-(b[:, j]-a[:, j])*(c[:, i]-a[:, i])
        with np.errstate(all='ignore'):
            r = ((u-a[:, i])*(c[:, j]-a[:, j])-(v-a[:, j])*(c[:, i]-a[:, i]))/d
            w = ((b[:, i]-a[:, i])*(v-a[:, j])-(b[:, j]-a[:, j])*(u-a[:, i]))/d
            m = (np.abs(d) > 1e-9) & (r >= -1e-9) & (w >= -1e-9) & (r+w <= 1+1e-9)
            x = a[:, self.axis]+r*(b[:, self.axis]-a[:, self.axis])+w*(c[:, self.axis]-a[:, self.axis])
        return np.sort(x[m])

    def __call__(self, u, v, last=True):
        x = self.all(u, v)
        assert len(x), f'nicio față la {u}, {v}'
        return x[-1 if last else 0]
