"""Punctele 59 și 60 din docs/GRESELI.md: armătura barei din față, claxoanele și prinderea de sus a radiatorului.

Armătura vine din classicmercedesparts 42976 (190 din 1990, fotografiile 14-18). Văzută din spate, stă imediat sub buza de sus a barei și
ocupă 0,41 din înălțimea ei, deci circa 114 mm; are o singură nervură, între suporți, iar talpa cu prezoane a suportului cade la 260-310 mm
de capăt, adică în dreptul lonjeronului.

Claxoanele și clemele vin din fotografiile compartimentului motor ale unui 190 D din 1986 (The MB Market, anunțul pkdavidson/190d). Claxoanele stau unul
sub altul, cu discul în față, imediat în dreapta montantului din mijloc; planșele 62/060:62 și 54/090:95, 98 arată plăcuța de pe montant și cele două
brațe. Radiatorul are placa de sus netedă, ținută de patru cleme de arc care intră în fante din panou. Tampoanele ovale 50/015:29 sunt pentru
radiatorul cu știfturi, deci nu se pun. Cotele sunt estimate.
"""
import numpy as np
from base import module
from bay import rbox
from kit import A, cylinder, nut, pipe, union
from skin import mirror
from tabla import *
from traversa import prim

croi, bare, small, nose = module('croi', 'v57'), module('bare', 'v58'), module('small', 'v47'), module('nose', 'v45')
prinderi = module('prinderi', 'v58')
warp, FX = croi.warp, bare.FX
ALU, STEEL, BLACK, RUBBER, PLASTIC, BODY, RUST, ZINC, PASSIVE = 0, 3, 2, 14, 4, 235, 236, 17, 183

FY = (398., 512.)                                            # aripile traversei; erau la 331 și 399
Z0 = 346.                                                    # marginea dinspre mijloc a tălpii cu prezoane; era la 436
STUDS = ((FY[1]-17, Z0+33), (FY[0]+16, Z0+18))               # (y, z)


# ---------------------------------------------------------------- armătura
def beam():
    t, d = 3.4, 34
    y0, y1 = FY
    prof = [(0, y0+2), (2, y0), (d, y0-.6), (d+1.6, y0-3), (d+4, y0-3), (d+4, y0+.4), (d+1, y0+t-.8), (t+1.4, y0+t), (t, y0+t+1.4),
            (t, y1-t-1.4), (t+1.4, y1-t), (d+1, y1-t+.8), (d+4, y1-.4), (d+4, y1+3), (d+1.6, y1+3), (d, y1+.6), (2, y1), (0, y1-2)]
    s = bare.channel([(z, FX(z)) for z in np.linspace(-640, 640, 41)], prof)
    m = (y0+y1)/2                                            # nervura din mijloc, între suporți
    s += bare.channel([(z, FX(z)) for z in np.linspace(-(Z0-44), Z0-44, 21)], [(t-.6, m-8), (t+6, m-4.4), (t+6, m+4.4), (t-.6, m+8)])
    for z in (-1, 1):                                        # capetele închise
        s += rbox((FX(640)+1, y0+1, z*638.2-1.8), (FX(640)+d, y1-1, z*638.2+1.8), .8, 1)
    for z in (-560, -470, 470, 560):                         # prinderile fețelor de plastic, câte două pe înălțime
        for y in (y0+26, y1-26):
            s -= hole((FX(z), y, z), (1, 0, 0), 4, 12)
    clips = union([cylinder((FX(z)+t-.2, y, z), (FX(z)+t+3, y, z), 4.6, 3.4, 20) for z in (-590, -250, -120, 120, 250, 590) for y in (y0+24, y1-24)])
    return {ALU: [s], BLACK: [clips]}


