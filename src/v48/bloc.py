"""Îmbinarea motor–cutie: flanșa turnată a blocului și a băii, capacul din spate cu simering, clopotul, furca, cilindrul receptor și șuruburile.

Surse: manualul 602, 01-130 (P01-0160), 01-140 (P01-2207), 01-222 și 03-410 (P01-2198); EPC 25/015 și 26/517; clopotul 717.412 fotografiat din
patru părți (classicmercedesparts.co.uk 43032). Desenele nu arată nicio tablă între bloc și clopot: poziția 828 este capacul din spate al
blocului, cu simeringul arborelui cotit. Cilindrul receptor stă pe dreapta, cu tija în furcă; pivotul furcii este pe stânga."""
from ambreiaj import *
from conducte import BLACKPL

GEARBOX = (*range(515, 524), *range(525, 541), 1041, 1042)
WALL = -1211.                                              # fața din spate a peretelui blocului
SLAVE = A(0, 8, -92)                                       # axa cilindrului receptor față de axa cutiei
SEAT = -1010.                                              # talpa cilindrului, pe umărul clopotului
UP = A(0, 60, 14)/np.hypot(60, 14)
at2 = lambda q: A(0, AXIS+q[1], q[0])


def gather(p, atlas):
    v, n, f, color, uv = atlas.data_of(p)
    u, back = np.unique(v.round(3), axis=0, return_inverse=True)
    g = back.ravel()[f]
    g = g[(g[:, 0] != g[:, 1]) & (g[:, 1] != g[:, 2]) & (g[:, 0] != g[:, 2])]
    return Manifold(Mesh(u.astype('f4'), g.astype('u4')))


def before(atlas):
    """Cutia coboară pe axul cotit: 14,6 mm la volantă, nimic la flanșa de ieșire."""
    k = DROP/(OUTPUT-CRANK_FACE)
    weight = {80: lambda v: ease(-760, -660, v[:, 0]), 81: lambda v: 1+0*v[:, 0], 1118: lambda v: (1-ease(40, 100, np.abs(v[:, 2])))*ease(175, 215, v[:, 1]),
              1233: lambda v: ease(-195, -60, v[:, 2])}
    for i in (*GEARBOX, *weight):
        for j, p in enumerate(atlas.parts(i)):
            v, n, f, color, uv = atlas.data_of(p)
            w = weight.get(i, lambda v: 1+0*v[:, 0])(v)
            v[:, 1] -= k*np.clip(OUTPUT-v[:, 0], 0, None)*w
            n[:, 0] -= n[:, 1]*k*w*(v[:, 0] < OUTPUT)
            n /= np.linalg.norm(n, axis=1)[:, None]
            atlas.parts(i)[j] = atlas.primitive(p['material'], v, n, f, color, uv)


COVER = [(-29.5, 54.5), (39, 48), (-67, 1.5), (67, 3.5), (-68, -48), (69, -46)]


def cover_outline():
    arch = joined([disc((0, 0), 66, 96), shape([(-66, 0), (66, 0), (70, -62), (-70, -62)]), *[disc(np.array(q)*1.04, 9, 28) for q in COVER]])
    rings = [car(np.asarray(r)) for r in arch.to_polygons()]
    return shape(max(rings, key=len), 1.5)


def end_cover():
    k = cover_outline()
    s = across(k-disc((0, 0), 57, 96), WALL-5.8, WALL-.5, SHAFT)+round_([(WALL-1, 57), (WALL-1, 61), (WALL+.8, 60), (WALL+.8, 57)])
    heads = []
    for q in COVER:
        z, y = car(np.array(q)*1.04)
        heads.append(bolt([WALL-.5, AXIS+y, z], [1, 0, 0], 10, 4.4, 5, 3, 6))
    seal = round_([(WALL-5.6, 47), (WALL-5.6, 57), (WALL+.4, 57), (WALL+.4, 52), (WALL-1.6, 50), (WALL-1.6, 47)])
    return {828: {0: [s], STEEL: heads, RUBBER: [seal]}}


