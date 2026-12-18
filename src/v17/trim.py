"""Ornamentul de sub faruri, ID 147, refăcut ca fâșie continuă de la grilă până la pasajul roții.

Pe fotografiile W201 facelift, sub far și sub semnalizare se vede o fâșie vopsită,
apoi rostul spre muchia barei. În V16 rămânea un gol de 16–31 mm între bara 150
(sus la Y 541 mm) și faruri (Y 564 mm), iar la colț aripa coboară doar până la 566–572 mm.
Traseul în plan se calculează la reconstrucție din secțiunile V16 ale farului,
semnalizării, garniturii inferioare și aripii. Pe colț, V16 avea în nodul 1098 o cutie
în nuanța Sacco, cu circa 14 mm în afara aripii și cu căptușeala neagră vizibilă printre fețe.
Fotografiile arată aripa coborând până la fâșie, deci acele triunghiuri din fața roții se elimină,
iar fâșia continuă la 1 mm în afara aripii. Coordonatele sunt în metri, axele glTF.
"""
import numpy as np

SOURCE = 'https://angliacarauctions.co.uk/auctions/2718-30-Aug-2025/11758~1-1991-mercedes-190e-20-auto'
# Stânga mașinii (Z pozitiv). Dreapta se obține prin oglindire, după verificarea simetriei.
LAMP = (635, 636, 637, 646, 647)   # far, garnitură, carcasă, semnalizare, garnitură semnalizare
SEAL = 649                         # garnitura inferioară a farului, Y 549–562 mm
FENDER = 77
MIRROR = {635: 619, 636: 620, 637: 621, 646: 630, 647: 631, 649: 633, 77: 76}
CENTER = np.array([-1.70, .40])    # pol pentru razele în plan (X, Z)
START = (-2.09, .356)              # lângă rama grilei 709, care se termină la Z 353 mm
HULL_X = -1.90
STOP_X = -1.772                    # capătul conturului; după el aripa coboară în pasaj la X −1.762 m
END_X = -1.7648                    # prelungire dreaptă până la 0,6 mm de buza verticală a pasajului din aripa 77 (X −1.7637 m)
CUT_LAMP, CUT_FENDER, CUT_SEAL = .567, .578, .556   # înălțimile secțiunilor orizontale
BOTTOM = .5440                     # rost estimat de 1,5 mm minim peste bara 150, sus la 541–543 mm
SEAM = .0015
LIP = 1098                         # carcase roți față, cu buza de colț din V16
PAINT = 15                         # Vopsea 355, ca aripa 77
CORNER_X, CORNER_Y, CORNER_Z = -1.757, .536, .68   # colțul din fața roții, după centrul triunghiului
TOP = .5635                        # sub farul și semnalizarea de la 564 mm
CLEAR = .0003                      # joc sub far, semnalizare și aripă
THICK = .003                       # grosime estimată
PROUD_FRONT, PROUD_SIDE = .0005, .0003   # joc față de garnitura farului, respectiv față de far și aripă
LEDGE, KNEE = .005, .006           # fața superioară înclinată: avans la bază și înălțimea porțiunii verticale
LEDGE_Z = (.62, .6935)             # avansul scade lin până la rostul dintre far și semnalizare
SEAM_Z, SEAM_GAP = .6935, .0015    # rostul vertical: capătul farului 635/636 (Z 692–696 mm) și începutul semnalizării
CHAMFER = .0008
STEP = .004


def triangles(atlas, ids):
    return np.vstack([atlas.mesh(p)[0][atlas.mesh(p)[1]] for i in ids for p in atlas.parts(i)]).astype(float)


def section(t, y):
    """Segmentele (X, Z) ale secțiunii orizontale la înălțimea y."""
    d = t[:, :, 1]-y
    t, d = t[(d.min(1) < 0) & (d.max(1) > 0)], d[(d.min(1) < 0) & (d.max(1) > 0)]
    out = []
    for a, b in ((0, 1), (1, 2), (2, 0)):
        cut = d[:, a]*d[:, b] < 0
        p = t[:, a]+(t[:, b]-t[:, a])*(d[:, a]/(d[:, a]-d[:, b]+1e-30))[:, None]
        out.append(np.where(cut[:, None], p[:, [0, 2]], np.nan))
    out = np.stack(out, 1)
    keep = (~np.isnan(out[:, :, 0])).sum(1) == 2
    return np.array([s[~np.isnan(s[:, 0])] for s in out[keep]])


