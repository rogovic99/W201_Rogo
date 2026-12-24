"""Nodul 1198: calculatorul ABS și suportul lui, după planșa 54/075 (5, 35, 38, 47).

Forma modulului vine din fotografiile 36544 (005 545 21 32, Bosch 0 265 101 018), iar a suportului din 42736 (201 546 17 43, varianta
vecină cu 201 546 15 43 din catalog). Catalogul spune „Bracket To Fire Wall”, iar desenul îl arată în stânga, în spatele turnului.
Lungimea de 160 mm a modulului și locul exact sunt estimate. Compartimentul înalt al suportului ține calculatorul injecției la motoarele
pe benzină; la diesel rămâne gol.
"""
import numpy as np
from shop import *
from footwell import solid

FACE = -974.
Z0, Z1 = 590., 726.                              # compartimentul înalt
P0, P1 = 561., 729.                              # buzunarul modulului
Y0, Y1 = 634., 772.
D = 46.                                          # adâncimea compartimentului
PLASTIC, CASE, CAST, LABEL, BRASS, STEEL_ = 185, 4, 232, 246, 117, 3


def b(x0, x1, y0, y1, z0, z1):
    return box((min(x0, x1), y0, z0), (max(x0, x1), y1, z1))


def holder():
    t = 2.4
    a, c = FACE, FACE-D                          # spatele și fața compartimentului
    # Rama din spate și cea din față, cu montanți și ferestre.
    body = b(a, c, Y0, Y1, Z0, Z1)-b(a-t, c+t, Y0-5, Y1+5, Z0+t, Z1-t)
    mid = (Z0+Z1)/2
    for z0, z1 in ((Z0+13, mid-7), (mid+7, Z1-13)):
        body -= b(a+5, c-5, Y0+22, Y1-34, z0, z1)
    body -= b(a-8, c+12, Y0+20, Y1-22, Z0-5, Z1+5)
    body += b(a, c, Y0, Y0+t, Z0, Z1)-b(a-9, c+9, Y0-5, Y0+9, Z0+12, Z1-12)
    # Urechile de sus, cu șuruburile în peretele despărțitor.
    screws = []
    for z in (Z0+14, Z1-14):
        body += b(a, a-9, Y1-14, Y1+9, z-10, z+10)-cylinder([a-30, Y1-2, z], [a+5, Y1-2, z], 3, n=20)
        screws.append(cylinder([a-9.2, Y1-2, z], [a-10.6, Y1-2, z], 7, n=28)+nut([a-10.4, Y1-2, z], [a-15, Y1-2, z], 9))
    for z in np.linspace(Z0+20, Z1-20, 4):       # nervurile fine de pe marginea de sus
        body += b(c, c-2.2, Y1-24, Y1-2, z-.8, z+.8)
    # Colțul înalt din dreapta fotografiei.
    body += hull([(c+x, y, Z1-e) for x in (0, -10) for y, e in ((Y1-30, 0), (Y1+6, 0), (Y1-30, 2.4), (Y1+6, 2.4))])
    # Buzunarul din față: podea, perete cu nervuri, capete.
    f = c-57                                     # fața dinspre motor
    top = Y0+92
    base = Y0+10
    body += b(c+1, f, base, base+t, P0, P1)-b(c-10, f+10, base-5, base+9, P0+14, P1-14)
    front = b(f, f+t, base, top, P0, P1)
    front -= b(f-5, f+5, top-34, top-26, P0+22, P0+34)
    body += front
    for z in np.linspace(P0+8, P1-8, 6):
        body += b(f, f-2, base, top-(0 if z > P0+30 else 40), z-1, z+1)
    for y in (base+1, base+30, top-2):
        body += b(f, f-2.4, y-1, y+1, P0, P1)
    body += b(c, f, base, top, P1-t, P1)+b(c, c-12, base, top, P0, P0+t)
    # Piciorul din mijloc.
    m = (P0+P1)/2+6
    leg = b(f, f-3, Y0-34, base+44, m-8, m+8)+b(f, f-7, Y0-34, base+44, m-8, m-6)+b(f, f-7, Y0-34, base+44, m+6, m+8)
    body += leg-cylinder([f-20, Y0-25, m], [f+20, Y0-25, m], 3, n=20)
    # Arcul lat de alamă care strânge modulul la capătul deschis.
    s = np.linspace(0, 1, 15)
    line = np.c_[c-3-51*s, 0*s, P0-1.5-7*np.sin(np.pi*s)]
    grid = lambda d: np.array([[(x, y, z+d) for y in np.linspace(base+34, base+48, 3)] for x, _, z in line])
    spring = solid(grid(0), grid(-1))
    return body, spring, screws


