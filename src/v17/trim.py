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
RIM_START = np.array([-2.0105, .5643, .7015])   # colțul aripii 77 sub semnalizare, V16
STOP_X = -1.772                    # capătul conturului; după el aripa coboară în pasaj la X −1.762 m
END_X = -1.7648                    # prelungire dreaptă până la 0,6 mm de buza verticală a pasajului din aripa 77 (X −1.7637 m)
CUT_LAMP, CUT_FENDER, CUT_SEAL = .567, .578, .556   # înălțimile secțiunilor orizontale
BOTTOM = .5440                     # rost estimat de 1,5 mm minim peste bara 150, sus la 541–543 mm
SEAM = .0015
LIP = 1098                         # carcase roți față, cu buza de colț din V16
PAINT = 15                         # Vopsea 355, ca aripa 77
CORNER_X, CORNER_Y, CORNER_Z = -1.757, .536, .68   # colțul din fața roții, după centrul triunghiului
TOP = .5635                        # sub farul și semnalizarea de la 564 mm
CLEAR = .0003                      # joc sub far și semnalizare
LIP_INSET, LIP_TUCK = 0., -.0001   # buza: la nivel cu aripa, cu muchia de sus pe marginea ei (0,1 mm sub)
THICK = .003                       # grosime estimată
PROUD_FRONT, PROUD_SIDE = .0005, .0003   # joc față de garnitura farului, respectiv față de far și aripă
LEDGE, KNEE = .005, .006           # fața superioară înclinată: avans la bază și înălțimea porțiunii verticale
LEDGE_Z = (.52, .6935)             # avansul scade lin, pe 17 cm, până la rostul dintre far și semnalizare
SEAM_Z, SEAM_GAP = .6935, .0020    # rostul vertical: capătul farului 635/636 (Z 692–696 mm) și începutul semnalizării
CHAMFER = .0008
RADIUS = .0025                     # muchia de jos rotunjită, ca pe fotografii
SEAL_BACK, SEAL_DEPTH = .002, .004  # garnitura 146: 2 mm în spatele feței aripii, 4 mm adâncime
RUBBER = 14                        # Cauciuc
BLEND = .05                        # racordul coloanelor libere spre pielea aripii
TAB = .0015                        # grosimea peretelui ascuns din spatele fâșiei 147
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


def outline(atlas, inset=False):
    # Aripa coboară doar la 566–572 mm pe colț, deci se taie puțin mai sus.
    lamp = section(triangles(atlas, LAMP), CUT_LAMP)
    wing = np.vstack([section(triangles(atlas, (FENDER,)), CUT_LAMP),
                      section(triangles(atlas, (FENDER,)), CUT_FENDER)])
    seal = section(triangles(atlas, (SEAL,)), CUT_SEAL)
    wing = wing[(wing[:, :, 0] < STOP_X+.004).all(1)]
    first = np.arctan2(START[1]-CENTER[1], CENTER[0]-START[0])
    last = np.arctan2(.80-CENTER[1], CENTER[0]-STOP_X)
    rows = []
    for angle in np.linspace(first, last, 4000):
        d = np.array([-np.cos(angle), np.sin(angle)])
        t_lamp, t_wing, t_seal = reach(lamp, d), reach(wing, d), reach(seal, d)
        if np.isnan(t_lamp) and np.isnan(t_wing):
            continue
        # Fața exterioară: 0,5 mm + grosimea în fața garniturii farului, 0,3 mm în afara farului.
        # Fâșia stă și în afara aripii. Buza continuă suprafața aripii, la nivel cu ea.
        t_wing = t_wing-LIP_INSET if inset else t_wing+PROUD_SIDE
        rows.append((angle, np.nanmax([t_seal+PROUD_FRONT+THICK, t_lamp+PROUD_SIDE, t_wing])))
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


def floor(atlas, path, normal, advance):
    """Marginea inferioară: rost minim peste bara 150 și garnitura 146."""
    t = triangles(atlas, (146, 150))
    t = t[(t[:, :, 1].max(1) > .53) & (t[:, :, 0].min(1) < STOP_X+.01) & (t[:, :, 2].max(1) > .3)]
    heights = rays(t)
    bottom = []
    for p, n, f in zip(path, normal, advance):
        # Doar sub amprenta reală a profilului, cu 1 mm în plus pe fiecare parte.
        y = np.concatenate([heights(q) for q in (p+n*(f+.001), p+n*f/2, p-n*THICK/2, p-n*(THICK+.001))])
        y = y[y < .552]
        bottom.append(max(BOTTOM, y.max()+SEAM) if len(y) else BOTTOM)
    return np.array(bottom)




