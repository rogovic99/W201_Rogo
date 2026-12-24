"""Portbagajul: brațul cu gât de lebădă (42840), arcul lui (42824), tamponul 14, încuietoarea (53933) și ochiul 38.

Planșele 75/015 și 75/030. Scara fotografiei vine din țeava de 22 mm a brațului (estimată). Partea stângă; dreapta este oglindirea.
"""
import numpy as np
from shop import *

CHROME = 124
SCALE, TURN = .5, -6.
PIVOT = np.array([1664., 936.])
MID = 543.


def car(points):
    """Pixeli din 42840_00 (1100 × 825), rotiți cu 180° și așezați pe capacul închis."""
    q = (np.atleast_2d(np.asarray(points, float))-[765, 558])*SCALE*[-1, 1]
    c, s = np.cos(np.radians(TURN)), np.sin(np.radians(TURN))
    return q@np.array([[c, s], [-s, c]])+PIVOT


def lid(x):
    return np.interp(x, [1620, 1680, 1740, 1800, 1860, 1920, 1980, 2040], [969.2, 959.4, 951, 945.1, 939.3, 933.5, 926.7, 917])


TUBE = [(765, 558), (800, 490), (835, 420), (848, 372), (843, 330), (816, 294), (775, 275), (735, 273), (690, 283), (622, 315), (560, 360), (510, 420), (472, 488), (450, 528)]


def arm():
    black, steel = [], []
    path = car(TUBE)
    black.append(rod([[*p, MID] for p in path], 11, 26, 26, 4))
    sleeve = cylinder([*PIVOT, MID-17], [*PIVOT, MID+17], 13.5, n=40)-cylinder([*PIVOT, MID-20], [*PIVOT, MID+20], 6, n=24)
    black.append(sleeve)
    # Jgheabul de pe capac: talpă cu fante lipită de capac, două margini care se îngustează spre coadă și clema.
    lo = np.array([1812., 1838., 1862., 1978.])
    top = lid(lo)-10
    top[0] -= 17; top[1] -= 4
    drop = np.array([27, 24, 17, 12.])
    outline = [*zip(lo, top), *zip(lo[::-1], (top-drop)[::-1])]
    side = shape(outline, 0)
    body = up(side, MID-20, MID+20)-up(shape([*zip(lo-[3, 0, 0, -9], top-2.4), *zip((lo-[3, 0, 0, -9])[::-1], (top-60)[::-1])]), MID-17.8, MID+17.8)
    slots = [flat(bar((x-a, MID), (x+a, MID), 5), 880, 960) for x, a in ((1880, 6), (1906, 5), (1962, 6))]
    slots.append(flat(shape([(1929, MID-6), (1945, MID-6), (1945, MID+6), (1929, MID+6)], 1), 880, 960))
    body -= union(slots)
    black.append(body)
    y = lid(1936)-10
    steel.append(hull([[1931, y-3, v] for v in (MID-5, MID+5)]+[[1931, y-1, v] for v in (MID-5, MID+5)]+[[1941, y-8, v] for v in (MID-5, MID+5)]+[[1941, y-6, v] for v in (MID-5, MID+5)]))
    black.append(box([1926, y-14, MID+19], [1944, y-1, MID+23]))
    # Placa arcului: urcă de pe țeavă, are fereastră ovală și se îndoaie spre axa mașinii, cu două găuri.
    a, b, c = car([(846, 412), (905, 452), (985, 500)])
    along = (c-a)/np.linalg.norm(c-a); up_ = np.array([-along[1], along[0]])
    m = np.array([[along[0], 0, up_[0], a[0]], [along[1], 0, up_[1], a[1]], [0, 1, 0, MID]])
    plan = shape([(6, -15), (22, -13), (62, -15), (62, 15), (22, 13), (6, 15)], 2)-CrossSection.batch_hull([disc((25, 0), 6.5), disc((33, 0), 6.5)])
    plate = plan.extrude(3).transform(m)
    lip = lambda s: hull([(t, s*13+k, h) for t in (6, 58) for k in (-1.2, 1.2) for h in (0, 7 if t < 30 else 3)]).transform(m)
    tab = shape([(38, 1), (62, 1), (62, -27), (54, -34), (44, -27)], 3)-disc((54, -26), 3.2, 20)
    tab = tab.extrude(3).transform(np.array([[along[0], up_[0], 0, a[0]], [along[1], up_[1], 0, a[1]], [0, 0, 1, MID-16.5]]))
    black.append(union([plate, lip(1), lip(-1), tab]))
    hook = a+along*54+up_*-26
    # Bolț 20, piuliță 23, urechile de pe caroserie și șuruburile 26.
    steel += [bolt([*PIVOT, MID+23], [0, 0, 1], 17, 9, 48, 5.8, 11), nut([*PIVOT, MID-22.6], [*PIVOT, MID-30], 16, 0)]
    ears = []
    for s in (-1, 1):
        ear = joined([bar(PIVOT, (1604, 943), 14, 8), shape([(1591.5, 938), (1610, 938), (1610, 953), (1591.5, 950)], 1)])-disc(PIVOT, 6.2, 24)
        ears.append(up(ear, MID+min(s*19, s*22), MID+max(s*19, s*22)))
    ears.append(box([1591.5, 938, MID-22], [1594.5, 950, MID+22]))
    steel += [bolt([x, lid(x)-12.4, MID], [0, -1, 0], 10, 6, 6, 3, 8) for x in (1880, 1962)]
    return {BLACKST: black, YELLOW: steel, PAINT: [union(ears)]}, np.array([*hook, MID-15.])