def module():
    """Cutia neagră cu nervuri, capacul turnat cu muchii, soclul cu 35 de contacte, urechile și clema."""
    c = FACE-D
    x0, x1 = c-4.5, c-52.5                       # grosimea capacului: 48
    y = Y0+13.6
    z0, z1 = P0+3, P0+163
    m = (x0+x1)/2
    r = lambda dx, dz, a, h: hull([(m+p*(24-dx-u), q, (z0+z1)/2+s*((z1-z0)/2-dz-v)) for p in (1, -1) for s in (1, -1) for u, v in ((0, 4), (4, 0)) for q in (a, h)])
    case = hull([(m+p*w, q, (z0+z1)/2+s*d) for p in (1, -1) for s in (1, -1) for q, w, d in ((y, 17, (z1-z0)/2-9), (y+50, 20, (z1-z0)/2-5))])
    case += r(1, 1, y+48, y+62)
    for q in np.linspace(-.36, .36, 5):          # rețeaua de pe fețele mari
        case += b(m-20.4, m+20.4, y+10, y+34, (z0+z1)/2+q*(z1-z0)-.8, (z0+z1)/2+q*(z1-z0)+.8)
    for h in (y+10, y+22, y+34):
        case += b(m-20.2, m+20.2, h-.8, h+.8, z0+18, z1-18)
    lid = r(0, 0, y+62, y+72)
    socket = hull([(m+p*8.5, q, (z0+z1)/2+4+s*d) for p in (1, -1) for s in (1, -1) for q in (y+70, y+86) for d in (45,)])
    well = b(m-6, m+6, y+73, y+90, (z0+z1)/2-37, (z0+z1)/2+45)
    lid += socket-well
    for s_, w in ((1, 4), (-1, 4)):              # cele două urechi din spate
        z = (z0+z1)/2+s_*42
        lid += b(x0-1, x0-4, y+70, y+100, z-9, z+9)-cylinder([x0-9, y+91, z], [x0+5, y+91, z], 3.4, n=20)
    lid += b(x0-1, x0-3.4, y+70, y+86, (z0+z1)/2-42, (z0+z1)/2+42)
    lid += hull([(m-11, y+q, (z0+z1)/2+4+d) for q, d in ((70, -30), (70, 30), (84, -14), (84, 20))]+[(m-13, y+q, (z0+z1)/2+4+d) for q, d in ((70, -30), (70, 30), (84, -14), (84, 20))])
    pins = [b(m+a-.7, m+a+.7, y+73, y+80, z-.9, z+.9) for a in (-3, 3) for z in np.linspace((z0+z1)/2-33, (z0+z1)/2+41, 17)]
    clip = b(m-7, m+7, y+72, y+73, z0+3, z0+20)+hull([(m+p*7, y+q, z0+d) for p in (1, -1) for q, d in ((72, 5), (73, 5), (90, 12), (90, 13))])
    screws = [cylinder([m+p*19, y+71.8, z], [m+p*19, y+73.4, z], 3, n=20) for p in (1, -1) for z in (z0+6, z1-6)]
    label = b(x1+3.4, x1+4.1, y+38, y+47, (z0+z1)/2-26, (z0+z1)/2+30)
    return case, lid, pins, [clip, *screws], label


def update(atlas, text):
    body, spring, screws = holder()
    case, lid, pins, clip, label = module()
    put(atlas, 1198, {PLASTIC: [body], CASE: [case], CAST: [lid], LABEL: [label], BRASS: [spring, *pins], STEEL_: clip+screws})
    text[1198] = 'Modul nou după 005 545 21 32, în suportul lui din stânga, pe peretele despărțitor (54/075)'
