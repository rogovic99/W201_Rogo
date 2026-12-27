"""Barele: traversele de aluminiu, suporții 14 și prinderile lor, planșele 88/030 și 88/075; panoul spate de jos, 64/015:14.

Bara față vine din classicmercedesparts 42976, bara spate din 54185. În fotografii traversele sunt profile U deschise spre caroserie, cu nervuri lungi pe
fundul lor. Suportul din față este o tablă în Z, cu două prezoane spre lonjeron și două tălpi înșurubate în aripile traversei; cel din spate este o placă
trapezoidală zincată, cu două nervuri frânte și garnituri de cauciuc pe prezoane.

În fotografie traversa din față are vreo 112 mm înălțime. În model rămân 68 mm: claxoanele și învelișul barei îi ocupă locul.
"""
import numpy as np
from bay import rbox
from forms import coil, loft, rod
from kit import A, cylinder, union
from skin import mirror
from tabla import *

ALU, STEEL, BLACK, RUBBER, YELLOW, PLASTIC, BODY, RUST = 0, 3, 2, 14, 16, 4, 235, 236


def channel(line, profile):
    """Mătură un profil (x, y) de-a lungul barei; `line` dă deplasarea pe X la fiecare z. Fețele rămân în planuri z."""
    rings = [np.array([(x+dx, y, z) for x, y in profile]) for z, dx in line]
    s = loft(rings)
    return s if s.volume() > 0 else loft(rings[::-1])


# ---------------------------------------------------------------- față
FY = (331, 399)                                              # aripile traversei din față
FX = lambda z: np.interp(abs(z), [0, 240, 480, 640], [-2091.5, -2084.6, -2047.8, -2013.6])   # fundul profilului, după linia barei


def front_beam():
    t, d = 3.4, 34
    y0, y1 = FY
    ribs = []
    for y in (347, 365, 383):                                # nervurile de pe fund, spre caroserie
        ribs += [(t, y-3), (t+3.4, y-1.4), (t+3.4, y+1.4), (t, y+3)]
    prof = [(0, y0+2), (2, y0), (d, y0-.6), (d, y0+t-.8), (t+1.4, y0+t), (t, y0+t+1.4), *ribs, (t, y1-t-1.4), (t+1.4, y1-t), (d, y1-t+.8), (d, y1+.6), (2, y1), (0, y1-2)]
    line = [(z, FX(z)) for z in np.linspace(-640, 640, 41)]
    s = channel(line, prof)
    for z in (-560, -300, 0, 300, 560):                      # clemele fețelor de plastic
        s -= hole((FX(z), 374, z), (1, 0, 0), 4, 12)
    clips = union([cylinder((FX(z)+t-.2, 356, z), (FX(z)+t+3, 356, z), 4.6, 3.4, 20) for z in (-590, -330, -120, 120, 330, 590)])
    return {ALU: [s], BLACK: [clips]}


def front_bracket():
    """14: talpa spre lonjeron, inima și cele două tălpi îndoite spre mijlocul mașinii."""
    y0, y1 = FY
    t, x0, x1, z = 3, -2048.5, -1993.6, 436.
    back = plate(poly([(z, y0+5), (z+46, y0+8), (z+46, y1-12), (z+38, y1-5), (z, y1-5)], 4), t, (x1, 0, 0), (0, 0, 1), (0, 1, 0))
    web = plate(poly([(x0, y0+5), (x1+1.4, y0+5), (x1+1.4, y1-5), (x0, y1-5), (x0+12, 378), (x0+12, 352)], 3), t, (0, 0, z), (1, 0, 0), (0, 1, 0))
    edge = cylinder((x1, y0+6, z), (x1, y1-6, z), 2.6, n=12)
    feet = union([rbox((x0, y-1.4, z-34), (x1-4, y+1.4, z+1.4), .7, 1) for y in (y0+5.6, y1-5.6)])
    ribs = union([rod([(x1-1.2, y, z+4), (x1-1.2, y+6, z+16), (x1-1.2, y, z+28)], 2.4, 8, 10, 4) for y in (356, 372)])
    s = back+web+edge+feet+ribs
    studs = []
    for y, w in ((y1-17, z+33), (y0+26, z+24)):
        p = A(x1+1.4, y, w)
        studs += [stud(p, (1, 0, 0), 24, 4.9, 3), cylinder(p-A(4.4, 0, 0), p-A(3, 0, 0), 8.6, n=32)]
        s -= hole(p, (1, 0, 0), 4.9, 4)
    pads = [rbox((x0+1, y-.8, z-33), (-2023, y+.8, z-1), .3, 1) for y in (y0+3.6, y1-3.6)]
    # 98: ghidajul lateral, cu clichet, pe aripa barei
    g = rbox((-1816, 399, 768), (-1784, 441, 772), 1.6, 2)+rbox((-1812, 404, 771), (-1788, 436, 781), 2, 2)-rbox((-1808.6, 401, 773.4), (-1791.4, 432, 783), 1, 2)
    g += rbox((-1806, 426, 772), (-1794, 445, 776), 1.4, 2)
    head = turned([(0, 9), (1.4, 9), (2.6, 6), (5.4, 5.2), (5.4, 0), (0, 0)], (-1800, 418, 773.4), (0, 0, 1), 40)
    return {RUST: [s], RUBBER: pads, PLASTIC: [g], STEEL: [*studs, head]}


