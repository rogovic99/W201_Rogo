"""Corecturi ale formelor vechi din jurul mecanismelor: treceri decupate, garnitura mutată din gura broaștei, plăcile ochilor."""
import numpy as np
import hardware
import post
import trim
from shop import *


def frame_box(lo, hi, turn=0., at=(0, 0, 0)):
    return np.asarray(lo, float), np.asarray(hi, float), np.radians(turn), np.asarray(at, float)


def carve(atlas, i, boxes, side=1):
    """Scoate din fața i ce intră în cutii. Triunghiurile atinse se taie pe planele cutiei; restul rămân neschimbate."""
    out, removed = [], 0
    for p in atlas.parts(i):
        v, n, f, c, t = atlas.data_of(p)
        extra = [n]+[a for a in (c, t) if a is not None]
        table = np.hstack([v, *extra])
        touched = np.zeros(len(f), bool)
        new = []
        for lo, hi, turn, at in boxes:
            cs, sn = np.cos(turn), np.sin(turn)
            def local(q):
                d = q*[1, 1, side]-at
                return np.c_[d[:, 0]*cs+d[:, 1]*sn, -d[:, 0]*sn+d[:, 1]*cs, d[:, 2]]
            w = local(v)[f]
            hit = ((w.max(1) > lo) & (w.min(1) < hi)).all(1) & ~touched
            keep_in, before = [], len(new)
            for tri in np.nonzero(hit)[0]:
                poly_, pieces = table[f[tri]], []
                for k in range(3):
                    for s, lim in ((-1, lo[k]), (1, hi[k])):
                        if len(poly_) < 3:
                            break
                        d = s*(local(poly_[:, :3])[:, k]-lim)          # pozitiv: în afara cutiei
                        inside, outside = [], []
                        for a in range(len(poly_)):
                            b = (a+1) % len(poly_)
                            (outside if d[a] > 0 else inside).append(poly_[a])
                            if (d[a] > 0) != (d[b] > 0):
                                m = poly_[a]+(poly_[b]-poly_[a])*(d[a]/(d[a]-d[b]))
                                inside.append(m); outside.append(m)
                        if len(outside) >= 3:
                            pieces.append(np.array(outside))
                        poly_ = np.array(inside)
                if len(poly_) >= 3:
                    touched[tri] = True
                    new += [np.array([q[0], q[k], q[k+1]]) for q in pieces for k in range(1, len(q)-1)]
        if not touched.any():
            out.append(p)
            continue
        removed += touched.sum()
        rest = table[f[~touched]].reshape(-1, table.shape[1])
        rows = np.vstack([rest, *new]) if new else rest
        if not len(rows):
            continue
        rows, index = np.unique(rows.round(5), axis=0, return_inverse=True)
        tri = index.ravel().reshape(-1, 3)
        q = rows[tri][:, :, :3]
        good = np.linalg.norm(np.cross(q[:, 1]-q[:, 0], q[:, 2]-q[:, 0]), axis=1) > 1e-4
        k, col, uv = 6, None, None
        if c is not None:
            col = rows[:, k:k+c.shape[1]]; k += c.shape[1]
        if t is not None:
            uv = rows[:, k:k+2]
        out.append(atlas.primitive(p['material'], rows[:, :3], rows[:, 3:6]/np.linalg.norm(rows[:, 3:6], axis=1)[:, None], tri[good], col, uv))
    assert removed, i
    atlas.g['meshes'][atlas.g['nodes'][i]['mesh']]['primitives'] = out