def bowl():
    """Clopotul turnat din spatele blocului, întreg; linia băii îl taie apoi în două."""
    names = {**HOLES, **DOWELS}
    s = across(CONTOUR.offset(-2.5), WALL-9.8, -1172, SHAFT)+across(CONTOUR, -1174, PLANE, SHAFT)
    room = across(scallop(CONTOUR.offset(-8), 9.2, names), WALL, PLANE+5, SHAFT)
    r = reach(scallop(CONTOUR.offset(-8), 9.2, names))
    assert r.min() > TIP+1.2, r.min()
    s -= room+(rod(WALL-20, PLANE+5, 43.5, C, n=72)-union([rod(WALL-20, PLANE+5, 8.2, STUD[k], n=28) for k in ('H4', 'H5')]))
    ribs = []
    for q in np.radians([-152, -118, -62, -28, 25, 60, 108]):  # nervurile peretelui, după P01-2207
        d, t = car(np.array([np.sin(q), np.cos(q)])), car(np.array([np.cos(q), -np.sin(q)]))*2.2
        o = lambda x, rad, g: A(x, AXIS+d[1]*rad+t[1]*g, d[0]*rad+t[0]*g)
        ribs.append(hull([o(x, rad, g) for x, rad in ((WALL-2, 84), (WALL+1.5, 84), (WALL+3, 104), (WALL+8, 112), (WALL+13, 160), (WALL-2, 160)) for g in (-1, 1)]))
    z, y = car((0, 143))
    plug = SHAFT+[0, y, z]
    s += union(ribs) ^ across(CONTOUR.offset(-4), WALL-3, PLANE, SHAFT)
    s = s-rod(WALL-20, PLANE+5, 43.5, C, n=72)+union([rod(WALL-9.8, PLANE, 8.2, STUD[k], n=28) for k in ('H4', 'H5')])
    s += rod(WALL-2, WALL+5, 27, plug)
    s -= rod(WALL-1, WALL+9, 22, plug)
    s -= across(cover_outline().offset(.5), WALL-20, WALL+2, SHAFT)
    for k in names:
        s -= rod(PLANE-26 if k not in ('H4', 'H5') else WALL-20, PLANE+5, 5.4 if k in ('H4', 'H5') else 5.1, STUD[k], n=24)
    return s


