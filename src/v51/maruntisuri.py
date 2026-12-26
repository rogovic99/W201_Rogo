"""Maneta de deschidere a capotei, contactele ușilor din față, clapetele de aerisire din podeaua portbagajului și trecerile decupate în table.

Maneta 25326 (A 201 880 02 20, planșa 88/120, reperul 104, prinsă de stâlpul din față stânga), contactul 42991 cu perechea lui oarbă (82/045, reperele 56 și 59; locul se vede în
fotografia stâlpului A cu ușa deschisă) și clapeta 25245 (83/165, reperul 32, câte una pe parte în podeaua din spate). Scara fotografiilor vine din
striațiile tablei de sprijin și din lamele de 6,3 mm; cotele sunt estimate.
"""
import numpy as np
from kit import *
from kit import A, at, curve, frame, pipe, unit
from bay import rbox, turned
from clear import carve, frame_box
from centralizare import GROMMETS, box, outline, tapping

BLACKP, SATINP, STEELB, BRASS, FOAMR, DARK = 4, 185, 2, 117, 47, 2
RIGHT = {1429: 1428, 1432: 1431}


# ---------------------------------------------------------------- maneta
# u spre fața mașinii, v în sus, w spre habitaclu: așa se vede de pe scaunul șoferului.
HUB = frame((-914., 545., 733.), (-1, 0, 0), (0, 1, 0))
SPIN = np.radians(66.)


def handle():
    cs = lambda pts, h, z=0.: outline(pts).extrude(h).translate([0, 0, z])
    disk_ = lambda c, r, h, z=0.: cylinder((c[0], c[1], z), (c[0], c[1], z+h), r, n=72)
    cover = disk_((0, 0), 30.5, 24.5, 1)+disk_((0, 0), 29.3, 1.2, 25.4)
    cover -= cylinder((-33, 17, -1), (-33, 17, 40), 8, n=36)+cylinder((-21, -30, -1), (-21, -30, 40), 6, n=36)       # cele două scobituri de lângă manetă
    cover -= cylinder((0, 0, 12), (0, 0, 30), 6.6, n=36)
    cover -= box((-40, -40, -1), (-6, 6, 14))
    drum_ = disk_((0, 0), 25, 14, 1)-cylinder((0, 0, 12), (0, 0, 30), 6.6, n=36)
    mid = np.array([(-14, -2), (-30, -8), (-48, -15), (-66, -26.5), (-80, -41), (-90, -56)], float)
    half = np.array([17, 15.5, 12.5, 9.8, 7.4, 5.2])
    d = np.gradient(mid, axis=0)
    d /= np.linalg.norm(d, axis=1)[:, None]
    nn = np.c_[-d[:, 1], d[:, 0]]
    def blade(e, z0, z1):
        a = np.array(curve([(*q, 0) for q in mid+nn*(half-e)[:, None]], 3, 12))[:, :2]
        b = np.array(curve([(*q, 0) for q in mid-nn*(half-e)[:, None]], 3, 12))[:, :2]
        tip = mid[-1]+d[-1]*(5-e)
        return cs([*a, tip, *b[::-1]], z1-z0, z0)
    lever = blade(0, 8, 20.4)+blade(1.4, 6.6, 21.8)+blade(3, 5.8, 22.6)
    # brațul cu pâlnia cablului, tangent la butuc
    f = unit((.74, -.67, 0))
    side_ = np.array([.67, .74, 0])
    root, mouth = A(17, -25, 12), A(48, -53, 12)
    arm_ = hull([root+side_*q+A(0, 0, w) for q in (-13, 6) for w in (-9, -4)]+[mouth-f*8+side_*q+A(0, 0, w) for q in (-6, 6) for w in (-8, -4)])
    arm_ += hull([root+side_*q+A(0, 0, w) for q in (-13, -10.5) for w in (-9, 7)]+[mouth-f*14+side_*q+A(0, 0, w) for q in (-6.4, -4.4) for w in (-8, 3)])
    L = np.linalg.norm(mouth-root)
    horn = turned([(0, 5.6), (L-9, 6.2), (L-4, 7.6), (L-1, 10.2), (L, 10.6)], root, mouth-root, 40)
    horn -= turned([(-1, 3.6), (L-9, 3.8), (L-4, 5.6), (L-1, 8.6), (L+.4, 9.6)], root, mouth-root, 40)
    horn -= hull([root+(mouth-root)*q+side_*e+A(0, 0, w) for q in (-.1, 1.1) for e in (-1, 1) for w in (3, 14)])        # fanta prin care intră cablul
    R = np.c_[[[np.cos(SPIN), -np.sin(SPIN), 0], [np.sin(SPIN), np.cos(SPIN), 0], [0, 0, 1]], np.zeros(3)]
    M = HUB@np.vstack([R, [0, 0, 0, 1]])
    put_ = lambda s: s.transform(M)
    w = (M@np.array([*mouth, 1.]))[:3]
    v = unit(M[:, :3]@f)
    # șurubul 107, în fundul găurii butucului
    screw_ = cylinder((0, 0, 11.6), (0, 0, 15.2), 5.6, n=32)-hull([[2.3*np.cos(a), 2.3*np.sin(a), z] for a in np.arange(6)*np.pi/3 for z in (12.6, 16)])
    # capătul cablului: din pâlnie până la trecerea prin peretele despărțitor, unde începe nodul 95
    cable = pipe(curve([tuple(w-v*14), tuple(w+v*6), (-966, 590, 706), (-958, 650, 650), (-954, 694, 592), (-958, 703, 576), (-988, 701, 566)], 3, 16), 2.7, 16)
    nip = turned([(-16, 3.5), (0, 3.5)], w, v, 24)
    return {BLACKP: [put_(s) for s in (cover, drum_, lever, arm_, horn)], STEELB: [put_(screw_), cable, nip]}