def reach(segments, direction):
    """Cea mai îndepărtată intersecție a razei din CENTER cu segmentele."""
    a, e = segments[:, 0], segments[:, 1]-segments[:, 0]
    det = -direction[0]*e[:, 1]+direction[1]*e[:, 0]
    r = a-CENTER
    with np.errstate(divide='ignore', invalid='ignore'):
        t = (-r[:, 0]*e[:, 1]+r[:, 1]*e[:, 0])/det
        u = (direction[0]*r[:, 1]-direction[1]*r[:, 0])/det
    hit = (abs(det) > 1e-12) & (u >= 0) & (u <= 1) & (t > 0)
    return t[hit].max() if hit.any() else np.nan


def turn(a, b, c):
    """Produsul vectorial în plan (X, Z) al segmentelor a–b și a–c."""
    return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])


def outline(atlas):
    # Aripa coboară doar la 566–572 mm pe colț, deci se taie puțin mai sus.
    lamp = np.vstack([section(triangles(atlas, LAMP+(FENDER,)), CUT_LAMP),
                      section(triangles(atlas, (FENDER,)), CUT_FENDER)])
    seal = section(triangles(atlas, (SEAL,)), CUT_SEAL)
    lamp = lamp[(lamp[:, :, 0] < STOP_X+.004).all(1)]
    first = np.arctan2(START[1]-CENTER[1], CENTER[0]-START[0])
    last = np.arctan2(.80-CENTER[1], CENTER[0]-STOP_X)
    rows = []
    for angle in np.linspace(first, last, 4000):
        d = np.array([-np.cos(angle), np.sin(angle)])
        t_lamp, t_seal = reach(lamp, d), reach(seal, d)
        if np.isnan(t_lamp):
            continue
        # Fața exterioară: cu 0,5 mm + grosimea în fața garniturii farului, cu 1 mm în afara farului și aripii.
        rows.append((angle, np.nanmax([t_seal+PROUD_FRONT+THICK, t_lamp+PROUD_SIDE])))
    angle, radius = np.array(rows).T
    # Maxim pe 41 de raze, apoi două medii pe 21: elimină zgomotul secțiunilor, fără să intre în piese.
    radius = np.max([np.pad(radius, 20, mode='edge')[k:k+len(radius)] for k in range(41)], 0)
    for _ in range(2):
        radius = np.convolve(np.pad(radius, 10, mode='edge'), np.ones(21)/21, 'valid')
    points = CENTER+np.column_stack([-np.cos(angle), np.sin(angle)])*radius[:, None]
    points = points[points[:, 0] <= STOP_X]
    # Conturul din plan al colțului este convex: până la X −1,90 m, învelitoarea convexă elimină
    # ondulările dintre garnitura farului și semnalizare și rămâne în exteriorul tuturor punctelor.
    # Pe lateral rămâne traseul de la 1 mm de aripă.
    hull = []
    for k, p in enumerate(points):
        while len(hull) > 1 and turn(points[hull[-2]], points[hull[-1]], p) > 0:
            hull.pop()
        hull.append(k)
    # Racord pe un vârf al învelitorii, unde traseul inițial și învelitoarea coincid.
    join = next(k for k in hull if points[k, 0] >= HULL_X)
    hull = np.vstack([points[[k for k in hull if k < join]], points[join:]])
    length = np.r_[0, np.cumsum(np.linalg.norm(np.diff(hull, axis=0), axis=1))]
    s = np.arange(0, length[-1], .001)
    points = np.column_stack([np.interp(s, length, hull[:, k]) for k in (0, 1)])
    # Rotunjire ușoară a vârfurilor învelitoarii, pe 9 mm.
    pad = np.pad(points, ((4, 4), (0, 0)), mode='edge')
    points = np.mean([pad[k:k+len(points)] for k in range(9)], 0)
    length = np.r_[0, np.cumsum(np.linalg.norm(np.diff(points, axis=0), axis=1))]
    s = np.linspace(0, length[-1], int(length[-1]/STEP)+2)
    return np.column_stack([np.interp(s, length, points[:, k]) for k in (0, 1)])