def front_fixings():
    """17, 20, 23 pe tălpile suportului; 116 și 119 pe prezoane, în spatele capătului de lonjeron."""
    out = []
    y0, y1 = FY
    for y, d in ((y0-.4, -1), (y1+.4, 1)):
        p, u = A(-2039.6, y, 421), A(0, d, 0)
        out += [cylinder(p, p+u*1.8, 9.6, n=36), nut(p+u*1.8, p+u*7.6, 14.6), cylinder(p-u*19, p+u*2, 4.4, n=20),
                nut(p-u*15.2, p-u*8.2, 16, 4.3)]
    for y, z in ((y1-17, 469), (y0+26, 460)):
        p = A(-1986.6, y, z)
        out += [turned([(0, 5.2), (0, 12), (1.6, 12), (2.4, 5.2)], p, (1, 0, 0), 40), nut(p+A(2.2, 0, 0), p+A(9.6, 0, 0), 16, 4.8)]
    return {STEEL: out}


# ---------------------------------------------------------------- spate
RY = (384.4, 475.6)


def rear_beam():
    t, d, x1 = 3.6, 38, 2152
    y0, y1 = RY
    ribs = []
    for y in (404, 419, 441, 456):
        ribs += [(x1-t, y-3.4), (x1-t-3, y-1.6), (x1-t-3, y+1.6), (x1-t, y+3.4)]
    prof = [(x1, y0+2), (x1-2, y0), (x1-d, y0-.4), (x1-d, y0+t-.8), (x1-t-1.4, y0+t), (x1-t, y0+t+1.4), *ribs, (x1-t, y1-t-1.4), (x1-t-1.4, y1-t), (x1-d, y1-t+.8), (x1-d, y1+.4), (x1-2, y1), (x1, y1-2)]
    s = channel([(z, 0) for z in (-600, 0, 600)], prof[::-1])
    clips = union([cylinder((x1-t+.2, y, z), (x1-t-4, y, z), 4.8, 3.4, 20) for z in (-560, -250, 0, 250, 560) for y in (397, 463)])
    return {ALU: [s], BLACK: [clips]}


STUDS = ((459, 492), (409.6, 545))                          # (y, z) în stânga