# ---------------------------------------------------------------- contactele
CONTACT_AT, BLANK_AT = (-903., 634., 784.), (-903., 607., 784.)


def contacts():
    """42991: corp cu două cleme laterale, plonjor de Ø5,2 și două lame; x spre ușă."""
    s = rbox((-28, -6.5, -7.6), (-1.5, 6.5, 7.6), 1, 0)
    for q in (-1, 1):
        s -= box((-26, -4, q*7.7), (-6, 4, q*6.4))
        s += box((-26, -1.3, q*6.3), (-6, 1.3, q*7.6))
        s += hull([(x, y, q*z) for x, z in ((-24, 7), (-24, 8), (-4, 9.6), (-4, 8.2)) for y in (-4, 4)])                 # clema
        s += box((-5.4, -4, q*8.2), (-4.4, 4, q*10.6))+hull([(x, y, q*z) for x, z in ((.2, 8), (.2, 10.6), (2, 8), (2, 9)) for y in (-4, 4)])
        s += box((-27, -7.6, q*2.4), (-22, -6, q*5))
    s += box((0, -8.2, -10.8), (1.5, 8.2, 10.8))
    s += rbox((-38, -5, -4.4), (-27, 5, 4.4), 1.4, 0)+cylinder((0, 0, 0), (4, 0, 0), 3.7, n=32)
    plunger = turned([(3, 2.6), (20, 2.6), (20.7, 2)], (0, 0, 0), (1, 0, 0), 28)
    blades = [box((-39, -3.15, q*5.4), (-26, 3.15, q*6.2))-cylinder((-35, 0, q*4), (-35, 0, q*8), .9, n=12) for q in (-1, 1)]
    cap = rbox((0, -8.6, -10.6), (2.2, 8.6, 10.6), 1.4, 0)+rbox((-7, -6, -8), (.4, 6, 8), 1, 0)
    cap += union([box((-6.4, -3, q*7.8), (-4.8, 3, q*8.9)) for q in (-1, 1)])
    return {BLACKP: [s.translate(CONTACT_AT), plunger.translate(CONTACT_AT), cap.translate(BLANK_AT)], BRASS: [b.translate(CONTACT_AT) for b in blades]}


