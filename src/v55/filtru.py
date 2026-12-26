"""Punctul 38 din docs/GRESELI.md: filtrul de aer 653–657 la mărimea elementului real, 379 × 170 × 50 mm (Mecatechnic MB00168).

Până la V52 elementul era culcat, deci carcasa ar fi trebuit să fie cu 45 mm mai lată decât locul măsurat între galerie și turn. Fotografia 0030 a
unui 190 D 1992 (Anglia Car Auctions) arată altceva: buza cu cleme stă în dreptul tuburilor și coboară vertical pe capătul carcasei, iar capacul
umple partea dinspre aripă. Elementul stă deci în picioare, cu cei 170 mm pe înălțime. Manualul de atelier (lucrarea 0932, motoare diesel) arată
plasa metalică pe partea curată, opusă celei din care se prinde praful; aici este spre motor, iar hârtia intră în capac.

Profilul capacului vine din aceeași fotografie: camera a fost calculată din capacul rezervorului servo, turn, cleme și manșoane (eroare până la
15 px din 1600), iar conturul capătului din spate dă (z, y) = (359, 788), (387, 759), (427, 692), (454, 635). Colțul oblic din spate rămâne cel din
fotografiile proprietarului. Peretele dinspre motor nu se vede în nicio fotografie, deci este estimat. Celelalte cote sunt estimate.
"""
import numpy as np
from base import module
from bay import across, box, pipe, sweep
from kit import cylinder, hull, mesh, union
from manifold3d import CrossSection, Manifold
from solid import circle

import clear

repair = module('reparatii', 'v51', 'reparatii_v55')
air = module('airbox', 'v45', 'airbox_v55')
CASE, WIRE, RUBBER = 96, 17, 14
X0, X1 = -1711., -1316.
JOINT = 316.                                              # planul dintre carcasă și capac
LOW = 600.                                                # muchia de jos a elementului
EX0, EX1 = -1703., -1324.
# (z, y): carcasa dinspre motor, capacul dinspre aripă
SHELL = [(240, 626), (304, 626), (306, 596), (JOINT, 596), (JOINT, 774), (311.5, 774), (311.5, 728), (240, 656)]
LID = [(JOINT, 596), (382, 596), (404, 625), (444, 627), (449, 640), (428, 692), (388, 758), (372, 784), (366, 787), (361, 786), (357, 774), (JOINT, 774)]
CUT = [(X0, JOINT), (X1, JOINT), (X1, 366), (-1378, 408), (-1404, 456), (X0, 456)]
CLIPS = (-1643., *air.CLIPS[1:])
WALL = 3.
MOUTH = np.array([0, 705.5, 408.2])                         # axul gurii, din capătul tubului 656
EAR = np.array([0, 722.6, 305.2])                           # intrarea furtunului de aerisire 657


def section(points, grow=0.):
    c = CrossSection([[(z, y) for z, y in points]])
    c = c if c.area() > 1 else CrossSection([[(z, y) for z, y in points[::-1]]])
    return c.offset(grow) if grow else c


def plan(points, y0, y1, grow=0.):
    c = section(points, grow)
    return c.extrude(y1-y0).transform(np.array([[1, 0, 0, 0], [0, 0, 1, y0], [0, 1, 0, 0]], float))


def ends(inset=0.):
    """Pereții de la capete, ușor înclinați: câte 5 mm pe înălțimea capacului."""
    a, b = X0+inset, X1-inset
    return hull([(x, y, z) for z in (150, 520) for x, y in ((a, 596), (a, 700), (a+5, 790), (b, 596), (b, 700), (b-5, 790))])


def shell():
    outer = across(section(SHELL).offset(-2).offset(2), X0, X1)
    inner = across(section(SHELL[:3]+[(JOINT+20, 596), (JOINT+20, 774), *SHELL[5:]], -WALL), X0+WALL, X1-WALL)
    s = outer-inner
    # buza: bara de sus pe care se agață clemele, apoi rama care coboară pe capete și pe dedesubt
    s += across(section([(299, 772), (299, 784), (302, 787), (JOINT, 787), (JOINT, 772)]), X0-2, X1+2)
    rim = [(X0-4, 595), (X1+4, 595), (X1+4, 787), (X0-4, 787)]
    s += area(rim, 312.5, JOINT)-area([(EX0+7, LOW+7), (EX1-7, LOW+7), (EX1-7, LOW+163), (EX0+7, LOW+163)], 300, 330)
    stub = cylinder([X1-14, *EAR[1:]], [X1+9, *EAR[1:]], 13, n=40) ^ box((X1-30, 690, 280), (X1+30, 750, JOINT))
    s = s+stub-cylinder([X1-20, *EAR[1:]], [X1+12, *EAR[1:]], 10.3, n=40)
    for x in CLIPS:                                          # urechile de care trag arcurile
        s += hull([(x+a, y, z) for a in (-9, 9) for y, z in ((731, 312), (749, 312), (734, 287), (740, 287))])
    return s


def area(points, z0, z1):
    c = CrossSection([[tuple(p) for p in points]])
    c = c if c.area() > 1 else CrossSection([[tuple(p) for p in points[::-1]]])
    return c.extrude(z1-z0).translate([0, 0, z0])


