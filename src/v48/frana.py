"""Frâna de mână, de la manetă la saboți: cablul din față, pârghia egalizatoare, cele două cabluri și mecanismul din tamburi.

Surse: EPC 42/130 și 42/045; fotografiile W201 42834 (pârghia, șapte unghiuri) și 42884 (cablul din față), classicmercedesparts.co.uk; setul complet W201 și
montajul arcului pe mașină, rpm-depot.de; fotografiile de dedesubt ale unui 190 E 2.5-16 Evolution I, din care sunt citite pozițiile pârghiei, arcului și
ferulelor (±20 mm). Încuietoarea stă jos, spre față, unde EPC arată decupajul cablului în scut; rola de reglaj este diametral opusă."""
from conducte import CABLE
from kit import *
from forms import mesh

points_hull = hull


def hull(items):
    return Manifold.batch_hull(items) if isinstance(items[0], Manifold) else points_hull(np.asarray(items, float).reshape(-1, 3))


C = A(1209, 305, 0)
PINHOLE = A(1166, 256, 0)                                   # gaura cablului din suportul roții
R_PIN = np.hypot(*(PINHOLE-C)[:2])
TPIN = 7.                                                   # bolțul cablului față de mijlocul încuietorii
LOCK = np.degrees(np.arctan2(*(PINHOLE-C)[[1, 0]]))-np.degrees(TPIN/R_PIN)
STAR = LOCK+180
WEB = 725.                                                  # planul inimii sabotului


def pol(q, r, z):
    q = np.radians(q)
    return C+[r*np.cos(q), r*np.sin(q), z]


def sector(r0, r1, a, b, z0, z1, n=90):
    """Sector de inel între unghiurile a și b, cu fețele la z0 și z1."""
    t = np.radians(np.linspace(a, b, n))
    c = CrossSection([np.vstack([np.c_[r1*np.cos(t), r1*np.sin(t)], np.c_[r0*np.cos(t), r0*np.sin(t)][::-1]])])
    return c.extrude(z1-z0).translate([C[0], C[1], z0])


def local(q, r):
    """Reper în tambur: t în lungul cercului, n spre exterior, w spre exteriorul mașinii."""
    a = np.radians(q)
    n, t, o = A(np.cos(a), np.sin(a), 0), A(-np.sin(a), np.cos(a), 0), pol(q, r, WEB)
    return lambda x, y, z: o+t*x+n*y+A(0, 0, z), t, n


def place(s, q, r):
    """Corp desenat în (t, w), cu grosimea pe n."""
    f, t, n = local(q, r)
    o = f(0, 0, 0)
    m = np.c_[t, [0, 0, 1], n, o]
    s = s.transform(m)
    return s if np.linalg.det(m[:, :3]) > 0 else Manifold(s.to_mesh())


def shoes():
    steel, lining, holes = [], [], []
    for g in (1, -1):
        a = lambda d: LOCK+g*d if g > 0 else LOCK-d          # d: grade de la încuietoare spre rolă
        lo, hi = 25., 162.
        span = lambda d0, d1: (min(a(d0), a(d1)), max(a(d0), a(d1)))
        web = sector(59, 76, *span(lo+3, hi-3), WEB-1.5, WEB+1.5)
        web += sector(61, 73, *span(lo-1, hi+2), WEB-1.5, WEB+1.5)
        table = sector(75, 77.4, *span(lo, hi), WEB-10, WEB+10)
        table -= sector(70, 80, *span(lo-2, lo+7), WEB+6.5, WEB+12)+sector(70, 80, *span(lo-2, lo+7), WEB-12, WEB-6.5)
        table -= sector(70, 80, *span(hi-7, hi+2), WEB+6.5, WEB+12)+sector(70, 80, *span(hi-7, hi+2), WEB-12, WEB-6.5)
        cut = lambda d, r, w: hull([cylinder(pol(a(d-w), r, WEB-4), pol(a(d-w), r, WEB+4), 2.6, n=16), cylinder(pol(a(d+w), r, WEB-4), pol(a(d+w), r, WEB+4), 2.6, n=16)])
        web -= union([cut(36, 64, 2), cut(144, 64, 2), cut(90, 66, 3)])
        for d0, d1, w in ((37, 43, 2.6), (30, 31.5, 2), (144, 150, 2.6), (155, 156.5, 2)):       # ferestrele din capetele tălpii
            table -= sector(70, 80, *span(d0, d1), WEB+2.6, WEB+2.6+w)
        steel += [web, table]
        lining.append(sector(77.4, 81.7, *span(47, 140), WEB-10, WEB+10))
    return {608: {BLK: steel, 9: lining}}