def bell(old):
    """Clopotul: gura urmează flanșa blocului, umărul din spate se leagă de carcasă la x −1003 (reperul cutiei)."""
    inverse = Manifold.transform(old, np.c_[TURN.T, MOUTH-TURN.T@MOUTH])
    rear = inverse.trim_by_plane([1, 0, 0], -1004)
    cut = inverse.transform([[0, 0, 1, 0], [0, 1, 0, -AXIS], [1, 0, 0, 0]]).slice(-1002)
    r2 = reach(cut)
    n = len(r2)
    t = np.arange(n)*2*np.pi/n
    r0 = reach(scallop(CONTOUR.offset(-4), 13))
    aim = np.arctan2(C[2], C[1]-AXIS)
    near = np.abs((t-aim+np.pi) % (2*np.pi)-np.pi) < np.radians(26)
    r0 = np.where(near, np.minimum(r0, 176), r0)
    e = 2.3
    r1 = (np.abs(np.sin(t)/141)**e+np.abs(np.cos(t)/149)**e)**(-1/e)+8*np.cos(t)
    r1 = np.maximum(r1, r2+3)
    MAIN = -1018.
    side = lambda x: r0+(r1-r0)*(x-PLANE)/(MAIN-PLANE)
    xs = (-1144, -1128, -1105, -1080, -1050, MAIN)
    outer = skin([(PLANE+.2, r0), *[(x, side(x)) for x in xs], (-1010, r1*.45+r2*.55), (-1002, r2)])
    mouth = reach(scallop(CONTOUR.offset(-13), 15.5))
    assert mouth.min() > 148, mouth.min()
    inner = skin([(PLANE-3, mouth), (-1145, mouth), (-1143.5, side(-1143.5)-5.5), *[(x, side(x)-5.5) for x in xs[1:-1]], (MAIN-3, r1-5.5), (-1015, r1*.6+r2*.4-6.5)])
    r = lambda q, k: q+(k-.5)*4
    ring = skin([(MAIN-4, r1-2), (MAIN-2, r1+4.5), (MAIN+2, r1+4.5), (MAIN+4, r1-2)])
    dome = round_([(PLANE, 0), (PLANE, 52), (-1142, 51.5), (-1122, 45), (-1107, 33), (-1097, 16), (-1094, 0)], C, 72)
    room = round_([(PLANE-3, 0), (PLANE-3, 46), (-1142, 45.5), (-1124, 39.5), (-1110, 27.5), (-1101, 11), (-1099, 0)], C, 72)
    for k in ('H4', 'H5'):                                   # locul șuruburilor electromotorului, pe lângă cupolă
        dome, room = dome-rod(-1143, -1080, 13, STUD[k], n=32), room-rod(-1170, -1080, 17, STUD[k], n=32)
    ribs = []
    for q in np.radians([-160, -128, -97, -60, -30, 2, 24, 140, 165, 190]):
        k = int(round(np.degrees(q) % 360/360*n)) % n
        d, u = A(0, np.cos(q), np.sin(q)), A(0, -np.sin(q), np.cos(q))*2
        m = lambda x, h: A(x, AXIS, 0)+d*(side(x)[k]+h)
        ribs.append(hull([m(x, h)+u*g for x, h in ((-1146, -4), (-1146, 3), (-1120, 4.5), (MAIN, 4.5), (MAIN, -4)) for g in (-1, 1)]))
    s = outer+ring+dome+union(ribs)+across(CONTOUR, PLANE, PLANE+14, SHAFT)
    for k in HOLES:
        s -= rod(PLANE+14, PLANE+60, 12.6, STUD[k], n=32)
    # peretele din spate, cu capacul rulmentului și tubul de ghidare
    s = s-inner-(room-rod(-1200, -1000, 0.1, C))
    plate = joined([disc((0, 0), 40, 64), *[CrossSection.batch_hull([disc((0, 0), 26, 40), disc(q, 9, 24)]) for q in ((-32, 48), (36, 45), (-40, -72), (38, -70))]])
    s += across(plate, -1019, -1009, SHAFT)
    pad = joined([CrossSection.batch_hull([disc((SLAVE[2], SLAVE[1]), 21, 40), *[disc((SLAVE[2]+UP[2]*g*31, SLAVE[1]+UP[1]*g*31), 11, 28) for g in (-1, 1)]])])
    s += across(pad, -1030, SEAT, SHAFT)
    s -= rod(-1040, -1000, 21, SHAFT)
    guide = round_([(-1104, 16.8), (-1104, 18.6), (-1012, 18.6), (-1012, 22), (-1008, 22), (-1008, 16.8)], n=64)
    s += rear+guide+round_([(-1016, 17.4), (-1016, 22.5), (-1009, 22.5), (-1009, 17.4)], n=64)
    s = pocket(s, -985, -64.7)
    s -= rod(-1040, SEAT+1, 14, SHAFT+SLAVE)
    for g in (-1, 1):
        s -= rod(-1040, SEAT+1, 4, SHAFT+SLAVE+UP*g*31, n=20)
    # fantele de ușurare de pe fața flanșei
    band_ = CONTOUR.offset(-4)-CONTOUR.offset(-8.6)
    band_ -= joined([disc(SPOT[k], 14.5, 32) for k in SPOT]+[disc((C[2], C[1]-AXIS), 57, 48)])
    band_ -= joined([shape([(0, -2.5), (260, -2.5), (260, 2.5), (0, 2.5)]).rotate(float(a)) for a in np.arange(7, 360, 14)])
    s -= across(joined([CrossSection([p]) for p in band_.to_polygons() if abs(CrossSection([p]).area()) > 40]), PLANE-1, PLANE+6, SHAFT)
    for k in SPOT:
        s -= rod(PLANE-2, PLANE+16, 5.6 if k in HOLES else 5, STUD[k], n=24)
    s = max(s.decompose(), key=lambda q: q.volume())
    pins = [rod(PLANE-9, PLANE+13, 5, STUD[k], n=24) for k in DOWELS]
    heads = [bolt([-1019, AXIS+q[1], q[0]], [-1, 0, 0], 13, 6, 0, 0, 8) for q in ((-32, 48), (36, 45), (-40, -72), (38, -70))]
    return s, pins+heads


def pocket(s, end=None, face=-64.):
    """Buzunarul din dreapta al carcasei, în care intră cilindrul receptor."""
    y = AXIS+SLAVE[1]
    liner = rbox([-1008, y-46, -90], [-898, y+46, -59], 3, 0)
    return s+(liner ^ rbox([s.bounding_box()[0]-1, 0, -400], [end or s.bounding_box()[3], 900, 400], .01, 0))-rbox([SEAT, y-41, -260], [-903, y+41, face], 4, 0)