def spring(hook):
    """Arc cu spire strânse și cârlige lungi, tras între placa brațului și o ureche de sub polița din spate."""
    x, y, z = hook
    wire, r, turns = 1.75, 19.2, 26
    z1, z0 = z-24, z-24-turns*3.62
    body = coil([x, y, z1], [x, y, z0], r, wire, turns, 20)
    e = 4*wire
    ends = []
    for za, s, tip in ((z1, 1, z), (z0, -1, z0-24)):
        ends.append(rod([[x+r, y, za], [x+r*.9, y-6, za+s*2], [x+3, y-10, za+s*20], [x, y-5, tip+s*5], [x, y+4, tip+s*5], [x, y+7, tip-s*4]], wire, 4, 14, 2))
    a = z0-24
    ear = shape([(-9, 939.6-y), (9, 939.6-y), (7, -2), (3, -6), (-3, -6), (-7, -2)], 2)-disc((0, 1), 3.4, 20)
    bracket = up(ear, a-5.6, a-3).translate([x, y, 0])+box([x-9, 936.6, a-22], [x+9, 939.2, a-3])
    return {BLACKST: [body, *ends], PAINT: [bracket]}


def buffer():
    """Tamponul cutat 14: burduf de cauciuc cu tijă de prindere."""
    x, z, y = 2085., 450., 886.
    ribs = []
    for k in range(5):
        ribs += [(y+2+k*5, 8.6), (y+4.4+k*5, 8.6), (y+5.4+k*5, 6.2), (y+6.4+k*5, 6.2)]
    body = turned([(y, 7), *ribs, (y+28, 8), (y+30.5, 6)], [x, 0, z], [0, 1, 0], 44)
    stem = turned([(y-15, 2.4), (y-10, 4.6), (y-8, 4.8), (y-6, 3.2), (y+1, 3.2)], [x, 0, z], [0, 1, 0], 24)
    return {BLACKRUB: [body, stem]}


def ends():
    """Plăcile de întărire dintre jgheab și tabla capacului, pe ambele părți."""
    out = []
    for s in (-1, 1):
        x = np.linspace(1846, 1986, 8)
        o = [*zip(x, lid(x)-9.6), *zip(x[::-1], lid(x[::-1])-7)]
        p = up(shape(o), s*MID-24, s*MID+24)
        for v in (1880, 1962):
            p -= cylinder([v, 900, s*MID], [v, 960, s*MID], 3.4, n=16)
        out += [p, *(nut([v, lid(v)-7.2, s*MID], [v, lid(v)-4.6, s*MID], 10, 3) for v in (1880, 1962))]
    return {PAINT: out}


TIP, TILT = np.array([2172.6, 814.]), -8.                  # butucul cheii din V44 (nodul 874) și înclinarea axei


