"""Jantele de oțel 6J×15 H2 ET 49 (720, 725, 730, 735 și roata de rezervă 1014): profilul real, 18 găuri de ventilație și cele cinci scaune de șurub.

Fotografiile jantei A 124 400 06 02, ștanțată „6Jx15H2” și „ET 49”, de pe un 190 E din 1989 (Classic Mercedes Parts 54225, vederile 0, 2, 4, 5, 6 și 7).
Profilul din spate, vederea 5, cu scara luată din diametrul marginii: canalul central este mai aproape de fața din afară și are 21 mm adâncime, iar gaura
supapei este în peretele lui. Găurile: Ø 32 mm pe un cerc de 288 mm, din vederea 6, cu scara luată din centrarea de 66,6 mm.
După normă, scaunul talonului este la Ø 380,2 mm, iar flanșa J are circa 17,3 mm, deci marginea ajunge la Ø 414,8 mm. Până acum avea 404 mm.
Forma discului în secțiune este estimată: nu am o fotografie a jantei tăiate.
"""
import numpy as np
from manifold3d import CrossSection, Manifold

SHEET, PLATE = 2.8, 4.                                        # mm, estimate
# (distanța de la marginea din afară, raza), pe mijlocul tablei
BARREL = [(1.5, 205.4), (3.6, 206), (6.2, 204.4), (8.3, 200.5), (9.4, 195), (11.4, 190.2), (14.5, 188.7), (25, 188), (27.5, 189), (30, 187), (33, 178), (36.5, 168.5),
          (40.5, 165.6), (74, 165.6), (78, 168.5), (82, 178), (86, 183.4), (92, 184.6), (134, 185.4), (142, 189), (147, 188), (157, 188.7), (160.1, 190.2), (162.1, 195),
          (163.2, 200.5), (165.3, 204.4), (167.9, 206), (170, 205.4)]
DISC = [(34.5, 35), (34.5, 72), (31.5, 80), (22, 92), (17.5, 103), (16.5, 115), (19, 127), (31, 146), (43.5, 158), (52, 161.7), (57, 162.2), (72, 162.2)]
HOLES, HOLE_R, BOLT_R, BOLT = 18, 144., 56., 7.6
WHEELS = {720: (-1456, -1, 806.5, 721, 722, 723), 725: (-1456, 1, 806.5, 726, 727, 728), 730: (1208.8, -1, 795.5, 731, 732, 733), 735: (1208.9, 1, 795.5, 736, 737, 738)}
TYRES = {13: 720, 14: 725, 15: 730, 16: 735}
SPARE = (1770., 445.5, -125.)


def sheet(line, t, n=8):
    """Tablă de grosime `t` în jurul unei linii."""
    disc = CrossSection.circle(t/2, n)
    parts = [CrossSection.batch_hull([disc.translate(tuple(map(float, a))), disc.translate(tuple(map(float, b)))]) for a, b in zip(line[:-1], line[1:])]
    return CrossSection.batch_boolean(parts, __import__('manifold3d').OpType.Add).simplify(.05)


def smooth(line, k=1):
    """Colțurile rotunjite prin tăiere, ca la o tablă rulată."""
    q = np.asarray(line, float)
    for _ in range(k):
        a, b = q[:-1], q[1:]
        q = np.vstack([q[:1], np.stack([a*.8+b*.2, a*.2+b*.8], 1).reshape(-1, 2)[1:-1], q[-1:]])
    return q


def rod(r, angle, radius, w0, w1, n=28):
    a = np.radians(angle)
    return Manifold.cylinder(w1-w0, radius, radius, n).translate((r*np.cos(a), r*np.sin(a), w0))