def fork():
    """Furca presată, cu pivotul sferic pe stânga și tija cilindrului pe dreapta (EPC 26/517, pozițiile 8, 11 și 12)."""
    p = shape([(-99, 30), (-62, 33), (-34, 46), (34, 44), (62, 28), (99, 21), (99, -1), (62, -9), (32, -27), (-32, -25), (-62, 5), (-99, 9)], 5)
    s = across(p, -1066, -1052, SHAFT)-across(p.offset(-3.2)-disc((0, 0), 31, 64), -1062.6, -1040, SHAFT)-rod(-1080, -1040, 27.5, SHAFT)
    s = s-rod(-1070, -1060, 5, SHAFT+[0, 10, 88])
    ball = Manifold.sphere(6.4, 28).translate([-1061, AXIS+10, 88])+rod(-1058, -1012, 5, SHAFT+[0, 10, 88], n=28)+nut(A(-1030, AXIS+10, 88), A(-1022, AXIS+10, 88), 14)
    return {525: {2: [s], STEEL: [ball]}}


def slave():
    c = SHAFT+SLAVE
    ear = CrossSection.batch_hull([disc((SLAVE[2], SLAVE[1]), 19, 40), *[disc((SLAVE[2]+UP[2]*g*31, SLAVE[1]+UP[1]*g*31), 9, 28) for g in (-1, 1)]])
    s = across(ear, SEAT, SEAT+9, SHAFT)+rod(SEAT+8, -944, 15.5, c)+rod(-945, -938, 15, c, r1=12)+rod(-1022, SEAT+1, 13, c)
    s += cylinder(c+A(-958, 8, -3), c+A(-958, 24, -5), 9, n=28)
    s -= rod(-1030, -1012, 9, c)
    screws = [bolt(A(SEAT+9, *(c+UP*g*31)[1:]), [1, 0, 0], 13, 6, 26, 3.9, 8) for g in (-1, 1)]
    push = [rod(-1062, -1012, 4.6, c+[0, 6, 1], n=24)]
    bleed = rod(-940, -930, 4.5, c, n=6)+rod(-931, -924, 3, c, n=16)
    return {523: {0: [s], 3: [*screws, *push, bleed], RUBBER: [round_([(-1026, 5.2), (-1026, 9), (-1014, 12), (-1014, 5.2)], c+[0, 0, 0], 32)]}}


def bolts():
    out = []
    for k, p in STUD.items():
        if k in DOWELS:
            continue
        length = dict(H4=92, H5=92, H6=45, H7=45).get(k, 34)
        out.append(bolt([PLANE+14.1, p[1], p[2]], [1, 0, 0], 16, 9, length, 4.9, 11))
    return {516: {3: out}}


def parts():
    out = {**fork(), **slave(), **bolts()}
    return {**{i: {m: [lean(q) for q in items] for m, items in g.items()} for i, g in out.items()}, **end_cover()}