def lock():
    """Încuietoarea: cilindru cromat, corp de plastic, două tălpi cu bucșe, gheară și arc. Se lucrează în plan (s pe axă, t în jos)."""
    c, s = np.cos(np.radians(TILT)), np.sin(np.radians(TILT))
    axis, down = np.array([c, s]), np.array([s, -c])
    at = lambda q, r: TIP-axis*q+down*r                    # q = distanța de la fața cheii spre interior
    P = lambda q, r, z: [*at(q, r), z]
    d = [*-axis, 0]
    o = [*TIP, 0]
    lathe = lambda prof, n=56: turned(prof, o, d, n)
    chrome = [lathe([(0, 10), (.7, 11), (16, 11)])-cylinder(P(-1, 0, 0), P(1.4, 0, 0), 8.4, n=40)+cylinder(P(.9, 0, 0), P(6, 0, 0), 8.3, n=40)
              -hull([P(q, r, z) for q in (-1, 5) for r in (-4.2, 4.2) for z in (-.9, .9)])]
    black = [lathe([(15, 11.8), (17, 11.8), (19, 14.4), (22, 16), (22.4, 16), (31, 16), (31.2, 15), (32.2, 15), (32.4, 16), (53, 16), (58, 19), (60, 20)])]
    # Limba de cuplare pentru închiderea centralizată.
    black.append(hull([P(q, r, z) for q, r in ((36, -15), (50, -15), (38, -22), (50, -24)) for z in (-4, 4)])-hull([P(q, r, z) for q, r in ((40, -17), (47, -17), (41, -20.6), (47, -22)) for z in (-9, 9)]))
    # Tălpile, în planul înclinat la 43° față de axă.
    k = np.radians(43)
    f, n = -axis*np.cos(k)+down*-np.sin(k)*-1, None
    f = -axis*np.cos(k)-down*np.sin(k); g = np.array([-f[1], f[0]])
    if g@down < 0: g = -g
    base = at(56, 2)
    m = np.array([[f[0], 0, g[0], base[0]], [f[1], 0, g[1], base[1]], [0, 1, 0, 0]])
    foot = shape([(-29, -41), (-29, -26), (-12, -26), (-12, 26), (-29, 26), (-29, 41), (-9, 43), (24, 40), (25, 35), (25, -35), (24, -40), (-9, -43)], 2)
    holes = [(-3, -34), (14, 33)]
    thick = foot.extrude(3).transform(m)+(foot-foot.offset(-2)).extrude(9).translate([0, 0, -9]).transform(m)
    ribs = union([box([u-1, v0, -8], [u+1, v1, 1]) for u in (8, -14) for v0, v1 in ((-41, -16), (16, 41))]+[box([-26, v-1, -8], [23, v+1, 1]) for v in (-24, 24)]).transform(m)
    boss = union([cylinder([u, v, -9], [u, v, 3.4], 7.4, n=28) for u, v in holes]).transform(m)
    bore = union([cylinder([u, v, -12], [u, v, 8], 5.4, n=28) for u, v in holes]).transform(m)
    black.append(thick+ribs+boss-bore)
    sleeves = [(cylinder([u, v, -9.6], [u, v, 4.4], 5.3, n=28)-cylinder([u, v, -12], [u, v, 8], 4.1, n=24)).transform(m) for u, v in holes]
    # Carcasa ghearei: două fălci de plastic de o parte și de alta a fantei centrale.
    outline = [at(q, r) for q, r in ((50, 4), (60, 16), (62, 29), (72, 35), (86, 31), (93, 18), (90, 3), (78, -8), (62, -14), (52, -10))]
    mouth = [at(q, r) for q, r in ((66, 40), (69, 24), (74, 21), (79, 24), (81, 40))]
    jaw = shape(outline, 3)
    black += [up(jaw-shape(mouth, 1.5), v0, v1) for v0, v1 in ((-20, -7), (7, 20))]
    black.append(up(jaw^shape([at(q, r) for q, r in ((48, -16), (94, -10), (94, 6), (48, 6))]), -8, 8))
    claw = shape([at(q, r) for q, r in ((62, 6), (76, 2), (87, 8), (88, 20), (83, 33), (79, 32), (81, 20), (74, 16), (69, 20), (66, 33), (62, 31), (60, 18))], 1.6)
    brass = [up(claw, -3, 3), pin(at(76, 9), -21, 21, 3.4)]
    brass += [up(bar(at(84, 4), at(92, 14), 4), s*21-1.4, s*21+1.4) for s in (-1, 1)]
    spring_ = [coil(P(76, 9, s*3.6), P(76, 9, s*6.8), 6, .7, 3, 24) for s in (-1, 1)]
    fix = [bolt(np.array([u, v, 1.])@m[:, [0, 1, 3]].T+[*g*4.4, 0], [*g, 0], 10, 6, 18, 3.4, 9) for u, v in holes]
    return {CHROME: chrome, BLACKPL: black, YELLOW: [*sleeves, *brass, *fix], STEEL: spring_}


def striker():
    """Ochiul 38: tablă groasă cu două fante, treaptă și buclă dreptunghiulară îndoită spre gheară."""
    foot = np.array([2097., 733.]); top = np.array([2099., 777.])
    a = (top-foot)/np.linalg.norm(top-foot); n = np.array([-a[1], a[0]])          # n: spre interiorul portbagajului
    def leaf(p, a, c, t=4.):
        n = np.array([-a[1], a[0]])
        return c.extrude(t).transform(np.array([[0, a[0], n[0], p[0]], [0, a[1], n[1], p[1]], [1, 0, 0, 0]]))
    L = np.linalg.norm(top-foot)
    plate = shape([(-15, 0), (15, 0), (15, L-6), (11, L), (-11, L), (-15, L-6)], 1.5)-joined([bar((0, v-3), (0, v+3), 4.2) for v in (13, 34)])
    q = foot+n*1.6
    s = leaf(q, a, plate)
    knee, tip = q+a*L, np.array([2100., 806.])
    b = (tip-knee)/np.linalg.norm(tip-knee); B = np.linalg.norm(tip-knee)
    loop = shape([(-11, -1), (11, -1), (11, B), (-11, B)], 4)-shape([(-6.4, 6), (6.4, 6), (6.4, B-5), (-6.4, B-5)], 2.4)
    s += leaf(knee, b, loop)+Manifold.batch_hull([leaf(knee-a*1, a, shape([(-11, 0), (11, 0), (11, 1), (-11, 1)])), leaf(knee, b, shape([(-11, 0), (11, 0), (11, 1), (-11, 1)]))])
    bolts = [bolt([*(q+n*4+a*v), 0], [*n, 0], 10, 6, 14, 3.4, 8) for v in (13, 34)]
    return {GALV: [s], YELLOW: bolts}