def rays(t):
    """Intersecții verticale cu triunghiurile t, pentru un punct (X, Z)."""
    lo, hi = t[:, :, [0, 2]].min(1), t[:, :, [0, 2]].max(1)
    a, b, c = t.transpose(1, 0, 2)
    u, v = (b-a)[:, [0, 2]], (c-a)[:, [0, 2]]
    det = u[:, 0]*v[:, 1]-u[:, 1]*v[:, 0]

    def heights(q):
        k = (lo <= q).all(1) & (hi >= q).all(1) & (abs(det) > 1e-14)
        r = q-a[k][:, [0, 2]]
        s = (r[:, 0]*v[k, 1]-r[:, 1]*v[k, 0])/det[k]
        w = (u[k, 0]*r[:, 1]-u[k, 1]*r[:, 0])/det[k]
        inside = (s >= 0) & (w >= 0) & (s+w <= 1)
        return (a[k][:, 1]+s*(b-a)[k][:, 1]+w*(c-a)[k][:, 1])[inside]
    return heights


def floor(atlas, path, normal):
    """Marginea inferioară: rost minim peste bara 150 și garnitura 146."""
    t = triangles(atlas, (146, 150))
    t = t[(t[:, :, 1].max(1) > .53) & (t[:, :, 0].min(1) < STOP_X+.01) & (t[:, :, 2].max(1) > .3)]
    heights = rays(t)
    bottom = []
    for p, n in zip(path, normal):
        y = np.concatenate([heights(q) for q in (p+n*(LEDGE+.001), p+n*LEDGE/2, p+n*.001,
                                                  p-n*THICK/2, p-n*(THICK+.001))])
        y = y[y < .552]
        bottom.append(max(BOTTOM, y.max()+SEAM) if len(y) else BOTTOM)
    bottom = np.array(bottom)
    # Maxim pe 15 puncte (6 cm), apoi medie: muchia rămâne continuă și peste bară.
    bottom = np.max([np.pad(bottom, 7, mode='edge')[k:k+len(bottom)] for k in range(15)], 0)
    return np.maximum(bottom, np.convolve(np.pad(bottom, 7, mode='edge'), np.ones(15)/15, 'valid'))


def ceiling(atlas, path, normal):
    """Înălțimea superioară: sub far, semnalizare și marginea aripii."""
    t = triangles(atlas, LAMP+(FENDER, SEAL))
    t = t[(t[:, :, 1].max(1) > .549) & (t[:, :, 0].min(1) < STOP_X+.01) & (t[:, :, 2].max(1) > .3)]
    heights = rays(t)
    wall = triangles(atlas, (FENDER,))
    wall = wall[(wall[:, :, 1].min(1) < .60) & (wall[:, :, 0].min(1) < STOP_X+.01) & (wall[:, :, 2].max(1) > .6)]
    fender = wall[:, :, [0, 2]]
    top = []
    for p, n in zip(path, normal):
        lowest = np.inf
        # Raze verticale prin fața, mijlocul și spatele profilului.
        for q in (p-n*.0003, p-n*THICK/2, p-n*(THICK-.0003)):
            y = heights(q)
            y = y[y > .5515]
            if len(y):
                lowest = min(lowest, y.min())
        # Marginea aripii este un perete: secțiune verticală perpendiculară pe traseu.
        e = fender-p
        along = (e[:, :, 0]*n[0]+e[:, :, 1]*n[1])
        across = e[:, :, 0]*-n[1]+e[:, :, 1]*n[0]
        hit = (across.min(1) < 0) & (across.max(1) > 0)
        for tri, ac, al in zip(wall[hit], across[hit], along[hit]):
            for i, j in ((0, 1), (1, 2), (2, 0)):
                if ac[i]*ac[j] < 0:
                    f = ac[i]/(ac[i]-ac[j])
                    y, depth = tri[i, 1]+f*(tri[j, 1]-tri[i, 1]), al[i]+f*(al[j]-al[i])
                    if -.008 < depth < .0005 and y > .5515:
                        lowest = min(lowest, y)
        top.append(np.nan if np.isinf(lowest) else min(lowest-CLEAR, .575))
    top = np.array(top)
    # Fără piesă deasupra: sub faruri înălțimea nominală, la capătul din spate ultima valoare găsită.
    for k in range(len(top)):
        if np.isnan(top[k]):
            top[k] = top[k-1] if k and path[k, 0] > STOP_X else TOP
    # Minim pe 9 puncte, apoi medie: muchia rămâne dreaptă și sub toate obstacolele.
    # Pe prelungire, după STOP_X, muchia urmează direct buza oblică a pasajului.
    main = path[:, 0] <= STOP_X
    raw, top = top.copy(), top[main]
    top = np.min([np.pad(top, 4, mode='edge')[k:k+len(top)] for k in range(9)], 0)
    top = np.minimum(top, np.convolve(np.pad(top, 4, mode='edge'), np.ones(9)/9, 'valid'))
    return np.r_[top, np.minimum.accumulate(np.r_[top[-1], raw[~main]])[1:]]