def ceiling(atlas, path, normal, lip=False):
    """Înălțimea superioară: sub far, semnalizare și marginea aripii."""
    t = triangles(atlas, LAMP+((SEAL,) if lip else (FENDER, SEAL)))
    t = t[(t[:, :, 1].max(1) > .549) & (t[:, :, 0].min(1) < STOP_X+.01) & (t[:, :, 2].max(1) > .3)]
    heights = rays(t)
    wall = triangles(atlas, (FENDER,)+((647, 646, 637) if lip else ()))
    wall = wall[(wall[:, :, 1].min(1) < .60) & (wall[:, :, 0].min(1) < STOP_X+.01) & (wall[:, :, 2].max(1) > .6)]
    fender = wall[:, :, [0, 2]]
    top = []
    for p, n in zip(path, normal):
        lowest, edge = np.inf, np.inf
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
                    if -.008 < depth < .0015 and y > .5515:
                        edge = min(edge, y)
        if lip:
            # Muchia de sus a buzei urmează marginea aripii (0,1 mm sub ea) și rămâne sub semnalizare.
            value = min(lowest-CLEAR, edge+LIP_TUCK)
        else:
            value = min(lowest, edge)-CLEAR
        top.append(np.nan if np.isinf(value) else min(value, .58))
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


def solid(path, normal, top, bottom, advance, side, lip=False, tab=None):
    """Profil închis: bază verticală, față superioară înclinată spre cer, spate plat, capace.

    Pe fotografii, sub far se vede o față deschisă la culoare, orientată în sus. Baza avansează
    cu până la 5 mm peste bară, iar de la 6 mm înălțime fața urcă înclinat până la muchia de sus.
    """
    rings = []
    tab = np.zeros(len(path)) if tab is None else tab
    for (x, z), n, h, lo, f, depth in zip(path, normal, top, bottom, advance, tab):
        o = np.array([x, z])
        # Începe din colțul din spate, jos: profilul este convex, iar capacele sunt evantai din el.
        # Buza nu are teșitură sus: fața ei continuă direct din marginea aripii.
        prof = ([(-THICK, lo), (-THICK, h), (0, h)] if lip else
                [(-THICK, lo), (-THICK, h), (-CHAMFER, h), (0, h-CHAMFER)])
        prof += [(f, lo+KNEE)]+[(f-RADIUS+RADIUS*np.cos(a), lo+RADIUS+RADIUS*np.sin(a))
                                for a in np.radians([0, -18, -36, -54, -72, -90])]
        if not lip:
            # Perete ascuns în spate, coborât spre bară: închide privirea prin rost de jos.
            # Profilul începe din colțul interior al peretelui, din care capacele sunt evantai.
            prof = [(-THICK+TAB, lo), (-THICK+TAB, lo-depth), (-THICK, lo-depth)]+prof[1:]
        rings.append([(*(o+n*a)[:1], y, (o+n*a)[1]) for a, y in prof])
    rings = np.array(rings)*[1, 1, side]
    verts, faces, edge = [], [], []
    m = rings.shape[1]
    for j in range(m):   # vârfuri separate pe fiecare latură, pentru muchii nete
        base = len(verts)
        # Vârfurile muchiei de sus a feței exterioare (punctul 2 al profilului buzei).
        edge += [lip and ((j == 1 and q == 1) or (j == 2 and q == 0)) for k in range(len(rings)) for q in (0, 1)]
        verts.extend(np.column_stack([rings[:, j], rings[:, (j+1) % m]]).reshape(-1, 3))
        for k in range(len(rings)-1):
            a, b, c, d = base+2*k, base+2*k+1, base+2*k+2, base+2*k+3
            faces += [(a, c, b), (b, c, d)]
    for k, flip in ((0, True), (-1, False)):
        base = len(verts)
        verts.extend(rings[k])
        for j in range(1, m-1):
            faces.append((base, base+j+1, base+j) if flip else (base, base+j, base+j+1))
        edge += [False]*m
    verts, faces = np.array(verts), np.array(faces)
    # Orientare spre exterior după volumul cu semn al corpului închis.
    a, b, c = verts[faces].transpose(1, 0, 2)
    if np.einsum('ij,ij->i', a, np.cross(b, c)).sum() < 0:
        faces = faces[:, ::-1]
    return verts, faces, np.array(edge)


def normals(verts, faces, smooth=35):
    """Normale pe vârfuri, apoi netezire automată: vârfurile din același punct își mediază
    normalele când unghiul dintre ele este sub 35°. Muchiile de 90° rămân nete."""
    n = np.zeros_like(verts)
    a, b, c = verts[faces].transpose(1, 0, 2)
    cross = np.cross(b-a, c-a)
    for j in range(3):
        np.add.at(n, faces[:, j], cross)
    n /= np.linalg.norm(n, axis=1)[:, None]
    _, group = np.unique(verts.round(7), axis=0, return_inverse=True)
    group = group.ravel()
    order = np.argsort(group)
    out = n.copy()
    for g in np.split(order, np.flatnonzero(np.diff(group[order]))+1):
        if len(g) > 1:
            near = (n[g]@n[g].T) > np.cos(np.radians(smooth))
            avg = near.astype(float)@n[g]
            out[g] = avg/np.linalg.norm(avg, axis=1)[:, None]
    return out