def seal(atlas, i, side):
    """Garnitura ușii din față ocolește gura broaștei pe partea dinspre habitaclu. Pe cantul din față trece de pe balamale pe fața
    dinspre habitaclu a tablei interioare, lângă flanșa stâlpului A, ca în 42971."""
    ys = [340, 380, 420, 460, 500, 540, 580, 620, 660, 700, 740, 780, 820]
    dx = [-35, -27, -18, -9, 1, 9, 13, 16, 17, 17, 13, 5, 0]
    zc = [775.5, 775.5, 777.5, 779.5, 781, 780.5, 779.5, 779.5, 777, 771, 758.5, 742, 742]
    out = []
    for p in atlas.parts(i):
        v, n, f, c, t = atlas.data_of(p)
        ramp = lambda a: np.clip(a, 0, 1)**2*(3-2*np.clip(a, 0, 1))
        w = ramp((v[:, 1]-600)/36)*ramp((752-v[:, 1])/36)*ramp((v[:, 0]-60)/50)
        v = v-np.c_[25*w, 0*w, side*17*w]
        gap = trim.skin(v[:, 0], v[:, 1], True, False)-trim.skin(v[:, 0], v[:, 1], True)
        v = v-np.c_[np.zeros((len(v), 2)), side*gap*(v[:, 0] > 20)]
        x, y = v[:, 0], v[:, 1]
        run = x < -480
        low = np.maximum(ramp((y-322)/23), ramp((-745-x)/50))
        a = np.interp(y, ys, dx)*np.where(y < 345, ramp((-600-x)/180), 1)*run
        b = np.minimum(744.5-np.interp(y, ys, zc), 0)*low*run
        v = v+np.c_[a, 0*a, side*b]
        out.append(atlas.primitive(p['material'], v, n, f, c, t))
    atlas.g['meshes'][atlas.g['nodes'][i]['mesh']]['primitives'] = out


def warp(atlas, i, move, limit=.15):
    """Mută vârfurile unei fețe vechi; triunghiurile mari se împart întâi, ca trecerea să fie netedă."""
    out = []
    for p in atlas.parts(i):
        v, n, f, c, t = atlas.data_of(p)
        table = np.hstack([q for q in (v, n, c, t) if q is not None])
        for k in range(3):
            table, f = trim.refine(table, f, lambda q: move(q[:, :3])[:, k], limit)
        v, n = table[:, :3], table[:, 3:6]/np.maximum(np.linalg.norm(table[:, 3:6], axis=1), 1e-9)[:, None]
        k = 6+(0 if c is None else c.shape[1])
        # Normala urmează suprafața mutată: inversa transpusă a matricei Jacobi, prin diferențe.
        J = np.stack([(move(v+e)-move(v-e))/2 for e in np.eye(3)], axis=2)
        m = np.einsum('nij,nj->ni', np.linalg.inv(J).transpose(0, 2, 1), n)
        m /= np.linalg.norm(m, axis=1)[:, None]
        w = move(v).round(3)
        good = np.linalg.norm(np.cross(w[f[:, 1]]-w[f[:, 0]], w[f[:, 2]]-w[f[:, 0]]), axis=1) > 1e-4
        out.append(atlas.primitive(p['material'], w, m, f[good], None if c is None else table[:, 6:k], None if t is None else table[:, k:]))
    atlas.g['meshes'][atlas.g['nodes'][i]['mesh']]['primitives'] = out


def rear_pocket(atlas, side):
    """Locul broaștei din spate, la lățimea ei reală: montantul C și garnitura lui intră spre habitaclu, garnitura ușii trece lângă panou."""
    ramp = lambda a: np.clip(a, 0, 1)**2*(3-2*np.clip(a, 0, 1))
    c, s = np.cos(np.radians(-58.4)), np.sin(np.radians(-58.4))

    def local(v):
        x, y = v[:, 0]-1068.2, v[:, 1]-723
        return x*c+y*s, -x*s+y*c, v[:, 2]*side
    def pillar(v):
        u, w, z = local(v)
        a = ramp((125-abs(u-5))/75)*ramp((135-abs(w-4))/85)*ramp((824-z)/40)*ramp((z-690)/50)
        b = .9*ramp((90-abs(w-2))/55)*ramp((u-6)/8)*(u < 24)*ramp((818-z)/45)       # fața pe care stă ochiul se trage puțin spre spate
        return v-np.c_[-b*c, -b*s, side*50*a]
    def door(v):
        u, w, z = local(v)
        a = ramp((w+56)/26)*ramp((125-w)/60)*(abs(u+64) < 70)*(z > 700)      # sub broască rămâne după marginea panoului, ca în 42972
        return v+np.c_[27*c*a, 27*s*a, -side*43*a]
    left = side > 0
    warp(atlas, 307 if left else 299, pillar)
    warp(atlas, 312 if left else 304, pillar)
    warp(atlas, 129 if left else 123, door)


def pillar_seal(atlas, i, side):
    """Garnitura de pe stâlpul C lasă loc capătului lat al ochiului."""
    out = []
    for p in atlas.parts(i):
        v, n, f, c, t = atlas.data_of(p)
        a = np.clip((92-np.linalg.norm(v[:, :2]-[1069, 721.7], axis=1))/42, 0, 1)*(v[:, 2]*side > 700)
        w = a*a*(3-2*a)
        v = v-np.c_[0*w, 0*w, side*3*w]
        out.append(atlas.primitive(p['material'], v, n, f, c, t))
    atlas.g['meshes'][atlas.g['nodes'][i]['mesh']]['primitives'] = out


