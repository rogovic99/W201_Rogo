"""Panourile de sub faruri (88/015:86) și garniturile dintre far și pasajul roții (68/055:41).

147 purta până acum codul 88/030:29, care este învelișul întreg al barei. Fotografiile classicmercedesparts 36519 și 54093 arată un profil în U cu două
cârlige la capătul dinspre grilă, o ureche coborâtă cu gaură dreptunghiulară la capătul dinspre aripă și un tampon prins pe marginea de sus.
Garniturile 68/055:41 apar doar în planșă; forma lor este estimată.
"""
import numpy as np
from forms import screw
from kit import A, both, cylinder, frame, unit
from noduri import ID
from profil import swept
from solid import box
from tabla import poly, ribbon

PAINT, RUBBER, ZINC, FOAM = 15, 210, 233, 159
FACE = np.array([(345, -2094.6), (370, -2091), (420, -2083), (480, -2073), (540, -2061), (600, -2047), (650, -2034.6), (692, -2024.4)])     # fața din V31 (z, x)
SEAL = np.array([(340, -2085), (370, -2080), (420, -2072), (480, -2062), (540, -2051), (600, -2038), (650, -2027), (695, -2017)])           # garnitura 649
LOW, HIGH = 543.4, 563.4


def face(z):
    return np.interp(z, FACE[:, 0], FACE[:, 1])


def seal(z):
    return np.interp(z, SEAL[:, 0], SEAL[:, 1])


def line(f, a, b, step=12):
    return [(f(z), 0, z) for z in np.linspace(a, b, max(int((b-a)/step), 1)+1)]


def panel():
    u = ribbon([(12, LOW+1), (1, LOW+1), (1, HIGH-1), (12, HIGH-1)], 2, 2.4)
    s = swept(u, line(face, 357, 664))
    # treapta spre urechea din spate și urechea cu gaură dreptunghiulară
    s += swept(poly([(0, LOW), (2, LOW), (2, HIGH), (0, HIGH)]), [(face(662), 0, 662), (seal(671)-2.6, 0, 671)], step=3)
    lug = swept(poly([(0, LOW+1.4), (1.8, LOW+1.4), (1.8, HIGH-.6), (0, HIGH-.6)]), line(lambda z: seal(z)-2.6, 669.6, 690.5, 6))
    s += lug-box((-2060, 549.5, 676.5), (-1990, 558.3, 686))
    s -= swept(poly([(-.7, 530), (30, 530), (30, 580), (-.7, 580)]), line(seal, 350, 695))
    # cârligele de la capătul dinspre grilă
    for y0, y1, t in ((LOW, LOW+1.8, -1), (HIGH-1.8, HIGH, 1)):
        hook = poly([(346, 2.4), (360, 2.4), (360, 9.6), (349.6, 9.6), (349.6, 8), (346, 8)], .5).extrude(y1-y0)
        m = np.array([[0, 1, 0, face(352)], [0, 0, 1, y0], [1, 0, 0, 0]], float)
        s += hook.transform(m)
    return both({PAINT: [s]})


def pads():
    """Tamponul de spumă de pe marginea de sus și șurubul urechii."""
    z = 640
    c = A(face(z)+3.4, HIGH, z)
    u = unit(A(face(z+15)-face(z-15), 0, 30))
    s = (box((-13, -5, -2.6), (13, 4, 2.6))-box((-14, -6, -1), (14, .1, 1.2))-box((-14, -9, -4), (14, -1.6, 0))).transform(np.c_[u, A(0, 1, 0), np.cross(u, A(0, 1, 0)), c])
    s = s-swept(ribbon([(12, LOW+1), (1, LOW+1), (1, HIGH-1), (12, HIGH-1)], 2.1, 2.4), line(face, 600, 664))
    q = A(seal(681)-2.6, 553.9, 681)
    d = unit(A(-1, 0, -.24))
    bolt = screw(q-d*.2, d, 7, 3.4, 1.6, 2.6)+cylinder(q-d*.2, q+d*.8, 8.4, n=32)
    return both({FOAM: [s], ZINC: [bolt]})


def parts():
    return {147: panel(), ID['prinderi_panou']: pads(), ID['garn_pasaj']: strips()}


def strips():
    """Fâșie de cauciuc între marginea din față a pasajului roții și carcasa farului: cap rotunjit, talpă îndoită jos, două nituri pe tablă."""
    front = lambda y: -1893.5+(y-610)*.31
    c = poly([(front(592), 592), (-1833, 592), (-1833, 744), (-1840, 753), (front(750), 750)], 4)-poly([(-1900, 605), (-1840.5, 605), (-1840.5, 679), (-1900, 679)], 6)        # fereastra mufei farului
    s = c.extrude(2.4).translate([0, 0, 648])
    lip = poly([(front(y)+d, y) for y, d in ((596, 0), (742, 0), (742, 3.2), (596, 3.2))], 1.2).extrude(4.4).translate([0, 0, 646.6])-box((-1900, 603, 640), (-1840.5, 681, 660))          # buza îngroșată dinspre far
    foot = box((-1886, 592, 648.6), (-1850, 594.4, 662))
    rivets = [cylinder((-1839.4, y, 647), (-1839.4, y, 652.8), 2, n=16)+cylinder((-1839.4, y, 646.4), (-1839.4, y, 648.2), 3.4, 4.6, 24)+cylinder((-1839.4, y, 652.3), (-1839.4, y, 653.6), 3.6, 2.8, 20) for y in (622, 716)]
    return both({RUBBER: [s+lip+foot], ZINC: rivets})