def prepare(atlas, path, lip):
    """Normale, marginea de sus și cerința locală pentru marginea de jos."""
    tangent = np.gradient(path, axis=0)
    tangent /= np.linalg.norm(tangent, axis=1)[:, None]
    normal = np.column_stack([-tangent[:, 1], tangent[:, 0]])
    normal *= np.sign((normal*(path-CENTER)).sum(1))[:, None]
    advance = np.zeros(len(path)) if lip else ledge(path)
    part = dict(path=path, normal=normal, top=ceiling(atlas, path, normal, lip),
                raw=floor(atlas, path, normal, advance), advance=advance)
    if not lip:
        part['bar'] = bar_height(atlas, path-normal*(THICK-TAB/2))
    return part


def bar_height(atlas, plan):
    """Înălțimea barei 150 (sau a garniturii 146 V16) sub punctele din plan; NaN unde lipsește."""
    t = triangles(atlas, (150,))
    t = t[(t[:, :, 1].max(1) > .52) & (t[:, :, 0].min(1) < STOP_X+.01)]
    heights = rays(t)
    out = []
    for q in plan:
        y = heights(q)
        y = y[y < .552]
        out.append(y.max() if len(y) else np.nan)
    return np.array(out)


def finish(part, base, lip):
    """Corpurile închise pe ambele părți, cu marginea de jos dreaptă la nivelul base."""
    path, normal, top, advance = part['path'], part['normal'], part['top'], part['advance']
    bottom = np.full(len(path), base)
    if not lip:
        # Peretele din spate coboară până la 0,5 mm deasupra barei, cel mult 10 mm.
        drop = base-(part['bar']+.0005)
        part['tab'] = np.clip(np.nan_to_num(drop, nan=.004), .0003, .010)
    if lip:
        # Capătul se oprește unde buza pasajului ajunge la 4 mm deasupra marginii inferioare.
        end = np.argmax((top-bottom < .004) & (path[:, 0] > STOP_X)) or len(path)
        path, normal, top, bottom, advance = path[:end], normal[:end], top[:end], bottom[:end], advance[:end]
    assert (top[path[:, 0] <= STOP_X]-bottom[path[:, 0] <= STOP_X] > .012).all()
    tab = None if lip else part['tab']
    return [solid(path, normal, top, bottom, advance, side, lip, tab) for side in (1, -1)], path, top, bottom


def extend(path):
    """Prelungire în linie dreaptă după ultimul segment, până în spatele buzei pasajului."""
    step = (path[-1]-path[-4])/np.linalg.norm(path[-1]-path[-4])
    reach_end = (END_X-path[-1, 0])/step[0]
    extra = np.r_[np.arange(STEP, reach_end-STEP/2, STEP), reach_end]
    return np.vstack([path, path[-1]+extra[:, None]*step])


def cut(path, lo, hi):
    """Porțiunea de traseu între cotele Z lo și hi, reeșantionată cu capete exacte."""
    length = np.r_[0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]
    assert (np.diff(path[:, 1][path[:, 1] < SEAM_Z+.02]) > 0).all()
    a = 0 if lo is None else np.interp(lo, path[:, 1], length)
    b = length[-1] if hi is None else np.interp(hi, path[:, 1], length)
    s = np.r_[np.arange(a, b, STEP), b]
    return np.column_stack([np.interp(s, length, path[:, k]) for k in (0, 1)])


def build(atlas):
    """Fâșia 147 de sub far, până la rostul de lângă semnalizare (fără marginea de jos finală)."""
    for left, right in MIRROR.items():
        a, b = triangles(atlas, (left,)), triangles(atlas, (right,))
        a, b = a.reshape(-1, 3)*[1, 1, -1], b.reshape(-1, 3)
        assert np.allclose([a.min(0), a.max(0)], [b.min(0), b.max(0)], atol=.002), left
    return prepare(atlas, cut(outline(atlas), None, SEAM_Z-SEAM_GAP/2), False)


