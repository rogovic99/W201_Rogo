"""Direcția la locul ei: caseta, levierele, barele, axul de jos, trecerea prin peretele despărțitor și furtunurile hidraulice.

Surse: fotografiile de dedesubt 04_1, 04_21 și 04_22 ale unui 190 E 2.5-16 Evolution I (thembmarket.com), planșele 46/030, 46/075 și 46/120.
Din fotografie: ochii bieletelor la 241–277 mm de axă (media 259), ochii barei centrale la 211–247 (media 229), axul de ieșire la 214–219,
amortizorul între 185 (stânga) și 258 mm (dreapta). Caseta se prinde de peretele lonjeronului, la 340 mm. Mutarea ei cu 70 mm spre motor
pune ochii la 295 și 251 mm. Rămân cu 22–36 mm mai în exterior decât în fotografie, fiindcă electromotorul dieselului ajunge la 206 mm de axă.
Axul de sus al coloanei rămâne cum era; axul de jos coboară pieziș spre casetă, din articulația elastică. Unghiul lui este estimat.
"""
import numpy as np
from base import module
from kit import *
from shop import *
import lonjeron

steering = module('steering', 'v46')
column = module('column', 'v46')
MOVE = -70.
steering.END = column.point(805)
steering.END[2] = 358+MOVE
steering.FACE = float(lonjeron.inner(-1300))-steering.END[2]-.3
at_, S_, PLANE, EYES, HUB = steering.at, steering.S, steering.PLANE, steering.EYES, steering.HUB
steering.DRAG, steering.INNER = at_(*EYES[0], PLANE+28), at_(*EYES[1], PLANE-28)
steering.OUTER = A(-1285, 240, 600)
steering.DAMPER = dict(x=steering.DRAG[0]+54, y=213., left=186., right=-258.)


# ---------------------------------------------------------------- axul de jos
JOINT = 427.
low = module('column', 'v46', 'coloana_jos')
J = column.point(JOINT)
C = steering.END+steering.A*4                                # mijlocul cuplajului de la casetă
low.D = unit(C-J)
low.SEAT = J-low.D*JOINT
low.SIDE = unit(A(0, 0, 1)-low.D*low.D[2])
low.UP = np.cross(low.SIDE, low.D)
low.UP = low.UP*np.sign(low.UP[1])


def coupling(origin, d, turn, back, forward):
    """Cuplaj elastic frânt: fiecare furcă stă pe axa ei, discul pe bisectoare."""
    top = np.linalg.norm(origin-J) < 5
    dn, df = (column.D, low.D) if top else (low.D, -steering.A)
    move = lambda s, *ms: [s := s.transform(m) for m in ms][-1]
    lift = np.c_[np.eye(3), [0, 0, -7.2]]
    flip_, quarter = np.array([[1, 0, 0, 0], [0, -1, 0, 0], [0, 0, -1, 0]], float), np.array([[0, -1, 0, 0], [1, 0, 0, 0], [0, 0, 1, 0]], float)
    fm, fn, ff = (column.disc_coupling(origin, q, turn) for q in (unit(dn+df), dn, df))
    each = lambda q, *ms: [move(p, *ms) for p in q] if isinstance(q, list) else move(q, *ms)
    n = [each(q, lift, fn) for q in column.yoke(*back)]
    f = [each(q, lift, flip_, quarter, ff) for q in column.yoke(*forward)]
    hole = up(joined([disc(p, 5.3) for p in ((21, 0), (-21, 0), (0, 21), (0, -21))]), -12, 12)
    return (column.rubber_disc(-5.7, 5.7)-hole).transform(fm), n, f


low.coupling = coupling
import sys
WALL = A(-1058, 540, 0)                                      # un punct pe fața bosajului, perpendiculară pe axul de sus
_s = ((WALL-low.SEAT)[:2]@column.D[:2])/(low.D[:2]@column.D[:2])
HOLE = low.SEAT+low.D*_s                                     # unde trece axul prin perete
_k = (WALL-column.SEAT)[:2]@column.D[:2]/(column.D[:2]@column.D[:2])
_t = (HOLE-column.SEAT)@column.D
SHIFT = HOLE[2]-column.point(_t)[2]


def boot(s):
    """Buza burdufului stă pe perete, gâtul pe ax: cauciucul se îndoaie între ele."""
    R = fata_turn(low.D, column.D)

    def warp(v):
        v = np.array(v, float)
        v = v+low.D*(_s-_k)
        t = (v-low.SEAT)@low.D
        w = 1-ease(684, 724, t)
        c = low.SEAT+low.D*_s
        return v+w[:, None]*(((v-c)@R.T+c)-v)
    return s.warp_batch(warp)


fata_turn = lonjeron.fata.turnto