def lid():
    outer = across(section(LID).offset(-4).offset(4), X0-1, X1+1) ^ plan([(x, z-.01 if z == JOINT else z) for x, z in CUT], 580, 800) ^ ends()
    horn = cylinder([X0-13, *MOUTH[1:]], [X0+6, *MOUTH[1:]], 43.2, n=72)
    fade = Manifold.batch_hull([cylinder([X0, *MOUTH[1:]], [X0+6, *MOUTH[1:]], 43.2, n=72), cylinder([X0+150, 690, 400], [X0+156, 690, 400], 24, n=72)])
    room = across(section([(JOINT-9, 596), *LID[1:-1], (JOINT-9, 774)], -WALL), X0, X1) ^ plan([(x, z-20 if z == JOINT else z) for x, z in CUT], 580, 800, -WALL) ^ ends(WALL)
    s = outer+fade-room+horn-cylinder([X0-20, *MOUTH[1:]], [X0+20, *MOUTH[1:]], 41.2, n=72)
    rim = [(X0-4, 595), (X1+4, 595), (X1+4, 774), (X0-4, 774)]
    s += area(rim, JOINT, JOINT+4)-area([(X0+WALL, 596+WALL), (X1-WALL, 596+WALL), (X1-WALL, 771.2), (X0+WALL, 771.2)], 300, 340)
    for x in np.linspace(X0+27, X1-33, 9):                     # penele dintre bară și treapta capacului
        s += hull([(x+a, y, z) for a in (-1.4, 1.4) for y, z in ((772.5, 317), (784.5, 317), (772.5, 355), (775, 355))])
    for y in (640, 700, 752):                                  # penele de pe capătul din față
        s += hull([(x, y+b, z) for b in (-1.4, 1.4) for x, z in ((X0-4, 319), (X0+4, 319), (X0+4, 346))])
    return s


def clips():
    """Arcurile din V45, agățate acum de urechile carcasei; mânerul se oprește înaintea treptei."""
    z = lambda v: 321+(v-321)*.72 if v > 321 else v
    wire = []
    for x in CLIPS:
        side = lambda s: [(x+s*16, 741.5, 285), (x+s*18, 760, 281), (x+s*19, 783, 281.5), (x+s*19, 796, 294), (x+s*18, 797, 312), (x+s*16, 788.6, 326)]
        wire.append(pipe(side(-1)[::-1]+[(x-14, 737, 285.4), (x+14, 737, 285.4)]+side(1), 1.25, 7, 10, 3))
        for s in (1, -1):
            wire.append(sweep(np.array([[x+s*16+s*.9*np.sin(t), 785.4+3.2*np.sin(t), 328.5-3.2*np.cos(t)] for t in np.linspace(0, 2*np.pi, 22)]), circle(1.25, 10)))
        grip = [(-6, 786.4, 320), (-10, 786.4, 322), (-14.6, 785.6, 331), (-14, 787, 340), (-13, 788.6, 352), (-7, 789.6, 361), (7, 789.6, 361), (13, 788.6, 352), (14, 787, 340), (14.6, 785.6, 331), (10, 786.4, 322), (6, 786.4, 320)]
        wire.append(pipe([(x+a, y, z(b)) for a, y, b in grip], 1.25, 4, 10, 3))
        wire.append(cylinder((x-6.5, 786.4, 319.9), (x+6.5, 786.4, 319.9), 1.25, n=10))
    return wire


def element():
    """Piesa din V51, la mărimea reală, ridicată în picioare: plasa spre motor, hârtia spre capac."""
    keep = repair.airbox.plan
    repair.airbox.plan = lambda grow=0., r=4., **_: CrossSection([[(EX0, 285), (EX1, 285), (EX1, 455), (EX0, 455)]]).offset(-r).offset(r)
    try:
        made = repair.element()
    finally:
        repair.airbox.plan = keep
    turn = np.array([[1, 0, 0, 0], [0, 0, 1, LOW-285], [0, -1, 0, JOINT+.3+754.2]], float)
    return {m: [q.transform(turn) for q in s] for m, s in made.items()}


def parts():
    return {654: element(), 655: {CASE: [lid()], WIRE: clips()}}


def patch(atlas):
    body = shell()
    keep = [p for p in atlas.parts(653) if p['material'] != CASE]
    atlas.parts(653)[:] = keep+[atlas.primitive(CASE, *mesh(body, 32))]
    # manșoanele intră în carcasă prin fața ei înclinată; ce era dincolo de perete dispare. La fel tubul 656 și furtunul 657
    for k, p in enumerate(atlas.parts(653)):
        if p['material'] == RUBBER:
            v, _, f, *_ = atlas.data_of(p)
            deep = (v[:, 2]-v[:, 1])[f].min(1) > SHELL[-1][0]-SHELL[-1][1]+4
            atlas.parts(653)[k] = atlas.keep(p, ~deep)
    clear.carve(atlas, 656, [clear.frame_box((X0+4, 600, 340), (X0+120, 780, 470))])
    clear.carve(atlas, 657, [clear.frame_box((-1400, 690, 280), (X1-6, 750, 335))])
    # conducta de vacuum trece pe lângă colțul din spate: se dă la o parte cu cel mult 8 mm
    for k, p in enumerate(atlas.parts(1082)):
        v = atlas.data_of(p)[0].copy()
        d = np.linalg.norm(v-[X1, 748, 366], axis=1)
        if d.min() < 60:
            v[:, 2] += 7.5*np.exp(-(d/42)**2)
            atlas.parts(1082)[k] = atlas.place(p, v)