# ---------------------------------------------------------------- clapetele de aerisire
SLOPE = np.arctan(.1302)
VENT_AT = A(1880., 305.25, 612.)


def oval(a, b, h, y0, x=0., z=0.):
    """Prismă cu capete rotunde, a × b, de la y0 în sus."""
    r = b/2
    return hull([(x+q*(a/2-r)+r*np.cos(t), y, z+r*np.sin(t)) for q in (-1, 1) for t in np.linspace(0, 2*np.pi, 48, endpoint=False) for y in (y0, y0+h)])


def vent():
    """25245: ramă ovală de 173 × 62 cu garnitură, cutie de 50 mm cu trei ferestre pe o latură, două cleme și trei dinți. Fotografiile nu arată nicio membrană în ferestre."""
    top = 1.3
    rim = oval(173, 62, 1.8, top+2)+oval(170, 59, .7, top+3.7)-oval(152, 43, 9, top-2)
    shell = oval(156, 48, 53.3, -50)-oval(152.4, 44.4, 55, -47.8)
    shell = shell-oval(152, 43, 9, top+1)
    # peretele cu ferestre este drept; cutia se lărgește puțin spre fund
    wall = box((-69.5, -50, 16), (69.5, top+2, 24.5))
    shell = shell+wall-box((-67.6, -47.8, 10), (67.6, top+6, 22.3))
    for x in (-45.4, 0, 45.4):
        shell -= box((x-21.4, -43, 18), (x+21.4, -17, 30))
    lip = box((-80, -51.5, 20), (80, -48.6, 28))+box((-76, -45.5, 24), (76, -44, 25.6))+box((-76, -16.4, 24), (76, -14.9, 25.6))
    teeth = [hull([(x+a, y, z) for a in (-3, 3) for y, z in ((-51, 27), (-51, 33), (-47, 31.5), (-47, 27))]) for x in (-56, 0, 56)]
    clips = [rbox((x-6, -12, 24), (x+6, -2, 30.5), 1.5, 1) for x in (-50, 50)]
    seal = oval(172, 61, 2, top)-oval(158, 49, 6, top-2)
    M = np.c_[[[np.cos(SLOPE), -np.sin(SLOPE), 0], [np.sin(SLOPE), np.cos(SLOPE), 0], [0, 0, 1]], VENT_AT]
    turn = lambda q: [s.transform(M) for s in q]
    return {BLACKP: turn([rim+shell+lip, *teeth, *clips]), FOAMR: turn([seal])}


def parts():
    return {1429: contacts(), 1432: vent(), 1434: handle()}


def patch(atlas):
    """Găurile tablelor prin care trec piesele noi; marginile lor stau sub rame, inele și capace."""
    for side, post_, door, rear, pillar in ((1, 112, 1201, 1203, 308), (-1, 105, 1200, 1202, 300)):
        a, b, c, d = GROMMETS
        cut = lambda i, boxes: [carve(atlas, i, [q], side) for q in boxes]                    # pe rând: o față tăiată o dată se taie și de cutia următoare
        line = [frame_box((-6, -6-g[4]/2, -5.6), (6, 6+g[4]/2, 5.6), 0, g[:3]) for g in (a, b)]
        cut(post_, [line[0], *(frame_box((-6, -6.9, -8.8), (6, 6.9, 8.8), 0, p) for p in (CONTACT_AT, BLANK_AT))])
        cut(door, [line[1]])
        cut(pillar, [frame_box((-5, -5.6, -5), (5, 5.6, 5), 0, c[:3])])
        cut(rear, [frame_box((-4, -5.6, -5.4), (5, 5.6, 5.4), 0, d[:3])])
        deg = np.degrees(SLOPE)
        cut(1114, [frame_box((x0, -6, -w), (x1, 6, w), deg, VENT_AT) for x0, x1, w in ((-60, 60, 26), (60, 70.5, 25), (-70.5, -60, 25), (70.5, 79.5, 18), (-79.5, -70.5, 18))])