def ledge(path):
    """Avansul bazei: 5 mm sub far, zero pe colț și sub aripă."""
    t = np.clip((LEDGE_Z[1]-abs(path[:, 1]))/(LEDGE_Z[1]-LEDGE_Z[0]), 0, 1)
    return LEDGE*t*t*(3-2*t)   # trecere fără cută la capetele intervalului


def solid(path, normal, top, bottom, advance, side):
    """Profil închis: bază verticală, față superioară înclinată spre cer, spate plat, capace.

    Pe fotografii, sub far se vede o față deschisă la culoare, orientată în sus. Baza avansează
    cu până la 5 mm peste bară, iar de la 6 mm înălțime fața urcă înclinat până la muchia de sus.
    """
    rings = []
    for (x, z), n, h, lo, f in zip(path, normal, top, bottom, advance):
        o = np.array([x, z])
        # Începe din colțul din spate, jos: profilul este convex, iar capacele sunt evantai din el.
        prof = [(-THICK, lo), (-THICK, h), (-CHAMFER, h), (0, h-CHAMFER),
                (f, lo+KNEE), (f, lo+CHAMFER), (f-CHAMFER, lo)]
        rings.append([(*(o+n*a)[:1], y, (o+n*a)[1]) for a, y in prof])
    rings = np.array(rings)*[1, 1, side]
    verts, faces = [], []
    m = rings.shape[1]
    for j in range(m):   # vârfuri separate pe fiecare latură, pentru muchii nete
        base = len(verts)
        verts.extend(np.column_stack([rings[:, j], rings[:, (j+1) % m]]).reshape(-1, 3))
        for k in range(len(rings)-1):
            a, b, c, d = base+2*k, base+2*k+1, base+2*k+2, base+2*k+3
            faces += [(a, c, b), (b, c, d)]
    for k, flip in ((0, True), (-1, False)):
        base = len(verts)
        verts.extend(rings[k])
        for j in range(1, m-1):
            faces.append((base, base+j+1, base+j) if flip else (base, base+j, base+j+1))
    verts, faces = np.array(verts), np.array(faces)
    # Orientare spre exterior după volumul cu semn al corpului închis.
    a, b, c = verts[faces].transpose(1, 0, 2)
    if np.einsum('ij,ij->i', a, np.cross(b, c)).sum() < 0:
        faces = faces[:, ::-1]
    return verts, faces


def normals(verts, faces):
    n = np.zeros_like(verts)
    a, b, c = verts[faces].transpose(1, 0, 2)
    cross = np.cross(b-a, c-a)
    for j in range(3):
        np.add.at(n, faces[:, j], cross)
    return n/np.linalg.norm(n, axis=1)[:, None]


def segment(atlas, path, lip):
    """Normale, margini și corp închis pentru o porțiune de traseu, pe ambele părți."""
    tangent = np.gradient(path, axis=0)
    tangent /= np.linalg.norm(tangent, axis=1)[:, None]
    normal = np.column_stack([-tangent[:, 1], tangent[:, 0]])
    normal *= np.sign((normal*(path-CENTER)).sum(1))[:, None]
    top, bottom = ceiling(atlas, path, normal), floor(atlas, path, normal)
    if lip:
        # Capătul se oprește unde buza pasajului ajunge la 4 mm deasupra marginii inferioare.
        end = np.argmax((top-bottom < .004) & (path[:, 0] > STOP_X)) or len(path)
        path, normal, top, bottom = path[:end], normal[:end], top[:end], bottom[:end]
    assert (top[path[:, 0] <= STOP_X]-bottom[path[:, 0] <= STOP_X] > .012).all()
    f = np.zeros(len(path)) if lip else ledge(path)
    return [solid(path, normal, top, bottom, f, side) for side in (1, -1)], path, top, bottom