def rim(atlas, i):
    """Lanțul ordonat al marginii exterioare de jos a aripii i, de sub colțul semnalizării
    până în buza pasajului: poziții și câte un indice al vârfului V16 pentru fiecare poziție."""
    side = 1 if i == FENDER else -1
    v, f = atlas.mesh(atlas.parts(i)[0])
    v = v.astype(float)
    u, inv = np.unique(v.round(6), axis=0, return_inverse=True)
    inv = inv.ravel()
    rep = np.zeros(len(u), int)
    rep[inv[::-1]] = np.arange(len(v))[::-1]
    e = np.sort(np.vstack([inv[f][:, [0, 1]], inv[f][:, [1, 2]], inv[f][:, [2, 0]]]), axis=1)
    e, count = np.unique(e, axis=0, return_counts=True)
    adj = {}
    for a, b in e[count == 1]:
        adj.setdefault(a, []).append(b)
        adj.setdefault(b, []).append(a)
    start = min(adj, key=lambda k: np.linalg.norm(u[k]-RIM_START*[1, 1, side]))
    # Spre exterior: vecinul cu |Z| mai mare (marginea exterioară, nu peretele locașului semnalizării).
    chain = [start, max(adj[start], key=lambda k: u[k][2]*side)]
    while u[chain[-1]][0] < -1.74 and u[chain[-1]][1] > .54:
        chain.append(next(k for k in adj[chain[-1]] if k != chain[-2]))
    return u[chain], [np.flatnonzero(inv == k) for k in chain]


