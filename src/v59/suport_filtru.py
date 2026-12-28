"""Suporții filtrului de aer (658): două table presate sub galeria de admisie, cu câte două inele de cauciuc.

25283 (Classic Mercedes Parts, cinci vederi), de la un 190 D din 1991: A 601 094 07 41 și A 601 094 08 41, cu inelele A 601 094 02 22. Tablă neagră cu
mijlocul coborât și împins printr-un prag, buză pe latura concavă, câte o ureche cu gaură lângă fiecare inel. Galeria demontată 25388, tot de la un 190 D
din 1991 (602 141 02 01), are tălpi cu gaură între tuburi. Un ghid PeachParts pentru OM601 spune că filtrul se scoate cu patru piulițe de 10 mm, câte
două pe fiecare parte. De aici montajul, care este dedus și nu apare în nicio fotografie: urechile sub puntea galeriei, tabla pe sub tub, inelele pe
patru prezoane ale carcasei. Distanțierele și toate cotele sunt estimate. Suportul turnat 25376 (A 601 094 13 41) nu are loc confirmat și nu este pus.
"""
import numpy as np
from kit import A, ease, mesh, sheet, union, unit
from manifold3d import CrossSection, JoinType, OpType
from raza import Rays
from bay import turned
from tabla import cylinder, nut, poly

BLACK, RUBBER, STEEL, ZINC = 2, 14, 3, 18
Z, T = 221., 2.4                                             # fața dinspre filtru a tablei
STEP = 5.                                                    # pragul mijlocului, spre motor
PAIRS = (-1600., -1520.), (-1440.5, -1361.5)              # golurile de lângă tuburile 2 și 4: 08 41 și 07 41
EAR = 210.                                                   # z-ul șurubului din puntea galeriei
WALL_Y, WALL_Z, SLOPE = 656., 240., 71.5/72                   # fața înclinată a carcasei, din v56/filtru.py


def web(rays, x, z):
    """Fața de jos a punții dintre tuburi."""
    return [y for y in rays.all(x, z) if y < 780][0]


def bracket(rays, ends):
    rings = []
    for x in ends:
        top = web(rays, x, EAR)
        rings.append((x, min(top-33, 712.), top))
    (xa, ya, ta), (xb, yb, tb) = rings
    low = min(ya, yb)-9
    outline = [(xa-15, ya+2), (xa-13, ta-9), (xa+13, ta-9), (xa+15, ya-4), (xa+27, low+2), (xb-27, low+2), (xb-15, yb-4), (xb-13, tb-9), (xb+13, tb-9),
               (xb+15, yb+2), (xb+11, yb-15), (xb-12, low-25), (xa+12, low-25), (xa-11, ya-15)]
    c = poly(outline, 8.)
    relief = lambda u, v, d=0.: Z-d-STEP*ease(xa+15, xa+22, u)*(1-ease(xb-22, xb-15, u))
    holes = CrossSection.batch_boolean([CrossSection.circle(9.6, 40).translate(r[:2]) for r in rings], OpType.Add)
    concave = poly([(xa+12, ta-9), (xa+12, low-9), (xb-12, low-9), (xb-12, tb-9), (xb-12, 800), (xa+12, 800)])
    lip = (c-c.offset(-T, JoinType.Round, 2, 32)) ^ concave    # buza de pe latura concavă, întoarsă spre motor
    black = [sheet(c-holes, lambda u, v: relief(u, v, T/2), T, 3.), sheet(lip, lambda u, v: relief(u, v, 3.), 6., 3.)]
    rubber, steel, zinc = [], [], []
    for x, y, top in rings:
        d = unit(A(0, web(rays, x, Z-1)-web(rays, x, EAR-9), Z-1-(EAR-9)))        # urechea urmează fața înclinată a punții
        n = np.cross(d, A(1, 0, 0))
        n *= np.sign(n[1])
        p = A(x, top, EAR)-n*.05
        side = np.cross(d, n)
        foot = CrossSection.square((24, 26)).translate((-12, 0))+CrossSection.circle(12, 40)
        tab = (foot-CrossSection.circle(3.4, 24)).extrude(T).transform(np.c_[side, d, n, p-n*T])
        neck = CrossSection.square((24, 40)).translate((x-12, top-14)).extrude(T).translate([0, 0, Z-T])
        black += [tab.trim_by_plane((0, 0, -1), -Z), neck.trim_by_plane(tuple(-n), float(-n@p))]
        zinc.append(nut(p-n*(T+6), p-n*(T+1.4), 10)+cylinder(p-n*(T+1.5), p-n*T, 6.5, n=30)+cylinder(p-n*(T+1), p+n*8, 2.95, n=18))
        q = Z-T/2                                             # inelul are buze pe ambele fețe ale tablei
        rubber.append(turned([(-5, 7), (-5, 10.6), (-4, 11.6), (-T/2, 11.6), (-T/2, 9.5), (T/2, 9.5), (T/2, 11.6), (5, 11.6), (6.5, 10.4), (6.5, 7)], (x, y, q), (0, 0, 1), 48))
        wall = WALL_Z+(y-WALL_Y)*SLOPE                       # bucșa, șaiba și distanțierul până la peretele înclinat al carcasei
        post = cylinder((x, y, q-5.4), (x, y, q+6.6), 6.95, n=36)+cylinder((x, y, q+6.5), (x, y, q+8.5), 9.6, n=36)
        post += cylinder((x, y, q+8), (x, y, wall+16), 5, n=32)+cylinder((x, y, wall-20), (x, y, wall+16), 5, 9.6, 32)
        m = unit(A(0, 1, -1/SLOPE))
        steel.append(post.trim_by_plane(tuple(m), float(m@A(x, y, wall-.03))))
        zinc.append(cylinder((x, y, q-7), (x, y, q-5.4), 9, n=36)+nut((x, y, q-12), (x, y, q-6.9), 10)+cylinder((x, y, q-14.5), (x, y, q-5), 2.95, n=18))
    return union(black), rubber, steel, zinc


def parts():
    return {}


def patch(atlas):
    rays = Rays(atlas, (820,), 1)
    out = {BLACK: [], RUBBER: [], STEEL: [], ZINC: []}
    for ends in PAIRS:
        body, rubber, steel, zinc = bracket(rays, ends)
        out[BLACK].append(body)
        out[RUBBER] += rubber
        out[STEEL] += steel
        out[ZINC] += zinc
    atlas.parts(658)[:] = [atlas.primitive(m, *mesh(union(s), 32)) for m, s in out.items()]