def shaft():
    keep = sys.modules.get('steering')
    sys.modules['steering'] = steering                       # canelurile axului folosesc modulul din V46
    try:
        out = low.build(steering.A, steering.END)
    finally:
        if keep is not None:
            sys.modules['steering'] = keep
        else:
            sys.modules.pop('steering')
    out[435] = {**out[435], low.RUBBER: [boot(q) for q in out[435][low.RUBBER]]}
    return {i: out[i] for i in (433, 434, 435, 436, 394)}


# ---------------------------------------------------------------- levierul pendular
def idler():
    """Levierul pendular, oglinda celui de la casetă; suportul lui ambutisat ajunge la peretele lonjeronului."""
    st, F_ = steering, steering.FACE
    lever, holder, bush = st.idler()
    cyl = st.cyl
    tube = cyl((*HUB, 132), (*HUB, 178), 23)-cyl((*HUB, 131), (*HUB, 179), 20.6)
    wall = [up(shape([(-85-27, -44), (-85-42, F_-1), (-85+42, F_-1), (-85+27, -44)], 3)+disc(HUB, 27), z0, z1) for z0, z1 in ((136, 139), (171, 174))]
    back = rbox((-130, F_-2.8, 122), (-40, F_, 188), 4, 1)
    body = union([tube, *wall, back])-cyl((*HUB, 130), (*HUB, 180), 20.6)
    screws = [bolt((u, F_-3, s_), (0, -1, 0), 13, 6, 12, 4, 9) for u, s_ in ((-119, 129), (-51, 129), (-119, 181), (-51, 181))]
    place = st.place
    return lever, {BLACKST: [place(body)], st.BOLT: [*holder[st.BOLT][:2], *map(place, screws)], ZINC: holder[ZINC]}, bush


# ---------------------------------------------------------------- furtunurile și tabla de lângă casetă
SIDEWAYS = {396: -34., 399: -37., 401: -35.5, 395: -34., 400: -37.}


def hoses():
    """397 și 398: de la racordurile casetei la capetele conductelor mutate lângă lonjeron."""
    d = steering.A*steering.PORT_AXIS[0]+steering.M*steering.PORT_AXIS[1]+steering.S*steering.PORT_AXIS[2]
    out = {}
    for i, base, start, back, mids in ((398, steering.PORTS[0], [-1430, 437.5, 361+SIDEWAYS[399]], 22, [(-1378, 455, 284), (-1400, 440, 301)]),
                                       (397, steering.PORTS[1], [-1440, 440, 320+SIDEWAYS[396]], 36, [(-1378, 510, 303), (-1402, 514, 296), (-1430, 474, 286)])):
        p = at_(*base)+d*back
        tail = A(-34, 10, 0) if i == 397 else A(-16, -2, 0)
        q = p+d*28+tail
        steel = sweep(smooth_path(np.array([p-d, p+d*14, p+d*24+tail*.24, q]), 3, 12), circle(4.8 if i == 397 else 6, 18))
        hose = sweep(smooth_path(np.array([q+[12, -4, 0], q+[-8, 3, 0], *mids, start]), 4, 18), circle(8.4 if i == 397 else 9.4, 20))
        cuff = cylinder(q+[10, -3.4, 0], q+[-12, 4.2, 0], 10.4 if i == 397 else 11, n=28)
        out[i] = {steering.MACHINE: [steel, cuff], ZINC: [union_nut(p-d*2, d, 15, 19 if i == 397 else 22)], RUBBER: [hose]}
    return out


def parts():
    out = {**steering.gear(), **steering.mounts(), **steering.linkage(), **hoses(), **shaft()}
    out[168] = {steering.BOLT: [place_screw(u, s) for u, s, _ in steering.PADS[:3]]}
    out[169] = shield()
    d = [flipped({m: q for m, q in g.items()}) for g in idler()]
    out[172], out[173], out[1405] = d
    for a, b in ((174, 178), (175, 179), (176, 180), (177, 181)):
        out[b] = flipped(out[a])
    return out


def shield():
    """Tabla dintre electromotor și casetă, cu tălpile de prindere pe blocul motor; stă la 206 mm de axă, între cele două."""
    outline = shape([(-1300, 400), (-1300, 474), (-1262, 488), (-1254, 536), (-1196, 526), (-1190, 440), (-1236, 420), (-1262, 396)], 10)-disc((-1207, 446), 4)-disc((-1204, 508), 4)
    return {236: [up(outline, 206.1, 206.7)], 183: [bolt((x, y, 206.8), (0, 0, 1), 10, 3, 8, 3, 7) for x, y in ((-1207, 446), (-1204, 508))]}


def place_screw(u, s):
    """Șurub M10 prin peretele lonjeronului, cu capul în interiorul lui."""
    return steering.place(bolt((u, steering.FACE+2.2, s), (0, 1, 0), 15, 8, 26, 4.9, 8.9))