def star():
    """Rola de reglaj (47) și manșonul ei (50)."""
    f, t, n = local(STAR, 68)
    turn = lambda prof: turned(prof, f(0, 0, 0), t, 40)
    body = turn([(-20, 6), (-20, 8.2), (-6, 8.2), (-5, 9.5), (-5, 0), (-6, 0)][:4]+[(-5, 0), (-20, 0)])
    body += turn([(-5, 0), (-5, 12), (-3.5, 12.8), (0, 12.8), (3, 9.5), (3, 0)])
    for q in np.arange(16)*2*np.pi/16:                       # dinții conici
        d = n*np.cos(q)+A(0, 0, 1)*np.sin(q)
        body -= hull([cylinder(f(-6, 0, 0)+d*14.6, f(4, 0, 0)+d*11.4, 1.5, n=10)])
    bolt_ = turn([(3, 0), (3, 5.2), (16, 5.2), (17, 4.2), (17, 0)])
    sleeve = turn([(8, 5.6), (8, 8.2), (20, 8.2), (20, 0), (17.6, 0), (17.6, 5.6)])
    slot_ = lambda x0, x1: hull([f(x, y, z) for x in (x0, x1) for y in (-14, 14) for z in (-1.8, 1.8)])
    return {1381: {182: [body-slot_(-24, -14.5)], 18: [bolt_], 183: [sleeve-slot_(18.2, 24)]}}


def lock():
    """Încuietoarea de expansiune 56: două plăci cu pliu comun, pârghia dintre ele, nitul și bolțul cablului 59."""
    out = [(-31, 0), (-30, 5), (-26, 8), (-16, 8), (-6, 10.6), (4, 11.4), (13, 9), (24, 7), (31, 7.5), (31, 3), (27, 2), (27, -2), (31, -3), (31, -7.5), (22, -8), (13, -9), (1, -9), (-26, -8), (-30, -5)]
    plate = shape(out, 1.5)
    outer = [place(plate.extrude(2).translate([0, 0, k]), LOCK, 64.8) for k in (4.5, -6.5)]
    fold = place(shape([(-13, -10.5), (-2, -10.5), (-2, -8.5), (-13, -8.5)]).extrude(13).translate([0, 0, -6.5]), LOCK, 64.8)
    inner = shape([(-31, 4), (-27, 2), (-27, -2), (-31, -4), (-31, -7), (-24, -8), (-8, -6), (4, -15), (12, -14), (13, -6), (4, 1), (-14, 7), (-30, 7)], 1.5)-disc((TPIN, -9), 3.6, 20)
    lever = place(inner.extrude(3).translate([0, 0, -1.5]), LOCK, 64.8)
    f, t, n = local(LOCK, 64.8)
    rivet = cylinder(f(-20, -8, 0), f(-20, 8, 0), 3.4, n=24)+cylinder(f(-20, -8.4, 0), f(-20, -6.4, 0), 5, n=24)+cylinder(f(-20, 6.4, 0), f(-20, 8.4, 0), 5, n=24)
    pin = cylinder(f(TPIN, -8, -9), f(TPIN, 8, -9), 3.4, n=24)
    return {1382: {18: [*outer, fold, lever], 182: [rivet, pin]}}


def hooked(a, b, z, coils, r, wire, turns):
    """Arc de tracțiune întins între două găuri: spire, tijă dreaptă și capete întoarse prin inimă."""
    a, b = A(*a), A(*b)
    d = unit(b-a)
    at_ = lambda s: a+d*s+A(0, 0, z)
    L = np.linalg.norm(b-a)
    s = [coil(at_(p), at_(q), r, wire, n, 10, 6) for p, q, n in zip(coils[::2], coils[1::2], turns)]
    stops = [0, *coils, L]
    for p, q in zip(stops[::2], stops[1::2]):
        s.append(pipe([at_(p), at_((p+q)/2), at_(q)], wire, n=8))
    for e in (0, L):
        s.append(pipe([at_(e), at_(e)-[0, 0, (z+WEB-WEB)/2+1.5], at_(e)-[0, 0, z+4]], wire, n=8))
    return s


