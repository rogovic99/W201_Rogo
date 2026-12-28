"""Suporții motorului (1116) și scutul termic (1117).

Brațele: A 601 223 30 04, dreapta (53447, Classic Mercedes Parts, zece vederi; încă o bucată la 6794). Piesa vine de la un S124 E 220. Codurile
601 223 14 04, 16 04, 29 04 și 30 04 sunt date ca echivalente pentru dieselul 602, dar nu am fotografia celui montat din fabrică pe 190 D.
Forma: talpă dreptunghiulară cu patru găuri, corn gol cu creastă pe flancuri, vârf cu inel, pană și crestătură, locaș frezat pentru șurub.
Brațul din stânga (601 223 15 04, 25 04, 28 04) nu are fotografie: are aceeași construcție, coborâtă până la tamponul lui.
Scutul: 25327, de la un 190 D din 1991, și planșa 24/015, unde stă între braț și tampon, cu pereții în jos. Fanta lui prinde pana inelului.
Cotele sunt măsurate în fotografii față de găurile M10 și sunt estimate; tampoanele vin neschimbate din V45.
"""
import numpy as np
from base import module
from bay import turned
from kit import A, cylinder, nut, union
from manifold3d import Manifold

old = module('mounts', 'v45')
from engine import body, tilted

CX, CZ = old.CX, old.CZ
ALU, RUBBER, STEEL, SHEET = 232, 14, 3, 153
WALL, FOOT = 114.4, 10.                                      # peretele prelucrat al blocului și grosimea tălpii
MID, WIDE = -1504.5, 59.                                    # talpa stă cu 28 mm mai în față decât tamponul, la 9 mm de electromotor
LOW, HIGH = 339., 433.
HOLES = [(MID+e*(WIDE-9.5), y) for e in (-1, 1) for y in (LOW+9.5, HIGH-9.5)]
PAD = {1: 303., -1: 307.2}                                   # în dreapta brațul stă pe scut
SEAT = 15.                                                   # grosimea sub capul șurubului


def ball(p, r=4.):
    return Manifold.sphere(r, 20).translate(tuple(p))


def hull(parts):
    return Manifold.batch_hull(list(parts))


def horn(s, d=0.):
    """Corpul brațului; `d` îl micșorează pentru golul turnat."""
    r = 5.
    z = WALL+FOOT-3 if not d else WALL-6
    top, low = HIGH-9-d-r, LOW+7+d+r
    crest = low+.52*(top-low)
    a, b, c = 37-d, WIDE-8-d-r, 27-d                         # jumătățile de lățime: sus, la creastă, jos
    ring = [(MID+e*w, y) for e in (-1, 1) for w, y in ((a, top), (b, crest+9), (b, crest-9), (c, low))]
    foot = [ball(body((x, y, s*z)), r) for x, y in ring]
    y = PAD[s]
    if d:                                                    # golul se oprește înaintea tamponului
        tip = [ball((CX+e*9, y+11+k, s*(CZ-41)), 4) for e in (-1, 1) for k in (0, 5)]
    else:
        tip = [cylinder((CX, y, s*CZ), (CX, y+13, s*CZ), 23.4, n=64), cylinder((CX, y+12.9, s*CZ), (CX, y+24, s*CZ), 23.4, 18, 64)]
    return hull(foot+tip)