def patch(atlas):
    from forms import mesh
    prim = lambda m, s: atlas.primitive(m, *mesh(s, 34))
    # clopotul
    old = gather(atlas.parts(515)[0], atlas)
    s, steel = bell(old)
    atlas.parts(515)[:] = [prim(0, lean(s)), prim(STEEL, lean(union(steel)))]
    case = gather(atlas.parts(517)[0], atlas).transform(np.c_[TURN.T, MOUTH-TURN.T@MOUTH])
    case = pocket(case)
    assert len([q for q in case.decompose() if q.volume() > 50]) == 1
    atlas.parts(517)[0] = prim(atlas.parts(517)[0]['material'], lean(case))
    # blocul și baia: spatele vechi se retrage sub perete, apoi vine clopotul turnat, tăiat la linia băii
    for i, p in [(i, j) for i in (793, 794) for j in range(len(atlas.parts(i)))]:
        q = atlas.parts(i)[p]
        v, n, f, color, uv = atlas.data_of(q)
        if v[:, 0].max() > WALL-6:
            v[:, 0] = np.minimum(v[:, 0], WALL-6)
            atlas.parts(i)[p] = atlas.primitive(q['material'], v, n, f, color, uv)
    b = lean(bowl())
    low = slab(-400, JOINT)
    atlas.parts(793).append(prim(108, b-low))
    atlas.parts(794).append(prim(0, (b ^ slab(-400, JOINT-.4))))
    # arborele cotit: flanșă de 93 mm, cu centraj și opt găuri filetate
    for j, p in enumerate(list(atlas.parts(1238))):
        v, n, f, color, uv = atlas.data_of(p)
        keep = v[f][:, :, 0].min(1) < WALL-6
        v[:, 0] = np.minimum(v[:, 0], WALL-5)
        atlas.parts(1238)[j] = atlas.primitive(p['material'], v, n, f[keep], color, uv) if keep.any() else None
    atlas.parts(1238)[:] = [p for p in atlas.parts(1238) if p]
    end = round_([(WALL-5.8, 0), (WALL-5.8, 46.5), (F, 46.5), (F, 22.8), (F+11, 22.8), (F+11.7, 22), (F+11.7, 17), (F-12, 15.5), (F-12, 0)], n=120)
    for k in range(8):
        z, y = polar(36, 2*np.pi*k/8+.2)
        end -= rod(F-8, F+5, 5.2, SHAFT+[0, y, z], n=20)
    atlas.parts(1238).append(prim(3, end))
    # rulmentul de presiune vine după degetele plăcii
    for j, p in enumerate(atlas.parts(526)):
        v, n, f, color, uv = atlas.data_of(p)
        w = (v-MOUTH)@TURN                                  # alunecă pe tubul de ghidare: alezajul crește la 37,8 mm
        q = np.hypot(w[:, 1], w[:, 2])
        w[:, 1:] *= np.where(q < 20, 18.9/np.maximum(q, 1), 1)[:, None]
        atlas.parts(526)[j] = atlas.primitive(p['material'], (w+[22, 0, 0])@TURN.T+MOUTH, n, f, color, uv)
    # conducta: de la cilindrul din dreapta, peste carcasă, la furtunul vechi
    port = lean(SHAFT+SLAVE+A(-958, 24, -5))
    line = [port, port+[0, 14, -3], (-976, 450, -98), (-987, 490, -90), (-1000, 514, -44), (-1003, 523, 30), (-1000, 534, 116), (-998, 547, 190), (-998, 548, 206)]
    pipe_ = pipe(line, 2.6, n=14, step=5, radius=14)+nut(port, port+A(0, 10.5, -3), 13)+nut(A(-998, 548, 196), A(-998, 548, 206), 13)
    atlas.parts(524)[:] = [prim(3, pipe_), *[p for p in atlas.parts(524) if p['material'] != 3]]
    neighbours(atlas)
    wiring(atlas)


def warp(atlas, i, move, where=None):
    """Mută vârfurile unei piese; `move` întoarce pozițiile noi."""
    for j, p in enumerate(atlas.parts(i)):
        v, n, f, color, uv = atlas.data_of(p)
        w = move(v.copy())
        if np.abs(w-v).max() > 1e-6:
            atlas.parts(i)[j] = atlas.primitive(p['material'], w, n, f, color, uv)


def refine(p, atlas, region, longest=14., rounds=7):
    """Împarte triunghiurile lungi dintr-o zonă, cu aceleași puncte pe muchiile comune."""
    v, n, f, color, uv = atlas.data_of(p)
    assert color is None and uv is None
    for _ in range(rounds):
        t = v[f]
        touch = region(t.min(1), t.max(1))
        edges = np.sort(np.stack([f, np.roll(f, -1, 1)], -1), -1)
        size = np.linalg.norm(v[edges[..., 0]]-v[edges[..., 1]], axis=-1)
        # cheia muchiei este geometrică, fiindcă vârfurile sunt dublate la muchiile vii
        key = np.round(np.sort(np.stack([v[edges[..., 0]], v[edges[..., 1]]], 2).reshape(len(f), 3, 2, 3), 2).reshape(len(f), 3, 6), 2)
        flat_, inverse = np.unique(key.reshape(-1, 6), axis=0, return_inverse=True)
        wanted = np.zeros(len(flat_), bool)
        np.logical_or.at(wanted, inverse.ravel(), (touch[:, None] & (size > longest)).ravel())
        cut = wanted[inverse.ravel()].reshape(-1, 3)
        if not cut.any():
            break
        new, base = [], len(v)
        mids = np.full(cut.shape, -1)
        a, b = np.nonzero(cut)
        mids[a, b] = base+np.arange(len(a))
        i, j = f[a, b], f[a, (b+1) % 3]
        v, m = np.vstack([v, (v[i]+v[j])/2]), n[i]+n[j]
        n = np.vstack([n, m/np.linalg.norm(m, axis=1)[:, None]])
        for tri, c, q in zip(f, cut, mids):
            k = c.sum()
            if k == 0:
                new.append(tri)
            elif k == 3:
                new += [(tri[0], q[0], q[2]), (q[0], tri[1], q[1]), (q[2], q[1], tri[2]), tuple(q)]
            else:
                r = int(np.argmax(c)) if k == 1 else int(np.argmin(c))
                if k == 1:
                    x, y, z, w = tri[r], tri[(r+1) % 3], tri[(r+2) % 3], q[r]
                    new += [(x, w, z), (w, y, z)]
                else:                                       # muchia r rămâne întreagă
                    x, y, z, u, w = tri[r], tri[(r+1) % 3], tri[(r+2) % 3], q[(r+1) % 3], q[(r+2) % 3]
                    new += [(x, y, u), (x, u, w), (w, u, z)]
        f = np.array(new)
    return atlas.primitive(p['material'], v, n, f)