def springs():
    # 44, peste încuietoare, cu două pachete de spire; 41, subțire, lângă rolă
    big = hooked(pol(LOCK-36, 64, WEB), pol(LOCK+36, 64, WEB), 4.4, (11, 24, 51.2, 64.2), 4.4, 1.1, (6, 6))
    thin = hooked(pol(STAR-36, 64, WEB), pol(STAR+36, 64, WEB), 4.2, (20, 55), 2.4, .7, (22,))
    return {1383: {182: big+thin}}


def holders():
    """Arcurile 38: spire strânse pe inimă, tija din mijloc trece prin sabot și se agață în scut."""
    s = []
    for q in (LOCK+90, LOCK-90):
        s.append(coil(pol(q, 66, WEB+2.6), pol(q, 66, WEB+10.5), 5.6, 1., 3.2, 24, 8))
        s.append(pipe([pol(q, 71.6, WEB+10.5), pol(q, 69, WEB+10.5), pol(q, 66, WEB+10.4)], 1., n=8))
        s.append(pipe([pol(q, 66, WEB+10.4), pol(q, 66, 712), pol(q, 66, 690.5)], 1., n=8))
        s.append(pipe([pol(q-3.4, 66, 691), pol(q, 66, 690.4), pol(q+3.4, 66, 691)], 1., n=8))
    return {1384: {182: s}}


# ---------------------------------------------------------------- pârghia egalizatoare, culcată deasupra cardanului
Y0 = 396.
PIV = A(552, 0, 20)                                         # nitul; puntea pornește de aici spre spate
EQ = A(601, 0, 20)                                          # bolțul egalizatorului
FORK = unit([-.44, 0, .9])                                  # spre capătul cablului din față


def flat(points, y0, y1, r=0):
    """Placă orizontală din puncte (x, z)."""
    c = shape([(x, -z) for x, z in points], r)
    return c.extrude(y1-y0).transform([[1, 0, 0, 0], [0, 0, 1, y0], [0, -1, 0, 0]])


def vert(p, r, y0, y1, n=24):
    return cylinder([p[0], y0, p[2]], [p[0], y1, p[2]], r, n=n)