def skirt(atlas, i, base):
    """Continuarea aripii i în jos, de la marginea ei până la rostul barei.

    Coloanele pornesc din vârfurile marginii V16 (sudate pe ele), urmează tangenta suprafeței
    aripii în jos și se termină cu o rază de 2,5 mm întoarsă spre interior și un retur ascuns.
    În față, sub colțul semnalizării, câteva coloane noi leagă aripa de rostul de lângă far.
    Spre roată, coloanele se scurtează odată cu buza pasajului, deci nu rămâne o muchie de capăt.
    """
    side = 1 if i == FENDER else -1
    paint = atlas.parts(i)[0]
    normal_v16 = atlas.read(paint['attributes']['NORMAL']).astype(float)
    points, index = rim(atlas, i)
    # Ultima coloană: ultimul vârf dinaintea buzei pasajului, unde marginea începe să coboare.
    drop = np.argmax(np.r_[np.diff(points[:, 1]) < -.003, True])
    # Buza pasajului: doar până la primul vârf sub nivelul de jos al prelungirii.
    stop = drop+np.argmax(np.r_[points[drop:, 1] < base, True])
    # Muchia buzei coboară ușor spre față; ultima coloană stă înaintea celui mai avansat punct
    # al ei, ca banda de racord să nu se plieze peste coloanele anterioare.
    front = points[drop:stop+1, 0].min()-.001
    last = max(k for k in range(drop+1) if points[k, 0] <= front)
    arch, arch_index = points[last:stop+1], index[last:stop+1]
    points, index = points[:last+1], index[:last+1]

    def outer(candidates, direction):
        # Dintre vârfurile V16 din același punct, cel al pielii exterioare (normala spre exterior).
        return max(candidates, key=lambda k: normal_v16[k]@direction/np.linalg.norm(normal_v16[k]))
    # Coloanele din față: de la rost (traseul fâșiei, Z 694,5 mm) până la primul vârf al aripii.
    seam = cut(outline(atlas, True), SEAM_Z+SEAM_GAP/2, None)[0]*[1, side]
    lead = seam+np.linspace(0, 1, 5)[:-1, None]*(points[0, [0, 2]]-seam)
    plan = np.vstack([lead, points[:, [0, 2]]])
    tangent = np.gradient(plan, axis=0)
    tangent /= np.linalg.norm(tangent, axis=1)[:, None]
    out = np.column_stack([-tangent[:, 1], tangent[:, 0]])
    out *= np.sign((out*(plan-CENTER*[1, side])).sum(1))[:, None]
    left = plan*[1, side]
    lead_top = ceiling(atlas, left[:len(lead)], out[:len(lead)]*[1, side], True)
    facing = np.column_stack([out[:, 0], np.zeros(len(out)), out[:, 1]])
    index = np.array([outer(k, w) for k, w in zip(index, facing[len(lead):])])
    arch_index = np.array([outer(k, facing[-1]) for k in arch_index])
    unit = normal_v16[index]/np.linalg.norm(normal_v16[index], axis=1)[:, None]
    # Sudură doar pe pielea exterioară. Sub semnalizare, marginea V16 este muchia unui raft
    # orizontal (normala în sus): acolo vârful rămâne nou, cu normala spre exterior.
    skin = (unit*facing[len(lead):]).sum(1) > .7
    tops = np.vstack([np.column_stack([lead[:, 0], lead_top, lead[:, 1]]), points])
    surface = np.vstack([facing[:len(lead)], np.where(skin[:, None], unit, facing[len(lead):])])
    weld = np.r_[np.full(len(lead), -1), np.where(skin, index, -1)]
    # Coloane intermediare la cel mult 4 mm, pe muchiile marginii: suprafață fără fațete.
    dense_top, dense_normal, dense_weld = [tops[0]], [surface[0]], [weld[0]]
    for k in range(1, len(tops)):
        steps = int(np.ceil(np.linalg.norm(tops[k]-tops[k-1])/STEP))
        # Lângă raftul de sub semnalizare, coloanele intermediare coboară 0,2 mm sub muchia lui.
        gap = 0 if weld[k-1] >= 0 and weld[k] >= 0 else .0002
        for t in np.arange(1, steps)/steps:
            dense_top.append(tops[k-1]+t*(tops[k]-tops[k-1])-[0, gap, 0])
            nn = surface[k-1]+t*(surface[k]-surface[k-1])
            dense_normal.append(nn/np.linalg.norm(nn))
            dense_weld.append(-1)
        dense_top.append(tops[k])
        dense_normal.append(surface[k])
        dense_weld.append(weld[k])
    tops, surface, weld = np.array(dense_top), np.array(dense_normal), np.array(dense_weld)
    # Până la primul vârf sudat al pielii exterioare, coloanele nu sunt legate de aripă:
    # le așez pe traseul neted de sub dispersor (cel al fâșiei), cu racord pe ultimii 5 cm.
    first = np.argmax(weld >= 0)
    smooth_path = cut(outline(atlas, True), SEAM_Z+SEAM_GAP/2, None)*[1, side]
    length = np.r_[0, np.cumsum(np.linalg.norm(np.diff(smooth_path, axis=0), axis=1))]
    target = tops[first, [0, 2]]
    reach_s = length[np.argmin(np.linalg.norm(smooth_path-target, axis=1))]
    s_cols = np.linspace(0, reach_s, first+1)[:-1]
    free = np.column_stack([np.interp(s_cols, length, smooth_path[:, k]) for k in (0, 1)])
    blend = np.clip((s_cols-(reach_s-BLEND))/BLEND, 0, 1)[:, None]
    blend = blend*blend*(3-2*blend)
    free = free*(1-blend)+tops[:first][:, [0, 2]]*blend
    free_top = ceiling(atlas, free*[1, side], np.tile([-1., 0], (first, 1)), True)
    free_top = np.minimum(free_top, np.interp(s_cols, [0, reach_s], [free_top[0], tops[first, 1]]) +
                          .0005*(1-blend[:, 0]))
    tops[:first] = np.column_stack([free[:, 0], free_top, free[:, 1]])
    plan, top = tops[:, [0, 2]], tops[:, 1]
    tangent = np.gradient(plan, axis=0)
    tangent /= np.linalg.norm(tangent, axis=1)[:, None]
    out = np.column_stack([-tangent[:, 1], tangent[:, 0]])
    out *= np.sign((out*(plan-CENTER*[1, side])).sum(1))[:, None]
    out = np.convolve(np.pad(out[:, 0], 4, mode='edge'), np.ones(9)/9, 'valid')[:, None]*[1, 0] + \
        np.convolve(np.pad(out[:, 1], 4, mode='edge'), np.ones(9)/9, 'valid')[:, None]*[0, 1]
    out /= np.linalg.norm(out, axis=1)[:, None]
    rings = []
    for (x, z), w, h, nrm in zip(plan, out, top, surface):
        t = np.array([x, h, z])
        nrm = nrm/np.linalg.norm(nrm)
        d = np.array([0, -1, 0])-nrm*(-nrm[1])
        d = d/np.linalg.norm(d) if np.linalg.norm(d) > .5 and d[1] < -.7 else np.array([0, -1., 0])
        o = t+d*(h-base-RADIUS)/(-d[1])
        inward = -np.array([w[0], 0, w[1]])
        c = o+inward*RADIUS
        arc = [c+RADIUS*(np.cos(a)*-inward+np.sin(a)*np.array([0, -1, 0])) for a in np.radians(np.linspace(0, 90, 6))]
        b = arc[-1]+inward*(THICK-RADIUS)
        rings.append([t]+arc+[b, b+np.array([0, RADIUS+.004, 0])])
    rings = np.array(rings)
    m = rings.shape[1]
    verts = rings.reshape(-1, 3)
    faces = []
    for k in range(len(rings)-1):
        for j in range(m-1):
            a, b, c, d = k*m+j, k*m+j+1, (k+1)*m+j, (k+1)*m+j+1
            faces += [(a, b, c), (b, d, c)]
    # Fața exterioară trebuie să privească în afară.
    a0, b0, c0 = verts[list(faces[0])]
    if np.cross(b0-a0, c0-a0)@np.r_[out[0, 0], 0, out[0, 1]] < 0:
        faces = [face[::-1] for face in faces]

    def oriented(face, direction):
        a0, b0, c0 = verts[list(face)]
        return face if np.cross(b0-a0, c0-a0)@direction >= 0 else face[::-1]
    forward = -np.r_[tangent[0, 0], 0, tangent[0, 1]]
    faces += [oriented((0, j+1, j), forward) for j in range(1, m-1)]   # capacul de la rost
    # Racordul cu buza pasajului: bandă între ultima coloană (fața exterioară și raza)
    # și marginea buzei, care coboară din același vârf. Vârfurile buzei rămân cele V16.
    last = (len(rings)-1)*m
    column = [last+j for j in range(m-2)]
    edge = list(range(len(verts), len(verts)+len(arch)-1))
    verts = np.vstack([verts, arch[1:]])
    a, b = 0, 0
    lane_a, lane_b = column, [column[0]]+edge
    while a < len(lane_a)-1 or b < len(lane_b)-1:
        ya = verts[lane_a[a+1], 1] if a < len(lane_a)-1 else -np.inf
        yb = verts[lane_b[b+1], 1] if b < len(lane_b)-1 else -np.inf
        if ya >= yb:
            face = (lane_a[a], lane_a[a+1], lane_b[b])
            a += 1
        else:
            face = (lane_a[a], lane_b[b+1], lane_b[b])
            b += 1
        faces.append(oriented(face, np.r_[out[-1, 0], 0, out[-1, 1]]))
    faces = np.array(faces)
    faces = faces[np.linalg.norm(np.cross(verts[faces[:, 1]]-verts[faces[:, 0]],
                                          verts[faces[:, 2]]-verts[faces[:, 0]]), axis=1) > 1e-12]
    n = normals(verts, faces)
    welded = np.full(len(verts), -1)
    welded[np.arange(len(rings))*m] = weld
    welded[len(rings)*m:] = arch_index[1:]
    # Rândul de sus: normalele aripii (sau interpolate între ele), ca umbrirea să continue.
    # Doar pe vârfurile sudate; pe coloanele libere normala vine din geometrie.
    n[np.arange(len(rings))[weld >= 0]*m] = surface[weld >= 0]
    arch_unit = normal_v16[arch_index[1:]]/np.linalg.norm(normal_v16[arch_index[1:]], axis=1)[:, None]
    n[len(rings)*m:] = arch_unit
    return verts, faces, n, welded, dict(edge=rings[:, 1], out=out)


