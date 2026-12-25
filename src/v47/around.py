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


def intake():
    """656: tubul gofrat din V45, rotund pe toată lungimea. Coboară mai aproape de verticală, prin golul dintre capacul farului și pompa servo."""
    p = smooth_path([(-1640, 681, 406), (-1700, 697, 410), (-1755, 723, 412), (-1802, 722, 410), (-1832, 703, 407), (-1845, 672, 404.5), (-1847.5, 640, 404), (-1849, 603, 402)], 1.04, 45)
    d = np.gradient(p, axis=0)
    d /= np.linalg.norm(d, axis=1)[:, None]
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    end = s[-1]
    step = lambda a, b: ease((s-a)/(b-a))
    ribbed = step(96, 100)*step(end-44, end-50)            # nervuri dese, apoi manșoane netede, ca în fotografii
    r = 35.3+ribbed*(.7+1.6*np.sin(2*np.pi*s/5.4))+1.6*(s > end-10)+1.8*(abs(s-end+38) < 5)
    c, u, out, bore = circle(1, 40), np.cross(d[0], [0, 1, 0]), [], []
    for q, e, k in zip(p, d, r):
        u = u-e*(u@e)
        u /= np.linalg.norm(u)
        ring_ = c[:, :1]*u+c[:, 1:]*np.cross(e, u)
        out.append(q+ring_*k)
        bore.append(q+ring_*31.5)
    bore[0], bore[-1] = bore[0]-d[0]*3, bore[-1]+d[-1]*3
    return loft(out)-loft(bore)


def brace(v):
    """Montantul de lângă aripă, 16 mm mai în spate și cu cotul ridicat, ca rotița de reglaj să rămână liberă."""
    x, y, z = v.T
    k = abs(z) > 600
    return v+np.c_[k*(16-12*ease((y-724)/8)), k*10*ease((y-700)/14)*ease((730-y)/14), 0*z]


def lift(x):
    """Cât urcă ramura din dreapta ca să treacă peste furtunele spălătorului (1010), nu prin ele."""
    return np.interp(x, [-1835, -1800, -1770, -1700, -1580, -1500, -1450, -1425, -1290, -1270, -1240], [9, 8, 3, 0, 0, 8.5, 6, 0, 0, 5, 5])


def clear(v):
    """427: ramura din dreapta spate trecea prin tabla pasajului 70, iar clema din stânga față prin pasajul 65."""
    x, y, z = v.T
    side = (z < 0)*(x > -1300)*ease((832-y)/30)*ease((x+1300)/14)
    foot = (z > 600)*(x > -1650)*(x < -1600)*(1-ease((y-661)/30))
    return v+np.c_[0*x, foot*(4+(z-611)*.2)+(z < 0)*ease((y-725)/8)*np.where(x > -1300, ease((y-795)/12), 1)*lift(x), 14*side]


def harness(atlas):
    """427: capătul vechi trecea prin carcasa farului; acum intră în fișa din mufa albă. De acolo coboară firele claxonului."""
    keep = []
    for p in atlas.parts(427):
        v, _, f, *_ = atlas.data_of(p)
        t = v[f]
        torn = ((t.min(1) > (-1666, 700, 588)) & (t.max(1) < (-1636, 741, 612))).all(1)     # capătul tăiat în V45, lângă mufa mică
        keep.append(atlas.keep(p, (t[:, :, 0].max(1) > -1829) & ~torn) if p['material'] == LOOM else p)
    stub = pipe([(-1653.5, 750, 605), (-1651.5, 738, 602.6), (-1650, 731, 604.5), (-1649.7, 728.5, 608.5)], 6.6, 10, 16, 4)
    s = rbox((-1878, 648.5, 645.4), (-1851, 670, 667.6), 2)+box((-1868, 669, 652), (-1856, 672.5, 661))+rbox((-1853, 652, 648), (-1847.5, 667, 660), 2.4)
    main = lambda up: pipe([(-1822, 744.6+up, 641.4), (-1832, 741.6+up*.8, 640.6), (-1843, 722, 640), (-1845, 692, 640), (-1848, 668, 642.5), (-1853, 659, 651)], 5.2, 14, 14, 5)
    out = [s]
    horn = pipe([(-1864, 652, 652), (-1864, 636, 649), (-1864, 598, 643), (-1870, 562, 628), (-1905, 538, 575), (-1970, 505, 470), (-2006, 440, 424), (-2012, 404, 412)], 2.6, 30, 10, 6)
    ends = [box((-2030, 401, z-4), (-2016, 410.5, z+4)) for z in (386, 414)]
    ends.append(pipe([(-2012, 404, 412), (-2009, 402, 402), (-2013, 405.5, 386), (-2018, 405.5, 386)], 1.6, 6, 8, 3))
    ends.append(pipe([(-2012, 404, 412), (-2018, 405.5, 414)], 1.6, 2, 8, 2))
    out += [horn, *ends]
    put(atlas, 427, {PLUG: [union([*out, main(0)]), flip(union([*out, main(8.6)])), stub]}, keep)


def update(atlas):
    put(atlas, 656, {96: [intake()]})
    bent_part(atlas, 1171, brace)
    bent_part(atlas, 427, clear)
    harness(atlas)