def neighbours(atlas):
    """Formele vechi care ocupau locul electromotorului și al clopotului se retrag."""
    from forms import mesh
    d = TURN[:, 0]

    def clear(v):                                           # peretele blocului lasă loc carcasei electromotorului
        c = lean(C+A(-1300, 0, 0))
        q = v-c
        q -= np.outer(q@d, d)
        r = np.linalg.norm(q, axis=1)
        k = (r < 41.5) & (v[:, 0] > -1450) & (v[:, 0] < -1226)
        v[k] += (q*(41.5/np.maximum(r, 1e-6)-1)[:, None])[k]
        return v
    p = atlas.parts(793)[1]
    v, n, f, color, uv = atlas.data_of(p)
    atlas.parts(793)[1] = atlas.primitive(p['material'], clear(v), n, f, color, uv)
    for i in (926, 778):                                    # colțul podelei șoferului, lângă cupola clopotului
        def back(v):
            v[:, 0] += 44*(1-ease(205, 240, v[:, 2]))*ease(355, 392, v[:, 1])*(1-ease(-1090, -1000, v[:, 0]))
            return v
        near = lambda lo, hi: (lo[:, 2] < 245) & (hi[:, 1] > 350) & (lo[:, 0] < -995)
        atlas.parts(i)[:] = [refine(p, atlas, near) if p['material'] in (104, 236) else p for p in atlas.parts(i)]
        warp(atlas, i, back)

    def lift(v):                                            # furtunul de retur trece peste clopot
        v[:, 1] += 15*ease(-150, -118, v[:, 2])*(1-ease(10, 110, v[:, 2]))
        return v
    warp(atlas, 670, lift)
    # senzorul de presiune stă la baza carcasei filtrului de ulei, nu în bloc
    for j, p in enumerate(list(atlas.parts(826))):
        v, n, f, color, uv = atlas.data_of(p)
        k = v[f].mean(1)
        keep = (k[:, 2] < 0)
        base, d = A(-1447, 650, 89), unit(A(.77, -.2, -.6))
        new = cylinder(base, base+d*9, 9.5, n=6) if p['material'] == 3 else cylinder(base+d*9, base+d*20, 7.5, 6.5, 24)
        w, m, g = mesh(new, 34)
        atlas.parts(826)[j] = atlas.primitive(p['material'], np.vstack([v, w]), np.vstack([n, m]), np.vstack([f[keep], g+len(v)]))


def wiring(atlas):
    """Cablajul: aceleași capete la senzori, pe deasupra solenoidului; firele groase ajung la bornele noi."""
    from forms import mesh
    big, small = lean(A(-1400, S[1]+9.4, S[2]+9.4)), lean(A(-1401, S[1]-12, S[2]+11))
    p = atlas.parts(287)[0]
    v, n, f, color, uv = atlas.data_of(p)
    atlas.parts(287)[0] = atlas.primitive(p['material'], v+np.c_[0*v[:, 0], 72*ease(-1262, -1340, v[:, 0]), 0*v[:, 0]], n, f, color, uv)
    hub = A(-1361, 542, 217)
    wires = [pipe(q, r, n=12, step=4, radius=12) for r, q in (
        (3.4, [hub, (-1376, 544, 214), big+[-3, 3, 14], big]),
        (2.2, [hub, (-1400, 536, 216), small+[-12, 14, 6], small]),
        (2.4, [hub, (-1412, 546, 216), (-1428, 510, 216), (-1430, 420, 213), (-1390, 340, 206), (-1370, 300, 176)]),
        (2.4, [hub, (-1367, 585, 192), (-1372, 624, 122), (-1398, 641, 86), (-1431, 645.8, 76.5)]))]
    atlas.parts(287)[1] = atlas.primitive(atlas.parts(287)[1]['material'], *mesh(union(wires)))