def skirt_floor(atlas, i):
    """Cerința pentru marginea de jos sub prelungirea aripii (bara 150 și garnitura 146)."""
    side = 1 if i == FENDER else -1
    points, _ = rim(atlas, i)
    plan = points[:, [0, 2]]*[1, side]
    tangent = np.gradient(plan, axis=0)
    tangent /= np.linalg.norm(tangent, axis=1)[:, None]
    out = np.column_stack([-tangent[:, 1], tangent[:, 0]])
    out *= np.sign((out*(plan-CENTER)).sum(1))[:, None]
    keep = plan[:, 0] <= STOP_X
    # Plus traseul neted de sub semnalizare, pe care stau coloanele din față (garnitura 146).
    free = cut(outline(atlas, True), SEAM_Z+SEAM_GAP/2, None)[:30]
    return np.r_[floor(atlas, plan[keep], out[keep], np.zeros(keep.sum())),
                 floor(atlas, free, np.tile([-1., 0], (len(free), 1)), np.zeros(len(free)))]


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
    for v, f, _ in parts:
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


def fender(atlas, rows, studio, registry, i, base):
    """Prelungește aripa i: aceeași primitivă vopsită, sudată pe marginea V16."""
    paint = atlas.parts(i)[0]
    assert paint['material'] == PAINT
    v, f = atlas.mesh(paint)
    n, c = atlas.read(paint['attributes']['NORMAL']), colors(atlas, paint)
    sv, sf, sn, welded, info = skirt(atlas, i, base)
    new = welded < 0
    # Indicii noi: vârfurile sudate folosesc vârfurile V16, celelalte se adaugă la sfârșit.
    index = np.where(new, len(v)+np.cumsum(new)-1, welded)
    near = np.argmin(((sv[new][:, None, :]-v[None, :, :].astype(float))**2).sum(2), axis=1)
    paint['attributes'] = dict(POSITION=atlas.append(np.vstack([v, sv[new]])),
                               NORMAL=atlas.append(np.vstack([n, sn[new]])),
                               COLOR_0=append_colors(atlas, np.vstack([c, c[near]])))
    paint['indices'] = atlas.append(np.vstack([f, index[sf]]).ravel(), True)
    name = atlas.g['nodes'][i]['name']
    # Blender: prelungirea, cu vârfurile de sus duplicate și normalele aripii, unită apoi cu aripa.
    rgba = np.zeros((len(sv), 4))
    rgba[new] = c[near]/255
    rgba[~new] = c[welded[~new]]/255
    studio[name] = [(sv.tolist(), sf.tolist(), sn.tolist(), rgba.tolist())]
    vs = np.vstack([atlas.mesh(p)[0] for p in atlas.parts(i)]).astype(float)
    size = np.ptp(vs, axis=0)[[0, 2, 1]]*1000
    row = next(r for r in rows if int(r[0]) == i)
    count = int(row[11])+len(sf)
    label = 'Aripă față V16 prelungită sub semnalizare până la rostul barei, cu margine rotunjită'
    row[5:12] = [label, row[6], 'Margine estimată', *size.round(2), count]
    row[13], row[-1] = SOURCE, 'V17'
    registry[name]['faces'] += len(sf)
    atlas.data['geo9'][name][0] = [*size.round(2), label, 17, name]
    return info