def equalizer():
    side = np.cross([0, 1, 0], FORK)
    q = lambda a, b: tuple((PIV+FORK*a+side*b)[[0, 2]])       # a: de la nit spre furcă; b: lateral, spre spate
    g = 1 if (side[0] > 0) else -1
    w = lambda a, b: q(a, b*g)
    body, steel = [], []
    # cele două table ale pârghiei: lipite la mijloc, depărtate la furcă, cu cioc la celălalt capăt
    for s in (1, -1):
        lay = lambda y0, y1: (Y0+s*y0, Y0+s*y1) if s > 0 else (Y0+s*y1, Y0+s*y0)
        main = flat([w(18, 13), w(18, -13), w(-14, -14), w(-44, -9), w(-58, -4), w(-64, 4), w(-64, 12), w(-59, 16), w(-55, 14), w(-57, 9), w(-52, 6), w(-40, 13), w(-14, 15)], *lay(.1, 2.6), 1.5)
        fork = flat([w(27, 12), w(27, -12), w(79, -11), w(79, 11)], *lay(5.2, 7.7), 2)-vert(PIV+FORK*50, 4.2, Y0-20, Y0+20)
        joggle = hull([tuple(A(p[0], y, p[1])) for p, ys in ((w(17, 13), lay(.1, 2.6)), (w(17, -13), lay(.1, 2.6)), (w(28, 12), lay(5.2, 7.7)), (w(28, -12), lay(5.2, 7.7))) for y in ys])
        body += [main, fork, joggle]
        # puntea în U: o tablă sus, una jos, închise la capătul din spate
        x, z = PIV[0], PIV[2]
        near = flat([(x-13, z-10), (x-8, z-13), (x+14, z-13), (x+14, z+13), (x-8, z+13), (x-13, z+10)], *lay(2.8, 5.8), 3)
        far = flat([(x+22, z-13), (x+102, z-13), (x+102, z+13), (x+22, z+13)], *lay(6.2, 9.2), 1)
        far -= hull([vert(EQ-[7, 0, 0], 4.4, Y0-20, Y0+20), vert(EQ+[15, 0, 0], 4.4, Y0-20, Y0+20)])
        ramp = hull([A(a, y, z+b) for a, ys in ((x+13, lay(2.8, 5.8)), (x+23, lay(6.2, 9.2))) for y in ys for b in (-13, 13)])
        body += [near, far, ramp]
    body.append(rbox([PIV[0]+99, Y0-9.2, PIV[2]-13], [PIV[0]+102, Y0+9.2, PIV[2]+13], .6, 0))
    steel.append(vert(PIV, 5, Y0-8, Y0+7)+vert(PIV, 9, Y0-7.6, Y0-5.8, 36))
    # egalizatorul: placă cu două cârlige deschise spre față și urechiușa arcului
    x, z = EQ[0], EQ[2]
    eq = shape([(x-9, -(z-14)), (x+11, -(z-14)), (x+11, -(z+14)), (x-9, -(z+14))], 4)
    for g_ in (-1, 1):
        c = (x+3, -(z+g_*38))
        eq += CrossSection.batch_hull([disc((x+1, -(z+g_*10)), 9, 28), disc((x+6, -(z+g_*29)), 7, 28)])
        eq += disc(c, 13, 40)
        eq -= disc(c, 6.2, 28)+shape([(x-16, c[1]-5), (x+3, c[1]-5), (x+3, c[1]+5), (x-16, c[1]+5)])
    eq += shape([(x+8, -(z+20)), (x+20, -(z+20)), (x+20, -(z+27)), (x+8, -(z+27))], 1.5)-disc((x+16, -(z+23.5)), 1.8, 16)
    body.append(eq.extrude(3.6).transform([[1, 0, 0, 0], [0, 0, 1, Y0-1.8], [0, -1, 0, 0]]))
    steel.append(vert(EQ, 4, Y0-10.4, Y0+10.4)+vert(EQ, 6, Y0-11.6, Y0-9.4))
    steel.append(cylinder([x+12, Y0, z], [PIV[0]+128, Y0, z], 4, n=24)+nut(A(PIV[0]+128, Y0, z), A(PIV[0]+133.5, Y0, z), 13))
    p = PIV+FORK*50                                         # șurubul cu guler 35, prin ochiul cablului din față
    steel.append(vert(p, 4, Y0-9, Y0+10)+nut(A(p[0], Y0-14, p[2]), A(p[0], Y0-7.8, p[2]), 13))
    # arcul 38, de la egalizator la scoaba din spate
    a, b, c, d = A(x+16, Y0-1, z+23.5), A(660, 389, 51), A(775, 382, 62), A(818, 379, 68)
    steel += [coil(b, c, 7.6, 1, 26, 12, 7), pipe([a+[0, 4, 0], a, a+[2, -4, 0], b+[-8, 0, 0], b+[0, 0, -7.4]], 1, n=8), pipe([c+[0, 0, -7.4], c+[8, 0, 0], d+[-4, 0, 0], d+[4, 0, 0], d+[4, 5, 0]], 1, n=8)]
    return {665: {BLK: body, STEEL: steel}}


LEVERPIN = A(99, 438, 40.5)


def front():
    p = PIV+FORK*50
    e = A(p[0], Y0, p[2])
    line = [LEVERPIN+[26, -2, 0], (160, 425, 41.6), (190, 419, 42), (384, 412, 46), (440, 400, 58), e-[46, -.4, 0]]
    k = LEVERPIN
    fork_ = rbox(k-[8, 7, 7], k+[14, 7, 7], 2, 2)-rbox(k-[20, 12, 3.4], k+[9, 12, 3.4], .01, 0)
    d = unit(e-A(440, 400, 58))
    eye = cylinder(e-[0, 3, 0], e+[0, 3, 0], 9.5, n=36)+hull([cylinder(e-d*8-[0, 2.6, 0], e-d*8+[0, 2.6, 0], 7, n=28), cylinder(e-d*26, e-d*25, 4.6, n=20)])+cylinder(e-d*50, e-d*24, 4.6, n=24)
    eye -= cylinder(e-[0, 6, 0], e+[0, 6, 0], 4.3, n=24)
    c = A(152, 426.6, 41.6)
    grom = turned([(-9, 2.4), (-9, 8.6), (-7, 10.4), (-5, 8.6), (-3, 8.6), (-1, 10.4), (2, 8.6), (14, 5.4), (18, 5), (18, 2.4)], c, unit(A(-1, .16, 0)), 36)
    return {663: {237: [pipe(line, 2.6, n=14, step=6, radius=60)], STEEL: [fork_, cylinder(k-[0, 0, 9], k+[0, 0, 9], 4, n=24)+cylinder(k+[0, 0, 7], k+[0, 0, 9.5], 6, n=24), cylinder(k+[12, 0, 0], k+[30, -2.4, 0], 4.4, n=24), eye], 47: [grom]}}


