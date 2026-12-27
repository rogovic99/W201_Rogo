"""Rezervorul, 47/015: flanșa 26, inelele 29, 32 și 38, tampoanele 44 și 47; capul traductorului 23 refăcut la scară.

Flanșa vine din classicmercedesparts 30915 (A 201 471 05 21): disc, hexagon și alezaj în raport 390 : 215 : 185, filetul 0,75 din disc. Scara este dată de
cheia de 46 mm folosită la această flanșă. Traductorul vine din 53987, cu tubul de 34 mm păstrat din V48.
"""
import numpy as np
from bay import letters, rbox
from kit import A, cylinder, nut, turned, union
from tabla import *

BLACK, ALU, RUBBER, FOAM = 2, 200, 14, 143
C = A(1335, 0, 200)
AF, DISC, BORE, THREAD = 46., 41.7, 19.8, 31.3


def ring_text(text, r, start, size, y):
    out = []
    for k, ch in enumerate(text):
        if ch == ' ':
            continue
        q = np.radians(start-k*size*.86/r*57.3)
        d, t = A(np.cos(q), 0, -np.sin(q)), A(np.sin(q), 0, np.cos(q))
        out.append(letters(ch, frame(C+A(0, y, 0)+d*r, t, d), size, .35, .14))
    return union(out)


def flange(y):
    """`y` este fața de așezare a discului; filetul coboară în gâtul rezervorului."""
    body = turned([(-14, BORE), (-14, 25.2), (-11.6, 25.2), (-11.6, 29), (-14, 29), (-14, THREAD-1.2), (-12.6, THREAD-.2)]
                  + [(h, THREAD-(1.1 if k % 2 else 0)) for k, h in enumerate(np.arange(-12, -2.6, .75))]
                  + [(-2.4, THREAD-1.4), (0, THREAD-1.4), (0, 36), (.6, 36), (.6, DISC-.6), (1.4, DISC), (4.6, DISC), (6.2, DISC-1.6), (7.2, 27), (7.2, BORE)], C+A(0, y, 0), (0, 1, 0), 96)
    hexa = nut(C+A(0, y+6.8, 0), C+A(0, y+14.4, 0), AF, BORE)
    bright = nut(C+A(0, y+14.4, 0), C+A(0, y+14.9, 0), AF-.8, BORE)
    text = ring_text('201 471 05 21', 32, 128, 4.4, y+6.9)
    return {BLACK: [body+hexa+text], ALU: [bright]}


def torus(c, r, wire, axis=(0, 1, 0), n=72):
    q = np.linspace(0, 2*np.pi, 17)
    return turned([(wire*np.sin(a), r+wire*np.cos(a)) for a in q], c, axis, n)


def parts(seat=860.4):
    out = {994: flange(seat)}
    out[993] = {RUBBER: [torus(C+A(0, seat-13.8, 0), 27.1, 1.9), turned([(-.2, 32), (-.2, 40.4), (-1.9, 40.4), (-1.9, 32)], C+A(0, seat, 0), (0, 1, 0), 72)]}
    # traductorul 53987: tub de aluminiu, colivie portocalie înclinată, cap alb de 48 mm cu trei pini
    tube = cylinder(C+A(0, 664, 0), C+A(0, 838, 0), 17, n=48)-cylinder(C+A(0, 700, 0), C+A(0, 846, 0), 15.6, n=40)
    foot = cylinder(C+A(0, 660, 0), C+A(0, 668, 0), 18, n=48)
    for q in np.arange(12)*np.pi/6:
        foot -= cylinder(C+A((6 if q % 1 > .5 else 11)*np.cos(q), 650, 11*np.sin(q)), C+A((6 if q % 1 > .5 else 11)*np.cos(q), 664, 11*np.sin(q)), 2.1, n=12)
    top = seat-16.4
    cage = turned([(832, 17.1), (832, 18.4), (839, 18.4), (839, 8), (838, 8), (838, 17.1)], C, (0, 1, 0), 48)
    cage += union([rbox(C+A(-1.3, 838, -17), C+A(1.3, top, 17), .8, 0), rbox(C+A(-17, 838, -1.3), C+A(17, top, 1.3), .8, 2)])
    cap = turned([(top-1, 2), (top-1, 24), (top+1.6, 24), (top+1.6, 18.6), (top+4, 17.6), (top+4, 2)], C, (0, 1, 0), 64)
    pins = [cylinder(C+A(8*np.cos(q), top+2, 8*np.sin(q)), C+A(8*np.cos(q), top+22, 8*np.sin(q)), 2, 1.7, 16) for q in (.5, 2.6, 4.7)]
    sleeves = union([cylinder(C+A(8*np.cos(q), top+2, 8*np.sin(q)), C+A(8*np.cos(q), top+9, 8*np.sin(q)), 3.6, 3.1, 20) for q in (.5, 2.6, 4.7)])
    out[995] = {250: [cap+sleeves], 281: [cage], 233: [tube], 4: [foot], 200: pins}
    out[998] = {RUBBER: [torus(A(1531, 529.6, 255), 14.3, 1.9)]}
    out.update(_pads)
    return out


def before(atlas):
    """Tampoanele se așază pe suprafața rezervorului refăcut în V48."""
    pads = {}
    pads[989] = {FOAM: [front(atlas)]}
    pads[990] = {RUBBER: [bottom(atlas, z, h) for z, h in ((-305, 14), (0, 8.4), (305, 14))]}
    global _pads
    _pads = pads


_pads = {}


def verts(atlas, i=988):
    return np.vstack([atlas.data_of(p)[0] for p in atlas.parts(i)])


def front(atlas):
    """Banda de spumă 44, lipită pe nervurile feței din față: 600 × 76 × 11 mm, după raportul din planșă."""
    v = verts(atlas)
    y0, y1 = 742, 818
    k = (v[:, 1] > y0-6) & (v[:, 1] < y1+6) & (np.abs(v[:, 2]) < 300)
    x = v[k, 0].min()
    return rbox([x-11.2, y0, -300], [x-.2, y1, 300], 2.4, 2)


def bottom(atlas, z, h):
    """Tamponul 47, 126 475 00 20: placă de cauciuc de 105 × 45 × 14 mm sub fundul rezervorului; cel din mijloc este turtit pe capacele 959."""
    v = verts(atlas)
    k = (np.abs(v[:, 2]-z) < 60) & (v[:, 0] > 1300) & (v[:, 0] < 1372)
    y = v[k, 1].min()
    return rbox([1308, y-.3-h, z-52], [1353, y-.3, z+52], 3, 1)
