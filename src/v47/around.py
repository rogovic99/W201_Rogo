"""Vecinii care fac loc farului cu adâncimea reală: 656, 1171, 427 și legătura claxoanelor.

Farul 53875 are circa 150 mm de la sticlă la capacul din spate (estimat din fotografia 6); farul V46 avea 105.
Fața mufei este cea albă din colțul de sus al farului, cu fișa cablajului 427 pusă în ea.
"""
from materials import *
from glass import *

LOOM, PLUG, TERMINAL = 7, 4, 17


def ease(t):
    t = np.clip(t, 0, 1)
    return t*t*(3-2*t)


def bent_part(atlas, i, move):
    """Mută vârfurile unei piese cu move(v); normalele se corectează cu gradientul numeric."""
    node = atlas.g['meshes'][atlas.g['nodes'][i]['mesh']]
    for j, p in enumerate(node['primitives']):
        v, n, f, *rest = atlas.data_of(p)
        w = move(v)
        if not (abs(w-v) > .01).any():
            continue
        h = .05
        J = np.stack([(move(v+h*e)-move(v-h*e))/(2*h) for e in np.eye(3)], 2)
        m = np.einsum('ijk,ik->ij', np.linalg.inv(J).transpose(0, 2, 1), n)
        m /= np.maximum(np.linalg.norm(m, axis=1), 1e-9)[:, None]
        node['primitives'][j] = atlas.primitive(p['material'], w, np.where((abs(w-v) > .001).any(1)[:, None], m, n), f, *rest)


def snout(v):
    """Tubul de admisie, turtit spre spate în dreptul capacului farului."""
    return v+np.c_[42*ease((-1838-v[:, 0])/86), np.zeros((len(v), 2))]


def brace(v):
    """Montantul de lângă aripă, 16 mm mai în spate și cu cotul ridicat, ca rotița de reglaj să rămână liberă."""
    x, y, z = v.T
    k = abs(z) > 600
    return v+np.c_[k*(16-12*ease((y-724)/8)), k*10*ease((y-700)/14)*ease((730-y)/14), 0*z]


def harness(atlas):
    """427: capătul vechi trecea prin carcasa farului; acum intră în fișa din mufa albă. De acolo coboară firele claxonului."""
    keep = []
    for p in atlas.parts(427):
        v, _, f, *_ = atlas.data_of(p)
        keep.append(atlas.keep(p, v[f][:, :, 0].max(1) > -1829) if p['material'] == LOOM else p)
    s = rbox((-1878, 648.5, 645.4), (-1851, 670, 667.6), 2)+box((-1868, 669, 652), (-1856, 672.5, 661))+rbox((-1853, 652, 648), (-1847.5, 667, 660), 2.4)
    main = pipe([(-1822, 744.6, 641.4), (-1832, 741.6, 640.6), (-1843, 722, 640), (-1845, 692, 640), (-1848, 668, 642.5), (-1853, 659, 651)], 5.2, 14, 14, 5)
    out = [s, main]
    horn = pipe([(-1864, 652, 652), (-1864, 636, 649), (-1864, 598, 643), (-1870, 562, 628), (-1905, 538, 575), (-1970, 505, 470), (-2006, 440, 424), (-2012, 404, 412)], 2.6, 30, 10, 6)
    ends = [box((-2030, 401, z-4), (-2016, 410.5, z+4)) for z in (386, 414)]
    ends.append(pipe([(-2012, 404, 412), (-2009, 402, 402), (-2013, 405.5, 386), (-2018, 405.5, 386)], 1.6, 6, 8, 3))
    ends.append(pipe([(-2012, 404, 412), (-2018, 405.5, 414)], 1.6, 2, 8, 2))
    out += [horn, *ends]
    put(atlas, 427, {PLUG: [union(out), flip(union(out))]}, keep)


def update(atlas):
    bent_part(atlas, 656, snout)
    bent_part(atlas, 1171, brace)
    harness(atlas)