WAYS = {666: (58, [(772, 381, 84), (822, 364, 88), (866, 336, 90), (974, 290, 126), (1048, 252, 143), (1100, 237, 168), (1140, 226, 236), (1158, 214, 366), (1156, 238, 500), (1161, 253, 575), (1166, 256, 612), (1166, 256, 640)]),
        667: (-18, [(772, 381, -46), (822, 368, -56), (880, 334, -68), (967, 290, -86), (1030, 256, -110), (1080, 238, -156), (1136, 228, -244), (1158, 214, -366), (1156, 238, -500), (1161, 253, -575), (1166, 256, -612), (1166, 256, -640)])}


def rear():
    out = {}
    for i, (hz, w) in WAYS.items():
        k = 1 if i == 666 else -1
        z = A(0, 0, k)
        h = A(EQ[0]+3+6, Y0, hz)                             # peretele din spate al cârligului trece prin buclă
        p, q = A(*w[0]), A(*w[1])
        d = unit(p-h)
        end = h+d*44
        loop = pipe(curve([end+[0, 1.8, 0], h+d*30+[0, 4.6, 0], h+d*2+[0, 4.6, 0], h+d*-3.6+[0, 0, 0], h+d*2-[0, 4.6, 0], h+d*30-[0, 4.6, 0], end-[0, 1.8, 0]], 1.5, 4), 1.5, n=10)
        sleeve = cylinder(h+d*41, h+d*58, 4.4, n=24)
        g = unit(q-p)
        core = pipe([h+d*56, (h+p)/2, p-g*2, p+g*6], 1.6, n=10, step=6, radius=30)
        metal = [loop, sleeve, cylinder(p-g*4, p+g*8, 3.4, n=20), cylinder(p+g*8, p+g*20, 4.6, n=20), cylinder(p+g*30, q+g*2, 7, n=28), cylinder(p+g*20, p+g*30, 5.2, n=24)]
        soft = [cylinder(p-g*12, p-g*2, 2.4, 4.4, 20)]
        clip_ = rbox([-8, -9, -1], [8, 9, 1], .5, 1)-rbox([-5.4, -5.4, -4], [5.4, 14, 4], .01, 0)+rbox([-8, -10.6, -1], [8, -9, 8], .5, 0)      # scoaba 50, în canalul ferulei
        u, v = unit(np.cross([0, 1, 0], g)), np.cross(g, unit(np.cross([0, 1, 0], g)))
        metal.append(clip_.transform(np.c_[u, v, g, p+g*25]))
        out[i] = {CABLE: [pipe(curve([q, *w[2:]], 6, 60), 5.4, n=18)], STEEL: [core, *metal], RUBBER: soft}
        # spre roată: urechea prinsă de suport cu un M8 (EPC 42/130, 41 și 44), miezul și furca bolțului 59
        e, eye = PINHOLE+z*647.3, A(1146, 277, 647.3*k)
        f = PINHOLE+z*(WEB-9)
        n = A(np.cos(np.radians(LOCK)), np.sin(np.radians(LOCK)), 0)
        t = A(-n[1], n[0], 0)
        box_ = lambda a, b, c0, c1, r: hull([f+t*x+n*y+z*c for x in (-a, a) for y in (-b, b) for c in (c0, c1)])
        fork_ = box_(5, 4.4, -16, 4.6, 1)-box_(9, 1.9, -9, 9, 1)-cylinder(f-n*12, f+n*12, 3.5, n=20)
        out[i][STEEL] += [cylinder(e-z*30, e-z*2, 7.6, n=24), Manifold.batch_hull([cylinder(e-z*2.8, e, 10.5, n=28), cylinder(eye-z*2.8, eye, 9, n=28)]), bolt(eye-z*2.8, -z, 13, 5.5, 24, 3.3, 8),
                          cylinder(e-z*3, e+z*34, 6.2, n=24), cylinder(e+z*33, e+z*36, 6.2, 4, 24), cylinder(e+z*34, f-z*14, 2, n=12), fork_]
        for m in (6,):
            a, g = A(*w[m]), unit(A(*w[m+1])-A(*w[m-1]))
            out[i][RUBBER].append(turned([(-6, 7), (-5, 12), (5, 12), (6, 7)], a, g, 28))
        out[i][RUBBER].append(turned([(-6, 6.4), (-6, 9), (-1.8, 12), (-1.8, 8.8), (1.8, 8.8), (1.8, 12), (4, 11), (5, 6.4)], PINHOLE+z*694.8, z, 32)-cylinder(C+z*640, C+z*693.4, 59.5, n=72))   # manșonul 47, în scut
    return out