def build(atlas):
    """Traseul complet, împărțit la rostul dintre far și semnalizare.

    Pe exemplarul proprietarului, fâșia 147 se termină sub capătul farului. Sub semnalizare
    și până la pasaj suprafața aparține aripii, la nivel cu ea și fără față superioară.
    """
    for left, right in MIRROR.items():
        a, b = triangles(atlas, (left,)), triangles(atlas, (right,))
        a, b = a.reshape(-1, 3)*[1, 1, -1], b.reshape(-1, 3)
        assert np.allclose([a.min(0), a.max(0)], [b.min(0), b.max(0)], atol=.002), left
    path = outline(atlas)
    # Prelungire în linie dreaptă după ultimul segment, până în spatele buzei pasajului.
    step = (path[-1]-path[-4])/np.linalg.norm(path[-1]-path[-4])
    reach_end = (END_X-path[-1, 0])/step[0]
    extra = np.r_[np.arange(STEP, reach_end-STEP/2, STEP), reach_end]
    path = np.vstack([path, path[-1]+extra[:, None]*step])
    length = np.r_[0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]
    cut = [np.interp(z, path[:, 1], length) for z in (SEAM_Z-SEAM_GAP/2, SEAM_Z+SEAM_GAP/2)]
    assert (np.diff(path[:, 1][path[:, 1] < SEAM_Z+.02]) > 0).all()

    def resample(lo, hi):
        s = np.r_[np.arange(lo, hi, STEP), hi]
        return np.column_stack([np.interp(s, length, path[:, k]) for k in (0, 1)])
    trim = segment(atlas, resample(0, cut[0]), False)
    lip = segment(atlas, resample(cut[1], length[-1]), True)
    return trim, lip


def corner(t):
    c = t.mean(1)
    return (c[:, 0] < CORNER_X) & (c[:, 1] > CORNER_Y) & (abs(c[:, 2]) > CORNER_Z)


def clear(atlas, rows, studio, registry):
    """Elimină din 1098 cutia de colț: buza 22 întreagă, căptușeala 135 și fâșia 15 din fața roții."""
    parts = atlas.parts(LIP)
    assert [p['material'] for p in parts] == [22, 135, 15]
    kept, meshes = [], []
    for p in parts:
        v, f = atlas.mesh(p)
        n = atlas.read(p['attributes']['NORMAL'])
        drop = corner(v[f])
        if p['material'] == 22:
            assert drop.all()
        else:
            # Restul căptușelii și al vopselei rămân neschimbate.
            assert v[f][drop][:, :, 1].max() < .575 and drop.sum() < len(f)
        f = f[~drop]
        if not len(f):
            meshes.append(([], [], []))
            continue
        used, f = np.unique(f, return_inverse=True)
        f = f.reshape(-1, 3)
        p.update(attributes=dict(POSITION=atlas.append(v[used]), NORMAL=atlas.append(n[used])),
                 indices=atlas.append(f.ravel(), True))
        kept.append(p)
        meshes.append((v[used].tolist(), f.tolist(), n[used].tolist()))
    parts[:] = kept
    name = atlas.g['nodes'][LIP]['name']
    # Blender păstrează cele trei sloturi de material, cu primul gol.
    studio[name] = meshes
    v = np.vstack([atlas.mesh(p)[0] for p in kept]).astype(float)
    size = np.ptp(v, axis=0)[[0, 2, 1]]*1000
    count = sum(len(m[1]) for m in meshes)
    row = next(r for r in rows if int(r[0]) == LIP)
    old = int(row[11])
    label = 'Carcase roți față fără cutia de colț din fața roții, preluată de ornamentul 147'
    row[5:12] = [label, row[6], row[7], *size.round(2), count]
    row[-1] = 'V17'
    registry['Structură față']['faces'] += count-old
    atlas.data['geo9']['Structură față'][0] = [*size.round(2), label, 17, 'Structură față']


def merge(parts):
    offset, verts, faces = 0, [], []
    for v, f in parts:
        verts.append(v)
        faces.append(f+offset)
        offset += len(v)
    verts, faces = np.vstack(verts), np.vstack(faces)
    return verts, normals(verts, faces), faces