def bracket():
    """14: talpa cu două prezoane pe capătul lonjeronului, inima ambutisată și cele două tălpi pe aripile traversei."""
    y0, y1 = FY
    t, x0, x1, z = 3, -2044., -1993.6, Z0
    back = plate(poly([(z, y0+5), (z+44, y0+8), (z+44, y1-16), (z+37, y1-5), (z+10, y1-5), (z+6, y1-12), (z, y1-12)], 4), t, (x1, 0, 0), (0, 0, 1), (0, 1, 0))
    web = plate(poly([(x0, y0+5), (x1+1.4, y0+5), (x1+1.4, y1-12), (x1-8, y1-5), (x0, y1-5), (x0+13, y1-34), (x0+13, y0+34)], 3), t, (0, 0, z), (1, 0, 0), (0, 1, 0))
    edge = cylinder((x1, y0+6, z), (x1, y1-13, z), 2.6, n=12)
    feet = union([rbox((x0, y-1.4, z-38), (x0+24, y+1.4, z+1.4), .7, 1) for y in (y0+5.6, y1-5.6)])
    ribs = union([hull_rib(x1, y, z) for y in (y0+30, y0+54, y0+78)])
    s = back+web+edge+feet+ribs
    studs = []
    for y, w in STUDS:
        p = A(x1+1.4, y, w)
        studs += [stud(p, (1, 0, 0), 24, 4.9, 3), cylinder(p-A(4.4, 0, 0), p-A(3, 0, 0), 8.6, n=32)]
        s -= hole(p, (1, 0, 0), 4.9, 4)
    pads = [rbox((x0+1, y-.8, z-37), (x0+23, y+.8, z-1), .3, 1) for y in (y0+3.6, y1-3.6)]
    old = bare.front_bracket()
    return {RUST: [s], RUBBER: pads, PLASTIC: old[bare.PLASTIC], STEEL: [*studs, old[bare.STEEL][-1]]}   # ghidajul lateral 98 rămâne


def hull_rib(x, y, z):
    """Umflătura presată peste îndoitura dintre inimă și talpă."""
    from manifold3d import Manifold
    return Manifold.hull_points(np.array([(x-14, y, z-1), (x-1, y-7, z-1), (x-1, y+7, z-1), (x-1, y, z+15), (x-1, y-6, z+3), (x-1, y+6, z+3), (x-7, y-4, z+5), (x-7, y+4, z+5)]))


def fixings():
    y0, y1 = FY
    out = []
    for y, d in ((y0-.4, -1), (y1+.4, 1)):
        p, u = A(-2032, y, Z0-19), A(0, d, 0)
        out += [cylinder(p, p+u*1.8, 9.6, n=36), nut(p+u*1.8, p+u*7.6, 14.6), cylinder(p-u*19, p+u*2, 4.4, n=20), nut(p-u*15.2, p-u*8.2, 16, 4.3)]
    for y, z in STUDS:
        p = A(-1986.6, y, z)
        out += [turned([(0, 5.2), (0, 12), (1.6, 12), (2.4, 5.2)], p, (1, 0, 0), 40), nut(p+A(2.2, 0, 0), p+A(9.6, 0, 0), 16, 4.8)]
    return {STEEL: out}


def end_plate():
    """Fața capătului de lonjeron, ridicată până la prezonul de sus; în model lonjeronul se termină la y 432."""
    s = plate(poly([(338.4, 426), (391.6, 426), (391.6, 508), (384, 516), (338.4, 516)], 4), 2.4, (-1988.4, 0, 0), (0, 0, 1), (0, 1, 0))
    s += rbox((-1989.4, 470, 336.8), (-1966, 516, 339.2), .6, 1)
    for y, z in STUDS:
        s -= hole((-1988.4, y, z), (1, 0, 0), 5.4, 6)
    return s


# ---------------------------------------------------------------- claxoanele
BOLT = np.array([-2011., 645., -61.])                        # șurubul comun, în plăcuța montantului
HORNS = ((-2053.4, 670., -130.), (-2056.6, 568., -130.))     # 98 sus, 95 jos: mijlocul feței