def clip_seal(atlas, rows, studio, registry, i):
    """Taie garnitura inferioară a farului la rost: în V16 continua sub semnalizare până la
    |Z| 711 mm, unde pe mașină este aripa. Secțiunea se închide cu un capac."""
    (part,) = atlas.parts(i)
    v, f = atlas.mesh(part)
    v = v.astype(float)
    n = atlas.read(part['attributes']['NORMAL']).astype(float)
    c = colors(atlas, part).astype(float)
    limit = SEAM_Z-SEAM_GAP/2
    d = abs(v[:, 2])-limit          # negativ: rămâne
    verts, norms, cols, faces, cap = list(v), list(n), list(c), [], []

    def point(a, b):
        t = d[a]/(d[a]-d[b])
        verts.append(v[a]+t*(v[b]-v[a]))
        norms.append(n[a]+t*(n[b]-n[a]))
        cols.append(c[a]+t*(c[b]-c[a]))
        cap.append(len(verts)-1)
        return len(verts)-1
    for tri in f:
        inside = [k for k in tri if d[k] < 0]
        if len(inside) == 3:
            faces.append(tri)
        elif len(inside):
            # Poligonul păstrat, în ordinea triunghiului, triangulat în evantai.
            poly = []
            for a, b in zip(tri, np.roll(tri, -1)):
                if d[a] < 0:
                    poly.append(a)
                if (d[a] < 0) != (d[b] < 0):
                    poly.append(point(a, b))
            faces += [(poly[0], poly[k], poly[k+1]) for k in range(1, len(poly)-1)]
    verts, norms, cols = np.array(verts), np.array(norms), np.array(cols)
    # Capac: punctele secțiunii, ordonate în jurul centrului, în planul X–Y.
    ring = np.unique(cap)
    ring = ring[np.unique(verts[ring].round(7), axis=0, return_index=True)[1]]
    centre = verts[ring].mean(0)
    ring = ring[np.argsort(np.arctan2(verts[ring, 1]-centre[1], verts[ring, 0]-centre[0]))]
    side = np.sign(centre[2])
    base = len(verts)
    verts = np.vstack([verts, verts[ring], centre])
    norms = np.vstack([norms, np.tile([0, 0, side], (len(ring)+1, 1))])
    cols = np.vstack([cols, cols[ring], cols[ring].mean(0)])
    for k in range(len(ring)):
        face = (base+len(ring), base+k, base+(k+1) % len(ring))
        a0, b0, c0 = verts[list(face)]
        faces.append(face if np.cross(b0-a0, c0-a0)[2]*side > 0 else face[::-1])
    faces = np.array(faces)
    used, faces = np.unique(faces, return_inverse=True)
    faces = faces.reshape(-1, 3)
    verts, norms, cols = verts[used], norms[used], cols[used]
    norms /= np.linalg.norm(norms, axis=1)[:, None]
    part['attributes'] = dict(POSITION=atlas.append(verts), NORMAL=atlas.append(norms),
                              COLOR_0=append_colors(atlas, cols.round()))
    part['indices'] = atlas.append(faces.ravel(), True)
    name = atlas.g['nodes'][i]['name']
    studio[name] = [(verts.tolist(), faces.tolist(), norms.tolist(), (cols/255).tolist())]
    size = np.ptp(verts, axis=0)[[0, 2, 1]]*1000
    row = next(r for r in rows if int(r[0]) == i)
    old = int(row[11])
    label = 'Garnitură inferioară far tăiată la capătul farului, sub semnalizare continuă aripa'
    row[5:12] = [label, row[6], row[7], *size.round(2), len(faces)]
    row[-1] = 'V17'
    group = name.split(' · ')[0]
    registry[group]['faces'] += len(faces)-old
    sub = int(name.split(' · ')[1][:2])
    atlas.data['geo9'][group][sub] = [*size.round(2), label, 17, group]