def loom(atlas):
    """Cablajul lămpilor trece prin spatele ochiului de la portbagaj, nu prin el."""
    out = []
    for p in atlas.parts(275):
        v, n, f, c, t = atlas.data_of(p)
        a = np.clip((70-np.abs(v[:, 2]))/45, 0, 1)*(v[:, 0] > 2085)*(v[:, 0] < 2110)*(np.abs(v[:, 1]-772) < 12)
        out.append(atlas.primitive(p['material'], v+np.c_[16*a*a*(3-2*a), 0*a, 0*a], n, f, c, t))
    atlas.g['meshes'][atlas.g['nodes'][275]['mesh']]['primitives'] = out


def hose(atlas):
    """Furtunul subțire al spălătorului ocolește balamaua dreaptă a capotei, cu 7 mm spre motor."""
    out = []
    for p in atlas.parts(1010):
        v, n, f, c, t = atlas.data_of(p)
        if atlas.g['materials'][p['material']]['name'].startswith('Plastic negru'):
            near = (v[:, 0] > -1245) & (v[:, 0] < -1080) & (v[:, 2] < -610)
            v = v+np.c_[0*near, -1.*near, 7.*near]
        out.append(atlas.primitive(p['material'], v, n, f, c, t))
    atlas.g['meshes'][atlas.g['nodes'][1010]['mesh']]['primitives'] = out


def filler(atlas):
    """Gâtul rezervorului trece prin fața brațului drept al capacului: 30 mm spre habitaclu, numai pe porțiunea din dreptul lui."""
    out = []
    for p in atlas.parts(988):
        v, n, f, c, t = atlas.data_of(p)
        ease = lambda a: np.clip(a, 0, 1)**2*(3-2*np.clip(a, 0, 1))
        w = ease((v[:, 2]+690)/80)*ease((-515-v[:, 2])/25)*(v[:, 1] > 780)*(v[:, 0] > 1400)
        out.append(atlas.primitive(p['material'], v-np.c_[30*w, 0*w, 0*w], n, f, c, t))
    atlas.g['meshes'][atlas.g['nodes'][988]['mesh']]['primitives'] = out


def triangle(atlas):
    """Triunghiul reflectorizant și suportul lui coboară cu 21 mm, sub rama interioară a capacului."""
    for i in (512, 513):
        out = []
        for p in atlas.parts(i):
            v, n, f, c, t = atlas.data_of(p)
            out.append(atlas.primitive(p['material'], v-[0, 21, 0], n, f, c, t))
        atlas.g['meshes'][atlas.g['nodes'][i]['mesh']]['primitives'] = out


def plates():
    """Plăcile de sub ochi, pe fața montantului B și pe fața montantului C."""
    return {GALV: [hardware.on_pillar(hardware.shim(), front) for front in (True, False)]}


# Ce se taie: nod stânga, nod dreapta (None = piesă centrală), cutii în coordonatele stângi.
LOCK = {True: ([166.5, 675, 754.4], 0.), False: ([1068.2, 723, 751], -58.4)}
CUTS = [
    # Răsfrângerea ușii din față se oprește înaintea montantului; cutiile vecine se taie pe rând.
    (1201, 1200, [frame_box([175, 528, 770], [184, 700, 812])]),
    (1201, 1200, [frame_box([176, 700, 765], [189, 742, 803])]),
    (1201, 1200, [frame_box([178, 742, 765], [190.5, 772, 795])]),
    (1201, 1200, [frame_box([-14, -42, -24], [9, 42, 34], 0, LOCK[True][0])]),
    (1201, 1200, [frame_box([-895, 558, 786], [-840, 590, 820]), frame_box([-4, -16, -9], [9, 16, 36], 0, LOCK[True][0])]),
    (1203, 1202, [frame_box([-4, -16, -9], [9, 16, 36], -58.4, LOCK[False][0])]),
    (974, None, [frame_box([-1990, 734, -10.5], [-1970, 770, 10.5])]),
    (1173, None, [frame_box([-2020, 734, -10], [-2001, 770, 2])]),
    (1101, None, [frame_box([-2026, 770, -45], [-1980, 785.5, 45])]),
    (556, None, [frame_box([2070, 788, -60], [2150, 900, 60]), *(frame_box([2060, 832, s*450-16], [2140, 868, s*450+16]) for s in (-1, 1)),
                 *(frame_box([2074, 815, min(s*564, s*604)], [2130, 900, max(s*564, s*604)]) for s in (-1, 1))]),
    (555, None, [frame_box([1540, 770, s*553-22], [1625, 860, s*553+22]) for s in (-1, 1)]),
    (1170, None, [frame_box([-2020, 768, -9], [-1996, 790, 9]), frame_box([-1984, 768, -10.5], [-1964, 790, 10.5])]),
]