def arm(s):
    z0, z1 = s*WALL, s*(WALL+FOOT)
    slab = hull([tilted(cylinder((x, y, z0), (x, y, z), r, n=36)) for x, y in ((MID+e*(WIDE-9), q) for e in (-1, 1) for q in (LOW+9, HIGH-9))
                 for z, r in ((z1-s*1.2, 9), (z1, 7.8))])
    wells = union([tilted(cylinder((x, y, z1), (x, y, s*(WALL+75)), 12, 15, 36)) for x, y in HOLES])
    bumps = union([tilted(cylinder((x, y, z0-s), (x, y, s*(WALL+75)), 16, 19, 36)) for x, y in HOLES])       # peretele ocolește capetele șuruburilor și în interior
    cast = slab+(horn(s)-wells)
    cast -= horn(s, 6.)-bumps
    rim = hull([tilted(cylinder((x, y, z0-s), (x, y, z0+s*FOOT*.6), 6, n=20)) for x in (MID-WIDE+13, MID+WIDE-13) for y in (LOW+13, HIGH-13)])
    cast -= rim-bumps
    y, z = PAD[s], s*CZ
    P = lambda h, r, n=48: cylinder((CX, y+h[0], z), (CX, y+h[1], z), r, n=n)
    cast -= P((-9, 0), 60)                                   # fața de jos este plană, prelucrată
    cast -= P((SEAT, 60), 13.5)                              # locașul șurubului
    # inelul de centrare, butucul și cele două canale în arc de pe fața de jos
    drop = PAD[s]-(300.8 if s > 0 else 302.2)
    cast -= P((-1, 2.6), 17)-P((-2, 4), 10.4)
    cast += P((-drop, 3), 10)
    for e in (-1, 1):
        cast += (P((0, 3), 15.4)-P((-1, 4), 12.6)) ^ hull([Manifold.cube((14, 8, 24), True).translate((CX+e*11, y+1, z))])
    key = Manifold.cube((5, 6.5, 9), True).translate((CX, y-.4, z-s*24.5))
    cast += key
    cast -= Manifold.cube((5.4, 60, 9), True).translate((CX+3, y+10, z+s*23))                               # crestătura din vârf
    cast -= cylinder((CX, y-20, z), (CX, y+40, z), 5.3, n=28)
    for x, q in HOLES:
        cast -= tilted(cylinder((x, q, z0-s*3), (x, q, z1+s*3), 5.4, n=28))
    if s < 0:                                                # bosajul filetat de pe fața de sus a piesei din dreapta
        t = .37
        c = body((MID+6, HIGH-10, z1))*(1-t)+A(CX, y+22, z)*t
        up = body((0, 1, 0))-body((0, 0, 0))
        cast += cylinder(c-up*8, c+up*9, 8.2, 7, 32)
        cast -= cylinder(c-up*3, c+up*20, 3.4, n=20)
    bolts = [cylinder((CX, y+SEAT, z), (CX, y+SEAT+2.2, z), 11, n=36), nut((CX, y+SEAT+2, z), (CX, y+SEAT+9, z), 17), cylinder((CX, 292, z), (CX, y+SEAT+1, z), 4.9, n=24)]
    for x, q in HOLES:
        w = z1
        bolts.append(tilted(cylinder((x, q, w), (x, q, w+s*1.8), 10, n=32)+nut((x, q, w+s*1.7), (x, q, w+s*8), 15)+cylinder((x, q, z0+s*.4), (x, q, w+s), 4.9, n=24)))
    return cast, bolts


TOPY, STEP, T = 307., 5., 1.5


def shield():
    """Umbrelă ambutisată: podeaua de lângă gaură, semidiscul mai jos cu 5 mm și pereții; partea deschisă este spre exterior."""
    def bulk(d):
        w, y = .7*d/T, d
        far = -80 if d else -38
        line = lambda s, h, y: [(CX+e*h, y, -CZ+s) for e in (-1, 1)]
        disc = lambda r, y: [(CX+r*np.sin(t), y, -CZ+18+r*np.cos(t)) for t in np.linspace(-np.pi/2, np.pi/2, 40)]
        flat = [(-80 if d else -27, 25-w, TOPY-y), (15.5-w, 25-w, TOPY-y)]
        low = TOPY-STEP-y
        base = 273-(6 if d else 0)
        rim = 55-w+(5.3 if d else 0)
        a = [p for s, h, q in flat for p in line(s, h, q)]+line(far, rim, base)+line(20, rim, base)+line(20.5-w, 29.4-w, low)
        b = line(18, 29.4-w, low)+disc(29.4-w, low)+disc(rim, base)
        return Manifold.hull_points(a)+Manifold.hull_points(b)
    out = bulk(0)-bulk(T)
    o, up = (CX, 0, -CZ), (0, 1, 0)
    out -= cylinder((CX, 300, -CZ), (CX, 312, -CZ), 15.5, n=48)
    cup = turned([(300.7, .5), (300.7, 9.6), (305.5, 14.6), (305.5, 16.6), (307, 16.6), (307, 15.4), (302.2, 10.4), (302.2, .5)], o, up, 56)
    out += cup-cylinder((CX, 290, -CZ), (CX, 320, -CZ), 5.6, n=28)
    # muchia dinspre exterior are o buză scurtă, întoarsă în jos
    lip = Manifold.hull_points([(CX+e*24, q, -CZ-27+k) for e in (-1, 1) for q in (TOPY, TOPY-1.5) for k in (0, 1)]+[(CX+e*24, TOPY-4.5, -CZ-29+k) for e in (-1, 1) for k in (0, 1)])
    out += lip
    return out-Manifold.cube((6.6, 30, 13), True).translate((CX, 300, -CZ+24.5))


def parts():
    cast, soft, steel = [], [], []
    for s in (1, -1):
        can, rubber, cap = old.cushion(s*CZ)
        body_, bolts = arm(s)
        cast += [body_, cap]
        soft.append(rubber)
        steel += [can]+bolts
    return {1116: {ALU: cast, RUBBER: soft, STEEL: steel}, 1117: {SHEET: [shield()]}}
