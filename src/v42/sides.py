"""Flancurile: aripile față, bandourile laterale și pragurile."""
import numpy as np
from manifold3d import CrossSection, Manifold
from skin import body, ease, mirror, ramp, surface, warp, weld, write
from solid import loft, mesh

CLADDING = 22

# Pragul. Cotele Y sunt citite din desenul cotat de fabrică; adâncimea relativă din V41 și fotografii (estimat).
OUTER = ((-1100, 828), (-1000, 829.5), (-830, 832), (-700, 832.6), (-300, 836.2), (0, 838), (300, 839), (600, 839.4), (780, 838.5), (829, 838))
BOTTOM = ((-1100, 157), (-950, 170), (-790, 181), (-400, 190), (0, 198), (700, 199), (829, 192))
TOP, SEAM = 302, 305.5                                     # muchia de sus a pragului și cea de jos a bandourilor
JACK = ((-740, 0), (732, 0))                               # capacele locașurilor de cric


def refine(v, n, c, f, mask, limit):
    """Împarte laturile mai lungi decât `limit` ale fețelor alese, fără crăpături față de vecini."""
    for _ in range(6):
        e = np.sort(np.vstack([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), axis=1)
        own = np.tile(mask, 3)
        long = own & (np.linalg.norm(v[e[:, 0]]-v[e[:, 1]], axis=1) > limit)
        if not long.any():
            break
        # laturile cu aceeași poziție se împart împreună, chiar dacă vârfurile sunt dublate
        key = np.unique(np.round(v, 3), axis=0, return_inverse=True)[1].ravel()
        geo = np.sort(key[e], axis=1)
        code = geo[:, 0]*(key.max()+1)+geo[:, 1]
        split = np.isin(code, code[long])
        pairs, where = np.unique(e[split], axis=0, return_inverse=True)
        mid = np.full(len(e), -1)
        mid[split] = len(v)+where.ravel()
        m = mid.reshape(3, -1).T
        v = np.vstack([v, v[pairs].mean(1)])
        q = n[pairs].mean(1)
        n = np.vstack([n, q/np.linalg.norm(q, axis=1)[:, None]])
        c = np.vstack([c, c[pairs].mean(1)])
        out, flag = [], []
        for t, k, g in zip(f, m, mask):
            s = (k >= 0).sum()
            if s == 0:
                new = [t]
            elif s == 3:
                new = [(t[0], k[0], k[2]), (k[0], t[1], k[1]), (k[2], k[1], t[2]), (k[0], k[1], k[2])]
            else:
                j = int(np.argmax(k >= 0)) if s == 1 else (int(np.argmin(k))+1) % 3
                a, b, d = np.roll(t, -j)
                p, r = np.roll(k, -j)[:2]
                new = [(a, p, d), (p, b, d)] if s == 1 else [(p, b, r), (a, p, r), (a, r, d)]
            out += [tuple(map(int, x)) for x in new]
            flag += [g]*len(new)
        f, mask = np.array(out), np.array(flag)
    return v, n, c, f, mask


def fair(v, n, c, f, mask, free, known):
    """Netezește adâncimea Z a vârfurilor libere (placă subțire prin punctele cunoscute) și refac normalele lor."""
    u, g, w = weld(v, f[mask])
    act = np.unique(g)
    loose = np.zeros(len(u), bool)
    loose[w[free]] = True
    loose[w[~free & np.isin(np.arange(len(v)), f[mask])]] = False
    data = np.zeros(len(u), bool)
    data[w[known]] = True
    k = np.full(len(u), -1)
    k[act] = np.arange(len(act))
    L = np.zeros((len(act), len(act)))
    for a, b in np.unique(np.sort(np.vstack([g[:, [0, 1]], g[:, [1, 2]], g[:, [2, 0]]]), axis=1), axis=0):
        q = 1/np.linalg.norm(u[a, :2]-u[b, :2]).clip(1)
        L[k[a], k[b]] = L[k[b], k[a]] = q
    L /= L.sum(1)[:, None]
    L -= np.eye(len(act))
    x, y = loose[act], u[act, 2]
    weight = np.where(data[act], .02, .0)[x]
    B = L[loose_rows(L, x)]
    rhs = -B[:, ~x]@y[~x]
    A = np.vstack([B[:, x], np.diag(weight)])
    sol = np.linalg.lstsq(A, np.r_[rhs, weight*y[x]], rcond=None)[0]
    z = u[:, 2].copy()
    z[act[x]] = sol
    v = v.copy()
    touched = loose[w] & np.isin(np.arange(len(v)), f[mask])
    v[touched, 2] = z[w[touched]]
    # normale medii pe unghi, din fețele zonei
    p = np.c_[u[:, :2], z][g]
    face = np.cross(p[:, 1]-p[:, 0], p[:, 2]-p[:, 0])
    face /= np.linalg.norm(face, axis=1)[:, None]
    acc = np.zeros((len(u), 3))
    for j in range(3):
        a, b = p[:, (j+1) % 3]-p[:, j], p[:, j-1]-p[:, j]
        ang = np.arccos(np.clip((a*b).sum(1)/np.linalg.norm(a, axis=1)/np.linalg.norm(b, axis=1), -1, 1))
        np.add.at(acc, g[:, j], face*ang[:, None])
    acc /= np.maximum(np.linalg.norm(acc, axis=1), 1e-9)[:, None]
    n = n.copy()
    n[touched] = acc[w[touched]]
    return v, n, c


def loose_rows(L, x):
    """Rândurile care ating cel puțin o necunoscută."""
    return x | (abs(L[:, x]) > 0).any(1)


def outside(atlas, i, k, side):
    v, n, f, c, t = atlas.data_of(atlas.parts(i)[k])
    p = v[f]
    m = np.cross(p[:, 1]-p[:, 0], p[:, 2]-p[:, 0])
    m /= np.maximum(np.linalg.norm(m, axis=1), 1e-9)[:, None]
    return lambda x, y: side*surface(p, m, np.atleast_1d(x), np.atleast_1d(y), side=side)


def fender(atlas, i, door, side):
    """Panoul din spatele pasajului se așază în planul ușii. Reflexiile nu mai trec printr-o vale de 5 mm."""
    ys = np.arange(535, 811, 5.)
    own, near = outside(atlas, i, 0, side), outside(atlas, door, 1, side)
    step = near(np.full(len(ys), -820.), ys)-1-own(np.full(len(ys), -872.), ys)
    ok = np.isfinite(step)                                 # liniile foarte subțiri de contur pot scăpa razei
    assert ok.mean() > .8, step
    step = np.interp(ys, ys[ok], step[ok])
    step = np.convolve(np.pad(np.clip(step, -8, 1), 3, 'edge'), np.ones(7)/7, 'valid')
    ys, step = np.r_[ys, 830], np.r_[step, 0]

    def shift(v):
        """Deplasarea spre interior, plină la ușă și zero la pasaj."""
        s = np.clip((v[:, 0]+1130)/255, 0, 1)
        return np.interp(v[:, 1], ys, step)*(s*.7+.3*s*s)*(v[:, 2]*side > 700)*(v[:, 0] < -835)

    parts = []
    for k, p in enumerate(atlas.parts(i)):
        v, n, f, c, t = atlas.data_of(p)
        v[:, 2] += side*shift(v)
        if k == 0:
            q = v[f]
            m = np.cross(q[:, 1]-q[:, 0], q[:, 2]-q[:, 0])
            m /= np.maximum(np.linalg.norm(m, axis=1), 1e-9)[:, None]
            zone = ((m[:, 2]*side > .85) & (q[:, :, 1] < 712).all(1) & (q[:, :, 1] > 500).all(1)
                    & (q[:, :, 0] > -1880).all(1) & (q[:, :, 0] < -862).all(1))
            old = len(v)
            v, n, c, f, zone = refine(v, n, c, f, zone, 26)
            inside = np.isin(np.arange(len(v)), f[zone]) & ~np.isin(np.arange(len(v)), f[~zone])
            key = np.unique(np.round(v, 3), axis=0, return_inverse=True)[1].ravel()
            e = np.sort(key[np.vstack([f[zone][:, [0, 1]], f[zone][:, [1, 2]], f[zone][:, [2, 0]]])], axis=1)
            u, count = np.unique(e, axis=0, return_counts=True)
            rim = np.isin(key, u[count == 1])
            r = np.hypot(v[:, 0]+1455.7, v[:, 1]-(312))            # răsfrângerea pasajului rămâne neschimbată
            free = inside & ~rim & (r > 402)
            known = np.arange(len(v)) < old
            v, n, c = fair(v, n, c, f, zone, free, known)
            c[free, :3] = 1
        parts.append(atlas.primitive(p['material'], v, n, f, c, t))
    atlas.g['meshes'][atlas.g['nodes'][i]['mesh']]['primitives'] = parts


def hem(solid):
    """Taie bandoul la rostul pragului. Nervura de la 300–311 mm era chiar marginea pragului."""
    s = solid.trim_by_plane([0, 1, 0], 316)

    def pull(v):
        low = v[:, 1] < 360
        v[low, 1] = SEAM+(v[low, 1]-316)*(360-SEAM)/44
        v[:, 2] -= np.sign(v[:, 2])*np.clip(SEAM+5-v[:, 1], 0, 5)*.35
        return v
    return warp(s, pull)


def rings(extra=0):
    """Profilul exterior al pragului stâng, pe secțiuni X."""
    xs = np.unique(np.r_[np.arange(-1100, 829, 40), [x for x, _ in OUTER], [x for x, _ in BOTTOM], 829.])
    out = []
    for x in xs:
        zo, yb = ramp(x, *OUTER), ramp(x, *BOTTOM)
        zo -= 5*(1-ease(x, -1100, -1080))+1.5*ease(x, 812, 829)       # capete ușor strânse
        q = [(TOP, zo-26), (TOP, zo-5), (TOP-1.2, zo-2), (TOP-4.5, zo), (285, zo-3.2), (264, zo-7.4), (240, zo-11.6), (229, zo-13.5)]
        height = 229-yb-1.5
        for t in (.3, .6, .85, 1):                                # panta de sus continuă, apoi se rotunjește spre podea
            q.append((229-height*t, zo-13.5-.18*height*t-(14.5-.18*height)*t**4))
        q += [(yb, zo-31), (yb, zo-46)]
        out.append([(x, y, z) for y, z in q])
    return np.array(out)


def sill():
    """Prag stâng: tablă de 3 mm, închisă la capete, cu conturul capacelor de cric."""
    outer = rings()
    full = loft(outer)
    inner = outer.copy()
    inner[:, :, 2] -= 3
    top = inner[:, :, 1] > TOP-2
    inner[:, :, 1] = np.where(top, inner[:, :, 1]-3, inner[:, :, 1])
    low = inner[:, -3:, 1]
    inner[:, -3:, 1] = low+3
    inner[:, 0, 2] -= 4
    inner[:, -1, 2] -= 4
    cut = loft(inner).trim_by_plane([1, 0, 0], -1097).trim_by_plane([-1, 0, 0], -826)
    shell = full-cut
    for x, _ in JACK:
        shape = CrossSection([[(x-28, 220), (x+24, 220), (x+28, 262), (x-24, 262)]])
        ring = (shape-shape.offset(-1.4)).extrude(60).translate([0, 0, 790])
        shell -= ring-full.translate([0, 0, -1.3])
    return shell


def update(atlas):
    changed = {}
    fender(atlas, 76, 1200, -1)
    fender(atlas, 77, 1201, 1)
    for i in (76, 77):
        changed[i] = 'Panoul dintre pasaj și ușă este adus în planul ușii. Suprafața și normalele sunt netezite, fără petele din reflexii.'
    door = outside(atlas, 142, 0, 1)
    ys = np.arange(318, 473, 5.)
    step = door(np.full(len(ys), -800.), ys)-1-outside(atlas, 138, 0, 1)(np.full(len(ys), -872.), ys)
    ys, step = np.r_[ys, 492], np.r_[step, 0]

    def flush(v):
        s = np.clip((v[:, 0]+1090)/215, 0, 1)
        v[:, 2] += np.sign(v[:, 2])*np.interp(v[:, 1], ys, step)*s
        return v
    for i in (137, 138, 141, 142, 143, 144):
        keep = [atlas.parts(i)[k] for k in range(1, len(atlas.parts(i)))]
        s = body(atlas, i, 0)
        if i in (137, 138):
            s = warp(s, flush)
        write(atlas, i, {CLADDING: [hem(s)]}, keep)
        changed[i] = 'Marginea de jos urcă la rostul real cu pragul (Y ≈ 305 mm). Partea de sub rost ține acum de prag.'
    # talpa lonjeronului interior ieșea până la Z 825; pragul nou o acoperă
    parts = []
    for p in atlas.parts(957):
        v, n, f, c, t = atlas.data_of(p)
        v[:, 0] = np.where(abs(v[:, 2]) > 780, np.maximum(v[:, 0], -1096), v[:, 0])
        v[:, 2] = np.clip(v[:, 2], -806, 806)
        parts.append(atlas.primitive(p['material'], v, n, f, c, t))
    atlas.g['meshes'][atlas.g['nodes'][957]['mesh']]['primitives'] = parts
    changed[957] = 'Talpa exterioară este retrasă la Z ±806 mm, sub învelișul pragului.'
    left = sill()
    front = left.trim_by_plane([-1, 0, 0], 802.)
    rear = left.trim_by_plane([1, 0, 0], -802.)
    write(atlas, 1099, {CLADDING: [mesh(s, 52) for s in (front, mirror(front))]})
    write(atlas, 1408, {CLADDING: [mesh(rear, 52)]})
    write(atlas, 1407, {CLADDING: [mesh(mirror(rear), 52)]})
    changed[1099] = 'Capătul din față al pragului, continuu cu 1407 și 1408, coborât spre roată ca în desenul de fabrică.'
    for i in (1407, 1408):
        changed[i] = 'Prag continuu până la Y ≈ 302 mm, ieșit cu circa 10 mm față de uși, cu conturul capacelor pentru cric.'
    return changed