RIGHT = {608: 602, 1381: 1367, 1382: 1368, 1383: 1369, 1384: 1370}


def parts():
    return {**shoes(), **star(), **lock(), **springs(), **holders(), **equalizer(), **front(), **rear()}


def before(atlas):
    pass


def patch(atlas):
    prim = lambda m, s: atlas.primitive(m, *mesh(s, 34))
    # urechea manetei coboară prin podea până la furca cablului (EPC 42/130, poziția 5)
    lobe = shape([(84, 474), (78, 464), (90, 440), (96, 430), (104, 430), (108, 440), (102, 470), (96, 476)], 3)-disc(LEVERPIN[:2], 4.1, 24)
    atlas.parts(660)[:] = [p for p in atlas.parts(660)]+[prim(2, lobe.extrude(5).translate([0, 0, 38]))]
    # decuparea din tunel pentru ureche
    from bloc import refine
    for i in (1191, 773, 771):
        for j, p in enumerate(list(atlas.parts(i))):
            v, n, f, color, uv = atlas.data_of(p)
            t = v[f]
            hit = lambda lo, hi: (lo[:, 0] < 114) & (hi[:, 0] > 82) & (lo[:, 2] < 50) & (hi[:, 2] > 31) & (hi[:, 1] > 425) & (lo[:, 1] < 475)
            if uv is None and hit(t.min(1), t.max(1)).any():
                p = refine(p, atlas, hit, longest=5.)
                v, n, f, color, uv = atlas.data_of(p)
                c = v[f].mean(1)
                hole = (c[:, 0] > 85) & (c[:, 0] < 110) & (c[:, 2] > 34) & (c[:, 2] < 47) & (c[:, 1] > 425) & (c[:, 1] < 475)
                atlas.parts(i)[j] = atlas.primitive(p['material'], v, n, f[~hole], color, uv)
    # scoabele sudate de tunel care țin ferulele și capătul arcului
    lugs = []
    for z0, z1 in ((60, 76), (-36, -20)):
        s = rbox([786, 374, z0], [824, 452, z1], 1.5, 1)-rbox([780, 376, z0+1.4], [822.6, 460, z1-1.4], .5, 1)
        lugs.append(s-hull([A(x, y, z) for x, y in ((770, 360), (770, 440), (806, 360)) for z in (z0-5, z1+5)]))
    atlas.parts(1191).append(prim(PVC, union(lugs)))
    # găurile ovale ale arcurilor 38 din scut (EPC 42/045, poziția 62)
    for i in (605, 611):
        p = atlas.parts(i)[0]
        v, n, f, color, uv = atlas.data_of(p)
        u, back = np.unique(v.round(3), axis=0, return_inverse=True)
        g = back.ravel()[f]
        g = g[(g[:, 0] != g[:, 1]) & (g[:, 1] != g[:, 2]) & (g[:, 0] != g[:, 2])]
        plate = Manifold(Mesh(u.astype('f4'), g.astype('u4')))
        assert plate.volume() > 0, (i, plate.status())
        k = A(1, 1, np.sign(v[0, 2]))
        for q in (LOCK+90, LOCK-90):
            plate -= hull([cylinder(pol(q+w, 66, 680)*k, pol(q+w, 66, 712)*k, 3.2, n=16) for w in (-3, 3)])
        atlas.parts(i)[0] = prim(p['material'], plate)