def horn(at, bolt):
    x, y, z = at
    s = turned(small.FRONT, np.array(at), (1, 0, 0), 72)+cylinder((x+3.6, y, z), (x+6, y, z), 4.6, n=24)
    u = np.array([bolt[2]-z, bolt[1]-y])                     # brațul, în planul (z, y)
    n = np.linalg.norm(u)
    w = np.array([-u[1], u[0]])/n
    P = lambda a, b: (z+u[0]/n*a+w[0]*b, y+u[1]/n*a+w[1]*b)
    arm = plate(poly([P(-12, -9), P(-7, -13), P(7, -13), P(16, -11), P(n-14, -11), P(n-10, -12.5), P(n+11, -12.5), P(n+11, 12.5), P(n-10, 12.5), P(n-14, 11), P(16, 11), P(7, 13), P(-7, 13), P(-12, 9)], 3),
                3, (x+42.5, 0, 0), (0, 0, 1), (0, 1, 0))
    s += arm-hole((x+42.5, bolt[1], bolt[2]), (1, 0, 0), 4.3, 6)
    box = lambda a, b: rbox(a, b, .2, 0)
    s += box((x+25, y-41, z-19), (x+30, y-31, z+19))+box((x+25, y-40, z-4), (x+39, y-33, z+4))
    steel = nut((x+44, y, z), (x+50, y, z), 13)+cylinder((x+40, y, z), (x+54, y, z), 4, n=20)
    for q in (-14, 14):
        steel += cylinder((x+30, y-34.5, z+q), (x+32, y-34.5, z+q), 3.4, n=20)+box((x+29.4, y-41, z+q-3.2), (x+30.2, y-31, z+q+3.2))+box((x+29.4, y-41.8, z+q-3.2), (x+40, y-41, z+q+3.2))
    return s, steel


def horns():
    made = [horn(h, BOLT) for h in HORNS]
    x = HORNS[1][0]+41
    screw = flange_bolt(A(x, BOLT[1], BOLT[2]), (-1, 0, 0), 13, 18, 3.9, 5.2)
    back = nut(A(-2005.8, *BOLT[1:]), A(-1999.4, *BOLT[1:]), 13, 3.8)
    return {BLACK: [a for a, _ in made], ZINC: [*[b for _, b in made], screw+back]}


def post():
    """62: montantul din mijloc, cu plăcuța claxoanelor numai spre dreapta mașinii."""
    y, z = BOLT[1:]
    s = rbox((-2018, 280, -18), (-2006, 760, 18), 1.6, 2)+plate(poly([(-17, y-15), (z-14, y-13), (z-14, y+13), (-17, y+15)], 4), 3, (-2007.7, 0, 0), (0, 0, 1), (0, 1, 0))
    s -= rbox((-2020, 734, -10), (-2001, 770, 2), .2, 0)       # decupajul din V46, pentru încuietoarea capotei
    return s-hole((-2007.7, y, z), (1, 0, 0), 4.3, 6)


def wires():
    """Cablul vine de la farul din stânga peste armătură, trece prin fața montantului și se împarte la cele două claxoane."""
    out = [pipe([(-1982.8, 481.5, 453.8), (-1986, 496, 446), (-2002, 522, 424), (-2025, 526, 384), (-2027, 526, 300), (-2027, 524, 120), (-2026, 522, 0),
                 (-2027, 520, -60), (-2025, 520, -98), (-2022.4, 526, -116)], 2.4, 14, 6, 18)]
    out.append(pipe([(-2026, 522.4, 0), (-2025, 560, -14), (-2021.6, 612, -42), (-2018, 623, -76), (-2017.6, 623, -104), (-2019, 628, -116)], 1.9, 12, 5, 12))
    out.append(pipe([(-2026.6, 520.2, -74), (-2025, 516, -110), (-2023, 518, -136), (-2022.4, 526, -144)], 1.9, 12, 5, 10))
    out.append(pipe([(-2018, 623, -78), (-2015, 620.6, -110), (-2015, 621, -134), (-2019, 628, -144)], 1.9, 12, 5, 10))
    return out


# ---------------------------------------------------------------- radiatorul
CLIPS = ((-204., 781.), (167., 781.), (-302., 775.), (302., 775.))   # z și fața de sus a panoului
SLOT = (-2006.6, -1999.4)


def clip_band(z, top):
    """26: talpa neagră pe muchia radiatorului și banda zincată care trece peste cordon și intră în fanta panoului."""
    d = top-781.
    way = [(-1966.6, 712), (-1967.4, 752+d), (-1972, 768+d), (-1980, 775.4+d), (-1991, 783.6+d), (-1999, 785.6+d), (-2003, 783+d), (-2003, 766+d)]
    band = fold(way, 1.1, 18, (0, 0, z), (1, 0, 0), (0, 1, 0), 9)
    base = rbox((-1984, 708, z-12), (-1965, 716, z+12), 1.4, 2)+rbox((-1984, 708, z-10), (-1970, 734, z+10), 1.6, 2)
    return band, base


