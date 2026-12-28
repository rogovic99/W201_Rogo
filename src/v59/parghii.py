"""Pârghiile direcției trase spre interior: levierul casetei (385), levierul pendular (172), bara centrală, bieletele și amortizorul.

Până la V58 caseta părea cu 22–36 mm prea în exterior față de fotografia 04_1 a unui 190 E 2.5-16 Evolution I (thembmarket.com). Camera a fost
reconstituită din nou din bucșele brațelor, bridele barei stabilizatoare și un lagăr al ei, cu focale între 750 și 1300 px (imaginea are 1300 px):
  axul casetei 240–252 mm de axă, axul pendular 230–251; caseta din model are 244, deci stă bine;
  ochii barei centrale +240 și −202, ai bieletelor +273 și −238; roțile sunt ușor bracate, deci contează media: 221 și 255 mm;
  șurubul amortizorului de pe bară la +183, adică la 58 mm de ochiul stâng.
Greșite erau levierele: în model băteau spre exterior, iar în fotografie bat spre interior. Fotografia are motorul 102, dar lucrarea 15-7100 din
manual dă același loc al electromotorului pentru motoarele 102 și 602, deci spațiul este același. Focala rămâne necunoscută; cotele sunt estimate.
"""
import numpy as np
from base import module

directie = module('directie', 'v49')
from kit import cylinder
from shop import *

st = directie.steering
HUB, PLANE, at, up, cyl = st.HUB, st.PLANE, st.at, up, st.cyl
OUT = 255.                                                   # ochiul bieletei; al barei centrale vine din aceeași medie
IN = 221.
GAP = 42.                                                    # de la bara centrală la amortizor
_m = lambda z: z-st.END[2]-HUB[1]
EYES = [HUB+np.array([-np.sqrt(r*r-_m(z)**2), _m(z)]) for r, z in ((190., IN), (197., OUT))]
MEAN = np.arctan2(sum(e[1]-HUB[1] for e in EYES), sum(HUB[0]-e[0] for e in EYES))
AXIS = np.array([-np.cos(MEAN), np.sin(MEAN)])
c = lambda d, s: (*(HUB+d*AXIS), s)


def holes(z0, z1):
    return [cyl((*p, z0), (*p, z1), 7.9) for p in EYES]


def arm():
    """Levierul casetei, din V46, cu brațul îndreptat spre mijlocul celor doi ochi."""
    blade = st.beam([st.slab(c(d, s), w, t, MEAN) for d, s, w, t in ((8, 97, 23, 24), (40, 98, 20, 22), (72, 104, 17, 21), (104, 117, 16, 20), (140, 123, 16.5, 19), (172, PLANE, 21, 18))])
    a, b = EYES
    eyes = [up(disc(p, 19.5), PLANE-11, PLANE+11) for p in EYES]
    web = up(CrossSection.batch_hull([disc(a, 14), disc(b, 14), disc(HUB+160*AXIS, 15)]), PLANE-9, PLANE+9)
    beak = [Manifold.batch_hull([up(disc(p, 10), PLANE-8, PLANE+8), up(disc(p+d, 3), PLANE-6, PLANE+6)]) for p, d in ((a, np.array([-18., -11])), (b, np.array([-19., 9])))]
    hub = [cyl((*HUB, 83.5), (*HUB, 110.5), 25), rbox((-66, -44-18, 86), (-44, -44+18, 108), 5, 1)]
    s = st.cast(union([blade, *eyes, web, *beak, *hub]), 1.6, 2.2)
    return s-union([cyl((*HUB, 80), (*HUB, 114), 15.6), rbox((-72, -46, 80), (-40, -42, 114), .5, 1), cyl((-55, -70, 97), (-55, -10, 97), 5.2, n=24), *holes(PLANE-12, PLANE+12)])


def idler():
    blade = st.beam([st.slab(c(d, s), w, t, MEAN) for d, s, w, t in ((4, 109, 18, 20), (45, 110, 15, 18), (100, 118, 14, 17), (140, 123, 15, 17), (172, PLANE, 20, 17))])
    web = up(CrossSection.batch_hull([disc(EYES[0], 14), disc(EYES[1], 14), disc(HUB+160*AXIS, 15)]), PLANE-8.5, PLANE+8.5)
    s = union([blade, web, *(up(disc(p, 18.5), PLANE-11, PLANE+11) for p in EYES), cyl((*HUB, 98), (*HUB, 121), 20)])
    return {st.CASTING: [st.place(s-union([cyl((*HUB, 96), (*HUB, 123), 7.2), *holes(PLANE-12, PLANE+12)]))]}


def damper():
    """Rezervor de circa 37 mm, tub de 24 și cilindru de 26, din fotografie; cilindrul se oprește înaintea ochiului (în V49 îl depășea cu 26 mm)."""
    D = st.DAMPER
    p = lambda v: np.array([D['x'], D['y'], v], float)
    r, l = D['right'], D['left']
    tube = turned([(0, 8), (2, 14), (6, 18.5), (56, 18.5), (62, 14), (68, 12), (196, 12)], p(r+16), (0, 0, 1), 48)
    n = l-24-(r+206)
    body = turned([(0, 12), (2, 13), (n-6, 13), (n-2, 11), (n, 8)], p(r+206), (0, 0, 1), 48)
    eyes = [cylinder(p(v)-[0, 12, 0], p(v)+[0, 12, 0], 14.5, n=40)-cylinder(p(v)-[0, 13, 0], p(v)+[0, 13, 0], 11, n=32) for v in (r, l)]
    shaft = [cylinder(p(r+13.5), p(r+18), 8, n=24), cylinder(p(l-13.5), p(l-26), 8, n=24)]
    rubber = [cylinder(p(v)-[0, 12.6, 0], p(v)+[0, 12.6, 0], 10.8, n=32)-cylinder(p(v)-[0, 14, 0], p(v)+[0, 14, 0], 6.6, n=24) for v in (r, l)]
    return {236: [tube, body], st.BOLT: eyes+shaft, st.RUBBER: rubber}


def bracket(ear):
    """Tabla din dreapta: urechea vine cu amortizorul, talpa rămâne pe suportul brațului."""
    x, y, v = st.DAMPER['x'], st.DAMPER['y'], st.DAMPER['right']
    f = x+54-GAP
    s = shape([(x-17, v+16), (x+17, v+17), (f+62, v-34), (f+70, v-78), (f+30, v-80), (f+18, v-36), (x-17, v-17)], 7)-disc((x, v), 5.4)
    return {**ear, 235: [s.extrude(3.4).transform(np.array([[1, 0, 0, 0], [0, 0, 1, y+14.4], [0, 1, 0, 0]], float))]}


def parts():
    st.EYES, st.arm = EYES, arm
    st.DRAG, st.INNER = at(*EYES[0], PLANE+28), at(*EYES[1], PLANE-28)
    st.DAMPER = dict(directie.steering.DAMPER, x=st.DRAG[0]+GAP, left=IN-58)
    out = {385: st.gear()[385], 172: directie.flipped(idler()), **st.linkage(), 182: damper()}
    out[183] = bracket(out[183])
    for a, b in ((174, 178), (175, 179), (176, 180), (177, 181)):
        out[b] = directie.flipped(out[a])
    return out