def seal(atlas, rows, studio, registry, base, edges):
    """Garnitura bară–aripă 146 (88/030:101), refăcută ca bandă de cauciuc în rostul dintre bară
    și marginea de jos a aripii, de la rostul farului până la pasaj. În V16 era o plăcuță de 2,5 mm
    în nuanța Sacco, ieșită cu circa 13 mm în afara aripii."""
    parts = []
    for info, side in zip(edges, (1, -1)):
        edge, out = info['edge'], info['out']
        path = edge[:, [0, 2]]-out*SEAL_BACK
        under = bar_height(atlas, (path-out*SEAL_DEPTH/2)*[1, side])
        # Sub flanșele interioare ale aripii V16 (Y 545 mm sub colțul semnalizării) coboară local.
        wing = triangles(atlas, (FENDER if side > 0 else MIRROR[FENDER],))
        wing = wing[(wing[:, :, 1].min(1) < base) & (wing[:, :, 0].min(1) < -1.74)]
        low = wing.reshape(-1, 3)
        low = low[(low[:, 1] > .53) & (low[:, 1] < base)]
        heights = rays(wing)
        top = []
        for p, w in zip(path, out):
            y = np.concatenate([heights(q) for q in (p, p-w*SEAL_DEPTH/2, p-w*SEAL_DEPTH)])
            # Și vârfurile flanșelor subțiri, la cel mult 6 mm de amprenta garniturii.
            near = np.linalg.norm(low[:, [0, 2]]-(p-w*SEAL_DEPTH/2), axis=1) < .006
            y = np.r_[y[(y > .53) & (y < base)], low[near, 1]]
            top.append(min(base, y.min() if len(y) else base)-.0003)
        top = np.array(top)
        bottom = np.minimum(np.nan_to_num(under, nan=base-.006)+.0005, top-.001)
        rings = []
        for (x, z), w, h, lo in zip(path, out, top, bottom):
            prof = [(0, lo), (0, h), (-SEAL_DEPTH, h), (-SEAL_DEPTH, lo)]
            rings.append([(x+w[0]*a, y, z+w[1]*a) for a, y in prof])
        rings = np.array(rings)
        verts, faces = [], []
        m = 4
        for j in range(m):
            b0 = len(verts)
            verts.extend(np.column_stack([rings[:, j], rings[:, (j+1) % m]]).reshape(-1, 3))
            for k in range(len(rings)-1):
                a, b, c, d = b0+2*k, b0+2*k+1, b0+2*k+2, b0+2*k+3
                faces += [(a, c, b), (b, c, d)]
        for k, flip in ((0, True), (-1, False)):
            b0 = len(verts)
            verts.extend(rings[k])
            faces += [(b0, b0+2, b0+1), (b0, b0+3, b0+2)] if flip else [(b0, b0+1, b0+2), (b0, b0+2, b0+3)]
        verts, faces = np.array(verts), np.array(faces)
        a, b, c = verts[faces].transpose(1, 0, 2)
        if np.einsum('ij,ij->i', a, np.cross(b, c)).sum() < 0:
            faces = faces[:, ::-1]
        parts.append((verts, faces, None))
    verts, n, faces = merge(parts)
    (part,) = atlas.parts(146)
    assert part['material'] == 22
    part['material'] = RUBBER
    part['attributes'] = dict(POSITION=atlas.append(verts), NORMAL=atlas.append(n))
    part['indices'] = atlas.append(faces.ravel(), True)
    v, f = atlas.mesh(part)
    name = atlas.g['nodes'][146]['name']
    studio[name] = [(v.tolist(), f.tolist(), atlas.read(part['attributes']['NORMAL']).tolist())]
    size = np.ptp(v.astype(float), axis=0)[[0, 2, 1]]*1000
    label = 'Bandă de cauciuc în rostul dintre bară și aripă, retrasă 2 mm, de la far până la pasaj'
    row = next(r for r in rows if int(r[0]) == 146)
    old = int(row[11])
    row[5:12] = [label, 'EPC 88/030 și fotografia proprietarului • traseu din aripa prelungită',
                 'Formă estimată', *size.round(2), len(f)]
    row[13], row[-1] = SOURCE, 'V17'
    atlas.data['geo9']['Bară față'][1] = [*size.round(2), label, 17, 'Bară față']


def update(atlas, rows, studio, registry):
    clear(atlas, rows, studio, registry)
    # Toate cotele se calculează pe geometria V16, înainte de a modifica aripile.
    strip = build(atlas)
    base = max(BOTTOM, strip['raw'].max(), skirt_floor(atlas, 77).max(), skirt_floor(atlas, 76).max())
    trim = finish(strip, base, False)
    edges = [fender(atlas, rows, studio, registry, i, base) for i in (77, 76)]
    seal(atlas, rows, studio, registry, base, edges)
    for i in (649, 633):
        clip_seal(atlas, rows, studio, registry, i)
    verts, n, faces = merge(trim[0])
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