def radiator_clips():
    made = [clip_band(z, y) for z, y in CLIPS]
    return {ZINC: [a for a, _ in made], PLASTIC: [b for _, b in made]}


def cord():
    """974: cordonul, întrerupt la cleme; golul din mijloc lasă loc cablului încuietorii."""
    s = nose.strip()[nose.RUBBER][0]-rbox((-1995, 734, -10.5), (-1965, 775, 10.5), .1, 0)
    for z, _ in CLIPS:
        s -= rbox((-2000, 700, z-14), (-1960, 780, z+14), .1, 0)
    return s


def slot(z):
    a = np.linspace(0, 2*np.pi, 24, endpoint=False)
    c = A((SLOT[0]+SLOT[1])/2, 0, z)
    return [(A(np.cos(t), 0, np.sin(t)), float(c@A(np.cos(t), 0, np.sin(t))+abs(np.sin(t))*9.4+3.6)) for t in a]


def rim(z, y):
    c = poly([(SLOT[0]-.6, z-13.6), (SLOT[1]+.6, z-13.6), (SLOT[1]+.6, z+13.6), (SLOT[0]-.6, z+13.6)], 3.9)
    return plate(c-c.offset(-1), 6, (0, y-2.8, 0), (1, 0, 0), (0, 0, 1))


def lower_pads():
    """32: bobinele de jos ale lui 973; tampoanele ovale de sus ies."""
    return {RUBBER: prinderi.radiator_pads()[prinderi.RUBBER][2:]}


# ---------------------------------------------------------------- montajul
def parts():
    out = {1120: beam(), 1122: bracket(), 1123: fixings(), 426: horns()}
    for a, b in ((1122, 1124), (1123, 1125)):
        out[b] = {m: [mirror(s) for s in ss] for m, ss in out[a].items()}
    pads = lower_pads()
    out[973] = {**pads, **radiator_clips()}
    out[974] = {RUBBER: [cord()]}
    return out


def patch(atlas):
    atlas.parts(1173)[0] = prim(atlas, atlas.parts(1173)[0]['material'], [post()])
    for i, s, k in ((68, end_plate(), 1), (73, mirror(end_plate()), -1)):
        y, z = STUDS[1]                                      # prezonul de jos trece prin fața lonjeronului
        t = np.linspace(0, 2*np.pi, 16, endpoint=False)
        ring = [(A(0, np.cos(q), np.sin(q)), float(y*np.cos(q)+k*z*np.sin(q)+5.6)) for q in t]+[(A(1, 0, 0), -1980.), (A(-1, 0, 0), 2000.)]
        atlas.parts(i)[:] = [small.cutout(atlas, p, ring) for p in atlas.parts(i)]
        atlas.parts(i).append(prim(atlas, BODY, [s]))
    small_wire(atlas)
    for i in (1101, 1170):
        for k, p in enumerate(atlas.parts(i)):
            if p['material'] != BODY:
                continue
            for z, _ in CLIPS:
                p = small.cutout(atlas, p, slot(z))
            atlas.parts(i)[k] = p
    atlas.parts(1101).append(prim(atlas, BODY, [rim(z, y) for z, y in CLIPS]))
    label = lambda p: np.c_[p[:, 0], p[:, 1], -188+(p[:, 2]+212)*50/69]
    for k, p in enumerate(list(atlas.parts(1170))):
        if p['material'] in (PLASTIC, PASSIVE):
            warp(atlas, 1170, label, only=(k,))
    warp(atlas, 1121, lambda p: p+A(0, 62, 0))               # absorbantul urcă odată cu armătura


def small_wire(atlas):
    """427: cad capetele care coborau la vechile claxoane; cel din stânga continuă spre cele noi."""
    from tailor import clip
    clip(atlas, 427, (-2060, 380, 360), (-1970, 481.5, 480))
    clip(atlas, 427, (-2060, 380, -652), (-1840, 627, -360))
    atlas.parts(427).append(prim(atlas, PLASTIC, wires()))