def rear_bracket():
    """14: placă trapezoidală, muchia dinspre mijloc dreaptă și cea din afară înclinată, cu bordură și două nervuri frânte."""
    x = 2111.2
    c = poly([(456, 389), (566, 389), (566, 398), (528, 471), (456, 471)], 7)
    s = plate(c, 2.4, (x, 0, 0), (0, 0, 1), (0, 1, 0))
    rim = c-c.offset(-3)
    s += plate(rim, 7, (x+3, 0, 0), (0, 0, 1), (0, 1, 0))    # bordura intră în traversă
    for way in (((464, 450), (465.5, 434), (486, 412), (493, 397)), ((509, 452), (516, 440), (514, 426), (524, 414))):
        s += rod([(x-1, y, z) for z, y in way], 4, 10, 14, 4)-rbox((x+.5, 380, 440), (x+12, 480, 580), .1, 0)
    for y, z in STUDS:
        s -= hole((x, y, z), (1, 0, 0), 4.9, 4)
    # 71: clema învelișului, cu buton și sanie, pe aripa barei
    g = rbox((2033, 399, 702.4), (2067, 441, 706.4), 1.6, 2)+rbox((2037, 404, 705.4), (2063, 436, 715), 2, 2)-rbox((2040.4, 401, 707.4), (2059.6, 432, 717), 1, 2)
    knob = turned([(0, 9.4), (1.6, 9.4), (2.8, 6), (5.4, 5), (5.4, 0), (0, 0)], (2050, 418, 707.4), (0, 0, 1), 40)
    return {YELLOW: [s], PLASTIC: [g, knob]}


def rear_fixings():
    """17 și 20 prin aripile traversei; prezoanele cu garniturile 81, șaibele 80 și 83 și piulițele 86 dinspre portbagaj."""
    steel, rubber = [], []
    for y, d in ((RY[0]-.4, -1), (RY[1]+.4, 1)):
        p, u = A(2131, y, 505), A(0, d, 0)
        steel += [cylinder(p, p+u*1.6, 9.6, n=36), nut(p+u*1.6, p+u*7, 14.6), cylinder(p-u*16, p+u*2, 4.4, n=20), nut(p-u*13, p-u*6, 16, 4.3)]
    for y, z in STUDS:
        p = A(2110, y, z)
        rubber.append(turned([(.2, 5), (.2, 12.4), (2, 13), (3.4, 11.6), (3.4, 5)], p, (-1, 0, 0), 48))
        steel += [stud(p, (-1, 0, 0), 27, 4.9, 1.6), cylinder(p+A(2.6, 0, 0), p+A(4.2, 0, 0), 8.6, n=32)]
        q = A(2104.4, y, z)
        steel += [cylinder(q, q-A(1.6, 0, 0), 12, n=40)-hole(q, (1, 0, 0), 5, 4), coil(q-A(2.2, 0, 0), q-A(4, 0, 0), 6.6, 1.1, 1.02, 10, 24), nut(q-A(4.6, 0, 0), q-A(12.4, 0, 0), 16, 4.8)]
    return {STEEL: steel, RUBBER: rubber}


def rear_panel():
    """64/015:14: panoul spate de jos, de la marginea podelei la bordura de sub stopuri, cu treaptă, găuri și nervuri verticale."""
    from kit import Field, raised, sheet                    # noqa: F401
    prof = [(2106.2, 383.4), (2106.2, 492), (2109, 501), (2118, 508), (2141, 517), (2149, 523), (2151, 534.6)]
    s = fold(prof, 1.4, 1120, (0, 0, 0), (1, 0, 0), (0, 1, 0), 6)
    for z in (-330, -110, 110, 330):
        s += cylinder((2106.6, 396, z), (2106.6, 484, z), 5, n=14)-rbox((2106.2, 380, z-9), (2130, 500, z+9), .1, 0)
    for z in (-505, 505):
        s += rbox((2104.6, 391, z-70), (2105.8, 473, z+70), .4, 0)
    for y, z in STUDS:
        for k in (-1, 1):
            s -= hole((2106, y, k*z), (1, 0, 0), 5.2, 8)
    for z in (-220, 0, 220):                                 # ferestrele de ușurare din planșă
        s -= soft_window(z)
    return s


def soft_window(z):
    return plate(poly([(z-38, 418), (z+38, 418), (z+38, 462), (z-38, 462)], 16), 20, (2106, 0, 0), (0, 0, 1), (0, 1, 0))


def parts():
    out = {1120: front_beam(), 1122: front_bracket(), 1123: front_fixings(), 1127: rear_beam(), 1129: rear_bracket(), 1130: rear_fixings()}
    for a, b in ((1122, 1124), (1123, 1125), (1129, 1131), (1130, 1132)):
        out[b] = {m: [mirror(s) for s in ss] for m, ss in out[a].items()}
    return out


def patch(atlas):
    from traversa import prim
    atlas.parts(1109).append(prim(atlas, 15, [rear_panel()]))
