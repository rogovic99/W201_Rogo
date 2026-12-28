"""Suporturile arcurilor din față (62/030:44): o singură presă, sudată pe lonjeron, cu brida pentru furtun și cabluri.

Forma vine din piesa nouă TrabHan 22371 (tablă de 1,7 mm) și din rpm-depot ART-000456, stânga: cupă deschisă în jos, cu gaură mare în plafon,
două aripi care se desfac spre lonjeron și se termină cu tălpi îndoite, iar deasupra o bridă punctată, cu un inel cu 12 colțuri și o placă cu fereastră.
Brida se vede montată, cu clemele în ea, în fotografia 17 a unui 190 E 2.5-16 Evolution I. Cupa rămâne pe axa arcului și la raza din V45;
celelalte cote sunt estimate din raportul lor cu diametrul cupei. Înlocuiește și poziția 1167, care arăta aceeași piesă a doua oară.
"""
import numpy as np
from base import module
from carenaj import DUST
from manifold3d import CrossSection, Manifold
from tabla import frame, plate, poly, ribbon, rounded_path

T = 1.7
X, Z, R = -1505., 440., 73.                                  # axa arcului 42 și raza cupei
TOP = 424.
_rail = module('lonjeron', 'v49')
HOLE = 38.
wall = lambda x: float(_rail.inner(x)+_rail.wide(x))+.4     # fața dinspre roată a lonjeronului
up = lambda s, y: s.transform([[1, 0, 0, 0], [0, 0, 1, y], [0, 1, 0, 0]])   # plan (x, z), înălțime pe Y


def lathe(profile, n=96):
    """Tablă rotită în jurul axei cupei; profilul este linia ei mijlocie (r, y)."""
    return ribbon(profile, T, 0).revolve(n).transform([[1, 0, 0, X], [0, 0, 1, 0], [0, 1, 0, Z]])


def cup():
    c, r = TOP-T/2, R-T/2
    return lathe(rounded_path([(HOLE+T/2, c-2.2), (HOLE+T/2+2, c), (r, c), (r, 374)], 9, 9))


REACH = 99.                                                  # de la axa cupei până la îndoitura tălpii, pe lungul mașinii


def skirt():
    """Peretele în U: partea dinspre roată a cupei, aripile tangente la ea, talpa fiecărei aripi și puntea orizontală dintre aripi și cupă."""
    r, z = R-T/2, wall(X)+T/2
    far = np.degrees(np.arccos(r/np.hypot(REACH, Z-z))-np.arctan2(Z-z, REACH))           # tangenta din îndoitură la cupă
    ring = [(X+r*np.cos(t), Z+r*np.sin(t)) for t in np.radians(np.linspace(far, 180-far, 44))]
    foot = lambda k: [(X+k*(REACH-4), wall(X+k*96)+7)]+[(X+k*d, wall(X+k*d)+T/2) for d in (REACH, 108, 118)]
    sheet = up(ribbon(foot(1)[::-1]+ring+foot(-1), T, 0).extrude(120), 310)
    out = Manifold()
    for k, low in ((1, 328), (-1, 346)):                     # în față lonjeronul este mai sus, deci talpa e mai scurtă
        side = poly([(520, 352), (490, 353), (440, 350), (400, low+3), (366, low), (366, 396), (398, 394), (425, 400), (450, 412), (520, 412)], 3)
        half = side.extrude(150).translate([0, 0, 0 if k > 0 else -150]).transform([[0, 0, 1, X], [0, 1, 0, 0], [1, 0, 0, 0]])
        out += sheet ^ half
    web = poly([(X-REACH+4, 380), (X+REACH-4, 380), ring[0], ring[-1]])-CrossSection.circle(r, 96).translate((X, Z))
    return out+up(web.extrude(T), 384)


def bracket():
    """Brida de pe plafon: sector punctat, inel cu 12 colțuri spre roată și placă cu fereastră, întoarsă în jos spre spate."""
    y = TOP
    t = 2.
    a = np.radians(np.linspace(-32, 104, 40))
    sector = [(X+(R-9)*np.cos(k), Z+(R-9)*np.sin(k)) for k in a]+[(X+(HOLE+3.5)*np.cos(k), Z+(HOLE+3.5)*np.sin(k)) for k in a[::-1]]
    s = up(poly(sector, 3).extrude(t), y-.05)
    for k in np.radians((8, 42, 76)):                        # urmele punctelor de sudură
        c = np.array([X+56*np.cos(k), y+t, Z+56*np.sin(k)])
        s -= Manifold.sphere(6, 24).translate((c[0], c[1]+5.2, c[2]))
    # placa: iese peste marginea cupei și coboară pe lângă ea
    x1 = X+R+7
    strip = ribbon(rounded_path([(X+52, y+t/2-.05), (x1, y+t/2-.05), (x1, y-50)], 5, 6), t, 0)
    s += strip.extrude(46).translate([0, 0, Z-30])
    cut = poly([(Z-44, y-60), (Z+30, y-60), (Z+30, y-51), (Z+16, y-51), (Z+10, y-41), (Z+10, y+10), (Z+40, y+10), (Z+40, y-70), (Z-44, y-70)], 0)
    s -= cut.extrude(8).transform([[0, 0, 1, x1-4], [0, 1, 0, 0], [1, 0, 0, 0]])
    s -= Manifold.cube((12, 20, 17), True).translate((x1, y-28, Z-8))
    # inelul: urechea se ridică din marginea sectorului
    k = np.radians(97)
    o = np.array([X+(R-17)*np.cos(k), y+22, Z+(R-17)*np.sin(k)])
    lug = CrossSection.circle(17, 48)+CrossSection([(-15, -23), (15, -23), (16.4, -4), (-16.4, -4)])
    # gaura este rotundă; cele 12 colțuri intră numai în jumătate din grosime (22371, vederea 3)
    hole = CrossSection.circle(12.1, 64)
    star = hole
    for q in range(3):
        star += CrossSection.square((19.6, 19.6), True).rotate(30*q)
    s += plate(lug-hole, t, o, (0, 0, 1), (0, 1, 0))
    s -= plate(star, t, o-np.array([.55*t, 0, 0]), (0, 0, 1), (0, 1, 0))
    return s


def parts():
    body = cup()+skirt()
    return {67: {DUST: [body, bracket()]}}


RIGHT = {67: 72}