def colors(atlas, part):
    acc = atlas.g['accessors'][part['attributes']['COLOR_0']]
    view = atlas.g['bufferViews'][acc['bufferView']]
    assert acc['type'] == 'VEC4' and acc['componentType'] == 5121 and view.get('byteStride', 4) == 4
    return np.ndarray((acc['count'], 4), 'B', atlas.buf, view.get('byteOffset', 0)+acc.get('byteOffset', 0)).copy()


def append_colors(atlas, values):
    a = np.ascontiguousarray(values, 'uint8')
    atlas.g['bufferViews'].append(dict(buffer=0, byteOffset=len(atlas.buf), byteLength=a.nbytes,
                                       byteStride=4, target=34962))
    atlas.buf.extend(a.tobytes())
    atlas.buf.extend(b'\0'*(-len(atlas.buf) % 4))
    atlas.g['accessors'].append(dict(bufferView=len(atlas.g['bufferViews'])-1, count=len(a),
                                     type='VEC4', componentType=5121, normalized=True))
    return len(atlas.g['accessors'])-1


def fender(atlas, rows, studio, registry, i, lip):
    """Adaugă buza în partea vopsită a aripii i. Culoarea pe vârfuri vine de la cel mai apropiat vârf V16."""
    paint = atlas.parts(i)[0]
    assert paint['material'] == PAINT
    v, f = atlas.mesh(paint)
    n, c = atlas.read(paint['attributes']['NORMAL']), colors(atlas, paint)
    lv, lf = lip
    ln = normals(lv, lf)
    near = np.argmin(((lv[:, None, :]-v[None, :, :].astype(float))**2).sum(2), axis=1)
    paint['attributes'] = dict(POSITION=atlas.append(np.vstack([v, lv])), NORMAL=atlas.append(np.vstack([n, ln])),
                               COLOR_0=append_colors(atlas, np.vstack([c, c[near]])))
    paint['indices'] = atlas.append(np.vstack([f, lf+len(v)]).ravel(), True)
    name = atlas.g['nodes'][i]['name']
    # Blender: doar buza, unită apoi cu obiectul aripii, fără să se refacă restul.
    studio[name] = [(lv.tolist(), lf.tolist(), ln.tolist(), (c[near]/255).tolist())]
    vs = np.vstack([atlas.mesh(p)[0] for p in atlas.parts(i)]).astype(float)
    size = np.ptp(vs, axis=0)[[0, 2, 1]]*1000
    row = next(r for r in rows if int(r[0]) == i)
    count = int(row[11])+len(lf)
    label = 'Aripă față V16 cu buza de sub semnalizare coborâtă până la rostul barei'
    row[5:12] = [label, row[6], 'Buză estimată', *size.round(2), count]
    row[13], row[-1] = SOURCE, 'V17'
    registry[name]['faces'] += len(lf)
    atlas.data['geo9'][name][0] = [*size.round(2), label, 17, name]


def update(atlas, rows, studio, registry):
    clear(atlas, rows, studio, registry)
    # Ambele porțiuni se calculează pe geometria V16, înainte de a modifica aripile.
    strip, lip = build(atlas)
    left, right = lip[0]
    fender(atlas, rows, studio, registry, 77, left)
    fender(atlas, rows, studio, registry, 76, right)
    verts, n, faces = merge(strip[0])
    (part,) = atlas.parts(147)
    assert part['material'] == 22
    part['material'] = PAINT
    part.update(attributes=dict(POSITION=atlas.append(verts), NORMAL=atlas.append(n)),
                indices=atlas.append(faces.ravel(), True))
    v, f = atlas.mesh(part)
    name = atlas.g['nodes'][147]['name']
    studio[name] = [(v.tolist(), f.tolist(), atlas.read(part['attributes']['NORMAL']).tolist())]
    size = np.ptp(v.astype(float), axis=0)[[0, 2, 1]]*1000
    label = 'Fâșie în culoarea caroseriei sub far, până la rostul de lângă semnalizare'
    row = next(r for r in rows if int(r[0]) == 147)
    row[5:12] = [label, 'EPC 88/030 și W201 facelift • traseu din farurile și aripile V16',
                 'Delimitare estimată', *size.round(2), len(f)]
    row[13], row[-1] = SOURCE, 'V17'
    atlas.data['geo9']['Bară față'][2] = [*size.round(2), label, 17, 'Bară față']