def crumbs(atlas, i):
    """Scoate cioburile rămase din tăierile vechi: bucăți sub 40 mm, cu cel mult 10 fețe, departe de restul ușii."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    from scipy.spatial import cKDTree
    parts = [(p, *atlas.data_of(p)) for p in atlas.parts(i)]
    out, removed = [], 0
    label = []
    for p, v, n, f, c, t in parts:
        same = np.unique(v.round(1), axis=0, return_inverse=True)[1].ravel()
        e = np.vstack([same[f[:, [0, 1]]], same[f[:, [1, 2]]]])
        label.append(connected_components(coo_matrix((np.ones(len(e)), e.T), (same.max()+1,)*2), directed=False)[1][same])
    small = []
    for (p, v, n, f, c, t), g in zip(parts, label):
        count = np.bincount(g[f[:, 0]], minlength=g.max()+1)
        size = np.array([np.ptp(v[g == h], axis=0).max() if count[h] and count[h] <= 10 else 1e9 for h in range(g.max()+1)])
        small.append(np.nonzero(size < 40)[0])
    def spots(v, f):                                       # vârfuri și puncte pe fețe, la cel mult 4 mm
        q = v[f]
        k = np.clip(np.ceil(np.linalg.norm(q-np.roll(q, 1, 1), axis=2).max(1)/4), 1, 40).astype(int)
        rows = []
        for m in np.unique(k):
            a, b = np.meshgrid(np.arange(m+1), np.arange(m+1), indexing='ij')
            w = np.c_[a[a+b <= m], b[a+b <= m], m-(a+b)[a+b <= m]]/m
            rows.append(np.einsum('wj,tjk->twk', w, q[k == m]).reshape(-1, 3))
        return np.vstack(rows)
    rest = cKDTree(np.vstack([spots(v, f[~np.isin(g[f[:, 0]], s)]) for (p, v, n, f, c, t), g, s in zip(parts, label, small) if (~np.isin(g[f[:, 0]], s)).any()]))
    for (p, v, n, f, c, t), g, s in zip(parts, label, small):
        drop = [h for h in s if rest.query(v[g == h])[0].min() > 4]
        if not drop:
            out.append(p)
            continue
        keep = ~np.isin(g[f[:, 0]], drop)
        removed += (~keep).sum()
        if keep.any():
            used, k = np.unique(f[keep], return_inverse=True)
            out.append(atlas.primitive(p['material'], v[used], n[used], k.reshape(-1, 3), None if c is None else c[used], None if t is None else t[used]))
    atlas.g['meshes'][atlas.g['nodes'][i]['mesh']]['primitives'] = out
    return removed


def update(atlas):
    for left, right, boxes in CUTS:
        carve(atlas, left, boxes)
        if right is not None:
            carve(atlas, right, boxes, -1)
    loom(atlas)
    hose(atlas)
    triangle(atlas)
    filler(atlas)
    seal(atlas, 117, 1)
    seal(atlas, 110, -1)
    pillar_seal(atlas, 312, 1)
    pillar_seal(atlas, 304, -1)
    for i, trim_, side in ((311, 861, 1), (303, 866, -1)):
        warp(atlas, i, lambda v: v-np.c_[np.zeros((len(v), 2)), side*post.recess(v[:, 0], v[:, 1], v[:, 2]*side)])
        post.shifted(atlas, trim_, lambda v: v-np.c_[np.zeros((len(v), 2)), side*post.edge(v[:, 0], v[:, 1], v[:, 2]*side)])
    post.update(atlas)
    rear_pocket(atlas, 1)
    rear_pocket(atlas, -1)
    assert sum(crumbs(atlas, i) for i in (1200, 1201, 1202, 1203)) > 20
    g = plates()
    put(atlas, 310, g)
    put(atlas, 302, flipped(g))