def rim(bolts, valve):
    """Janta în reperul ei: axa Z, cota crește de la marginea din afară spre mașină. Unghiurile sunt în grade."""
    flip = lambda s: s.transform(((0, 1, 0), (1, 0, 0)))      # (w, r) → (r, w); revoluția ridică ordonata pe Z
    spin = lambda s: Manifold.revolve(flip(s), 108)
    barrel, disc = spin(sheet(smooth(BARREL), SHEET)), spin(sheet(smooth(DISC), PLATE))
    for b in bolts:                                           # scaunele șuruburilor, ridicate spre afară
        disc += rod(BOLT_R, b, 12.5, 29.7, 35)
    disc -= rod(0, 0, 33.3, 0, 60, 96)                        # centrarea de 66,6 mm
    for b in bolts:
        disc -= rod(BOLT_R, b, BOLT, 20, 50)
        disc -= rod(BOLT_R-1, b+36, 3.6, 20, 50, 20)          # găurile mici dintre șuruburi
    for k in range(HOLES):
        disc -= rod(HOLE_R, valve+10+20*k, 16, 0, 60)
    barrel -= rod(169, valve, 5.2, 28, 48, 24)
    return barrel+disc


def place(m, fn):
    """Aplică o așezare punctelor; dacă ea oglindește, întoarce și fețele."""
    probe = np.array([fn(np.array([q], float))[0] for q in np.vstack([np.zeros(3), np.eye(3)])])
    M = np.c_[(probe[1:]-probe[0]).T, probe[0]]
    return m.transform(M)


def cloud(atlas, i):
    return np.vstack([atlas.data_of(p)[0] for p in atlas.parts(i)])


def parts():
    return {}


def angles(atlas, i, c):
    _, _, _, bolts, valve, _ = WHEELS[i]
    q = cloud(atlas, bolts)
    a = np.degrees(np.arctan2(q[:, 1]-305, q[:, 0]-c)) % 72
    phase = np.degrees(np.angle(np.exp(1j*np.radians(a*5)).mean()))/5
    v = cloud(atlas, valve).mean(0)
    return [phase+72*k for k in range(5)], np.degrees(np.arctan2(v[1]-305, v[0]-c))


def push(v, axis, centre, fn):
    """Mută punctele pe rază în jurul unei axe a mașinii."""
    a, b = [k for k in range(3) if k != axis]
    d = v[:, [a, b]]-centre
    r = np.hypot(*d.T)
    out = v.copy()
    out[:, [a, b]] = centre+d*(fn(r)/np.maximum(r, 1e-6))[:, None]
    return out


def bead(r):
    """Talonul anvelopei coboară pe scaunul de la raza de 190,1 mm."""
    return np.where(r < 206, np.interp(r, [199, 206], [190.4, 206]), r)


def spare(r):
    """Anvelopa de rezervă are flancul dintr-o singură bucată, deci se oprește la buza jantei."""
    return np.where(r < 212, 206.9, r)


def patch(atlas):
    from traversa import prim
    for i, (c, side, lip, _, _, weight) in WHEELS.items():
        body = place(rim(*angles(atlas, i, c)), lambda q: np.c_[c+q[:, 0], 305+q[:, 1], side*(lip-q[:, 2])])
        mesh = atlas.g['meshes'][atlas.g['nodes'][i]['mesh']]
        mesh['primitives'] = [prim(atlas, atlas.parts(i)[0]['material'], [body])]
        lists = atlas.parts(weight)
        for k, p in enumerate(lists):
            v = atlas.data_of(p)[0]
            lists[k] = atlas.place(p, push(v, 2, np.array([c, 305.]), lambda r: r+4.6))
    x, y, z = SPARE
    body = place(rim([-90+72*k for k in range(5)], -90), lambda q: np.c_[x+q[:, 0], y-q[:, 2], z+q[:, 1]])
    mesh = atlas.g['meshes'][atlas.g['nodes'][1014]['mesh']]
    mesh['primitives'] = [prim(atlas, atlas.parts(1014)[0]['material'], [body])]
    for i, axis, centre in [(t, 2, np.array([WHEELS[w][0], 305.])) for t, w in TYRES.items()]+[(1013, 1, np.array([x, z]))]:
        lists = atlas.parts(i)
        for k, p in enumerate(lists):
            lists[k] = atlas.place(p, push(atlas.data_of(p)[0], axis, centre, spare if i == 1013 else bead))
    lists = atlas.parts(1015)                                 # șurubul roții de rezervă apasă acum pe disc
    for k, p in enumerate(lists):
        lists[k] = atlas.place(p, atlas.data_of(p)[0]-[0, 20.5, 0])
