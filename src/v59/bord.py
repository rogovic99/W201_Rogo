"""Punctul 61 din docs/GRESELI.md: traversa bordului (1176-1180) revine la forma piesei fotografiate, iar vecinii îi fac loc.

Traversa este cea din V58 (classicmercedesparts 53956 și 10489, oglindită pentru volanul pe stânga). Capetele urcă cu 18 mm, la locul calculat din
fotografii, iar lăsătura de la coloană are din nou circa 36 mm. Șaua este refăcută: miez îngust, doi obraji și două urechi în afară, la 72 mm una de alta.

Nodul 1181 avea o placă provizorie. Acum are piesele din planșa 62/120: suportul ambutisat 20 și contrafișa din aluminiu 23 (14760 din 1991, 33697 din
1988, 38867 din 1993, 42783 din 1990), tijele 26, șuruburile 29 și piulițele 32. Suportul stă cu prezonii în flanșa de jos a mantalei, contrafișa leagă
vârful lui de urechile șeii, iar tijele leagă urechile șeii de urechile coloanei. Scara lor vine din distanța de 70 mm dintre găurile flanșei.
"""
import numpy as np
from base import module
from bay import rbox
from kit import A, cylinder, nut, pipe, union, unit
from manifold3d import JoinType
from tabla import *
from traversa import prim

tb, croi, col = module('traversa_bord', 'v58'), module('croi', 'v57'), module('column', 'v46')
ease, warp = croi.ease, croi.warp
BLACK, STEEL, ALU = 2, 3, 0

tb.Y0 = 758.
tb.PROFILE = np.array([(0, 0, 0), (.03, 14, 3), (.096, 56, 8), (.15, 84, -14), (.186, 88, -32), (.215, 90, -28), (.25, 88, -10), (.288, 84, 4), (.356, 82, 18), (.425, 91, 30),
                       (.51, 91, 32), (.541, 90, 29), (.589, 84, 20), (.671, 54, 9), (.733, 42, 3), (1, 0, 0)], float)
tb.PATH = tb.spine()
on, R = tb.on, tb.R
ZS = 350.                                                    # mijlocul șeii, deasupra axului coloanei
SEAT = on(ZS)[0]
LUG = SEAT+A(0, 15.5, 0)                                     # planul urechilor
EARS = [LUG+A(37, 0, k*36) for k in (1, -1)]                 # găurile urechilor, stânga și dreapta
tb.on = lambda z: on(398. if z == 330 else z)                # colțarul mic stă lângă obrazul dinspre stâlp


def saddle():
    p, out = SEAT, []
    wrap = [(R+24, 13), (R+12, 5), (R+2, 15), (R-5, 19.5), (0, R+1.2), (-R*.72, R*.75), (-R-1.4, 0), (-R*.72, -R*.75), (-4, -R-1.4)]
    out.append(fold(wrap, 2.4, 50, p, (1, 0, 0), (0, 1, 0), 4))
    for s in (-1, 1):
        c = p+A(0, 0, s*25)
        ear = poly([(-4, -31), (8, -25), (18, -4), (32, 3), (46, 4), (49, 8), (49, 16.6), (20, 16.6), (10, 25), (-10, 28), (-29, 14), (-31, -12), (-24, -27)], 3)
        out.append(plate(ear-CrossSection.circle(R-.6, 40), 2.2, c, (1, 0, 0), (0, 1, 0)))
        lug = poly([(R+1, -1), (49, -1), (53, 5), (53, 24), (47, 30), (R+4, 30), (R+1, 24)], 4)-CrossSection.circle(3.6, 28).translate([37, 11])
        at_ = c+A(0, 15.5, 0)
        out.append(plate(lug if s > 0 else lug.mirror([0, 1]), 2.4, at_, (1, 0, 0), (0, 0, 1)))
        lip = plate(poly([(R+6, 9.5), (52, 6.5), (52, 16), (R+6, 16)], 2), 1.8, c+A(0, 0, s*29), (1, 0, 0), (0, 1, 0))
        out.append(lip+plate(poly([(5, 8.5), (29, 8.5), (29, 16), (5, 16)], 2) if s > 0 else poly([(-29, 8.5), (-5, 8.5), (-5, 16), (-29, 16)], 2), 1.8, c+A(52, 0, 0), (0, 0, 1), (0, 1, 0)))
    out.append(stud(p+A(-R-1, 0, 0), (-1, 0, 0), 15, 3))
    return out


tb.saddle = saddle

# ---------------------------------------------------------------- suportul 20
EAR = 16.                                                    # găurile flanșei stau deasupra axului; așa arcul suportului e concentric cu mantaua
K, LEAN = 70/260, np.tan(np.radians(9.))                     # mm pe pixel în sc 14760, fotografia 2; înclinarea spre față
BASIS = np.c_[col.UP, -col.SIDE, -col.D, col.point(386.1, 0, EAR)]     # u în sus, v spre dreapta mașinii, h spre volan (partea prezoanelor)
bend = lambda u: -LEAN*np.maximum(u-12, 0)
px = lambda q: [((x-164)*K, (y-265)*K) for x, y in q]
TIP = np.array([178., 42.])                                  # gaura din vârf


def put(s, bent=True):
    if bent:
        s = s.refine_to_length(5).warp_batch(lambda p: np.c_[p[:, :2], p[:, 2]+bend(p[:, 0])-2.2])
    return s.transform(BASIS)


place = lambda u, v, h: BASIS[:, :3]@A(u, v, h+float(bend(u)))+BASIS[:, 3]
APEX = place(*TIP, -11.2)


def bracket():
    c = poly(px([(100, 108), (130, 102), (200, 125), (330, 190), (480, 275), (610, 355), (700, 390), (752, 402), (752, 458), (610, 462), (450, 462), (300, 465), (160, 462), (115, 450), (97, 420),
                 (100, 385), (150, 345), (150, 185), (100, 150), (84, 130)]), 5)-CrossSection.circle(28.8, 72).translate([-EAR, 0])
    window = poly(px([(318, 262), (345, 240), (585, 375), (590, 420), (345, 422), (326, 400)]), 4)
    inner = lambda q, d: q.offset(-d, JoinType.Round, 2, 24)
    s = (c-window).extrude(2.2)
    mouth = CrossSection.circle(31.4, 48).translate([-EAR, 0])+poly([(-60, -24), (-4, -24), (-4, 24), (-60, 24)])
    rim = ((c-inner(c, 2.))-mouth).extrude(13).translate([0, 0, -12.8])             # marginea înaltă de pe contur
    low = ((c-inner(c, 2.))^mouth).extrude(4).translate([0, 0, -3.8])
    lip = (inner(window, -1.8)-window).extrude(4).translate([0, 0, -3.8])
    s = s+rim+low+lip
    v = (455-265)*K                                          # placa laterală cu două găuri
    side = poly([((x-1010)*-K+TIP[0]+6, -h*K) for x, h in [(985, 0), (1390, 5), (1560, 0), (1700, 10), (1690, 60), (1600, 150), (1560, 170), (1480, 170), (1440, 145), (1330, 70), (1200, 62), (1040, 70), (985, 60)]], 2)
    side = side.translate([0, 1])-CrossSection.circle(4, 20).translate([TIP[0]+6-525*K, -145*K])-CrossSection.circle(3.6, 20).translate([TIP[0]+6-445*K, -88*K])
    s += side.extrude(2.2).transform(frame(A(0, v+.6, 0), (1, 0, 0), (0, 0, 1)))
    s = put(s)
    cheek = poly([(150, 1), (184, 1), (188, -4), (188, -15), (184, -19), (150, -17)], 2)
    for d in (-6.4, 6.4):                                    # cei doi obraji ai vârfului
        s += put(cheek.extrude(2.2).translate([0, 0, -1.1]).transform(frame(A(0, TIP[1]+d, 0), (1, 0, 0), (0, 0, 1))))
    s -= hole(APEX, (0, 0, 1), 3.4)
    studs = [put(cylinder((0, k*35, -3.8), (0, k*35, -2.2), 6.5, n=28)+stud(A(0, k*35, -2.3), (0, 0, 1), 21, 3), False) for k in (1, -1)]
    return [s], studs


# ---------------------------------------------------------------- contrafișa 23 și tijele 26
def slab(c, a, b, w, t):
    """Colțurile unei secțiuni ovale: a pe lățime, b pe grosime."""
    q = np.array([(1, .45), (.82, .9), (-.82, .9), (-1, .45), (-1, -.45), (-.82, -.9), (.82, -.9), (1, -.45)])
    return A(*c)+q[:, :1]*unit(a)*w/2+q[:, 1:]*unit(b)*t/2


def chain(stations):
    return union([Manifold.hull_points(np.vstack([slab(*p), slab(*q)])) for p, q in zip(stations, stations[1:])])


def arms():
    """Contrafișa 23: bucșă cu șurub, membrană și două brațe; brațul stâng este mai lung, arcuit și are două găuri lungi."""
    top, z, up = LUG[1]+1.2+4.2+3, A(0, 0, 1), A(0, 1, 0)    # mijlocul tălpilor, peste tijele 26
    feet = [A(e[0], top, e[2]) for e in EARS]
    runs = [unit(A(-1, 0, -.12)), unit(A(-1, 0, .04))]
    knees = [q+d*x+up for q, d, x in zip(feet, runs, (22, 17))]
    m = (knees[0]+knees[1])/2
    axis = unit(A(m[0]-APEX[0], m[1]-APEX[1], 0))            # planul brațelor cuprinde axul bucșei
    flat = lambda q: ((q-APEX)@axis, (q-APEX)@z)
    disc = lambda q, r: CrossSection.circle(r, 24).translate([float(q[0]), float(q[1])])
    limb = lambda *q: sum((CrossSection.batch_hull([disc(a, ra), disc(b, rb)]) for (a, ra), (b, rb) in zip(q, q[1:])), CrossSection())
    k0, k1 = map(flat, knees)
    c = limb(((0, 0), 5.2), ((k0[0]*.3, k0[1]*.24), 7), ((k0[0]*.62, k0[1]*.72), 6), (k0, 6))+limb(((0, 0), 5.2), ((k1[0]*.4, k1[1]*.2-2), 7), (k1, 6))
    c = c.offset(11, JoinType.Round, 2, 32).offset(-11, JoinType.Round, 2, 32)
    s = pad(c, -3.8, 3.8, 1.6).transform(frame(APEX, axis, z))+cylinder(APEX-z*5.2, APEX+z*5.2, 9.5, n=36)
    for q, run, knee, w in zip(feet, runs, knees, (16, 9)):
        side = np.cross(run, up)
        s += chain([(knee-axis*7, z, np.cross(z, axis), 12, 7), (knee-run*3, side, up, 17, 6), (q-run*w, side, up, 17, 6)])
    s -= cylinder(APEX-z*9, APEX+z*9, 3.3, n=24)
    for q, run, n in zip(feet, runs, (2, 1)):
        for j in range(n):
            d = q+run*13*j
            s -= Manifold.batch_hull([cylinder(d+run*x-up*8, d+run*x+up*8, 3.4, n=20) for x in (-3, 3)])
    return s, feet


def links():
    """Tijele 26: bară rotundă cu capetele turtite, de la urechea șeii la urechea coloanei."""
    out, ends = [], []
    for k, e in zip((1, -1), EARS):
        a, b = e+A(0, 1.2+2.1, 0), col.point(col.EARS, k*35, 15.5+2.1)
        up = col.UP
        d0, d1 = A(1, 0, 0), -col.D
        p0, p1 = a+d0*17, b-d1*17
        s = plate(poly([(-9, -9), (15, -9), (17, -6), (17, 6), (15, 9), (-9, 9)], 3), 4.2, a, d0, (0, 0, 1))
        s += plate(poly([(9, -9), (-15, -9), (-17, -6), (-17, 6), (-15, 9), (9, 9)], 3), 4.2, b, d1, (0, 0, 1))
        d = unit(p1-p0)
        s += chain([(p0-d0*2, A(0, 0, 1), A(0, 1, 0), 15, 4.2), (p0+d*9, A(0, 0, 1), np.cross(A(0, 0, 1), d), 9.5, 9), (p1-d*9, A(0, 0, 1), np.cross(A(0, 0, 1), d), 9.5, 9), (p1+d1*2, A(0, 0, 1), up, 15, 4.2)])
        s = s-hole(a, (0, 1, 0), 3.4, 8)-hole(b, up, 4.3, 8)
        out.append(s)
        ends.append(b+up*2.1)
    return out, ends


def parts():
    body, studs = bracket()
    y, feet = arms()
    rods, ends = links()
    up = A(0, 1, 0)
    iron = studs
    for q, e in zip(feet, EARS):                             # șurub de jos în sus prin ureche, tijă și talpă, cu piulița 32
        iron.append(flange_bolt(e-up*1.2, -up, 10, 20, 3, 4, 7.5))
        iron.append(flange_nut(q+up*2.7, up, 10, 2.9, 5, 8))
    iron += [flange_nut(b, col.UP, 13, 3.8, 6, 10) for b in ends]
    z = A(0, 0, 1)
    iron += [flange_bolt(APEX-z*7.5, -z, 10, 23, 3, 4, 7.5), flange_nut(APEX+z*7.5, z, 10, 2.9, 5, 7.5)]
    return tb.parts() | {1181: {BLACK: body+rods, ALU: [y], STEEL: iron}}


def side_only(atlas, behind):
    """Mutarea capătului lateral la duza nouă, ca în src/v46/behind.py, numai pentru 449."""
    fn = {}
    real = behind.clear.warp
    behind.clear.warp = lambda a, i, f, *_: fn.setdefault(i, f)
    try:
        behind.ducts(atlas, {})
    finally:
        behind.clear.warp = real
    warp(atlas, 449, fn[449])


def patch(atlas):
    # 363: buza de jos a gurii din mijloc urcă peste traversă.
    def mouth(v):
        w = v.copy()
        k = ease(-838, -826, v[:, 0])*np.clip((836-v[:, 1])/36, 0, 1)*(v[:, 1] > 789)*(np.abs(v[:, 2]) < 134)
        w[:, 1] += 17*k
        return w
    warp(atlas, 363, mouth)
    # 449 și 451: conductele trec cu câțiva milimetri mai sus, între capetele lor neschimbate.
    warp(atlas, 451, lambda v: v+np.c_[0*v[:, 0], .12*(838-v[:, 1])*ease(-590, -500, v[:, 2])*(1-ease(-332, -319, v[:, 2])), 0*v[:, 0]])

    # 449: conducta 33584 din V43 ocolește prin față suportul 20, apoi urcă la traseul din V46.
    ducts, behind = module('ducts', 'v43'), module('behind', 'v46')
    old = ducts.duct

    def round_bracket(path, *a):
        if len(path) > 8:                                    # corpul, nu burduful
            (x, y), up = ducts.PORT, (0, 1, 0)
            path = [*path[:2], ((x+1, y+6, 262), (0, .97, -.25), 70, 46, 11), ((-925, 710, 287), (.05, .92, -.4), 60, 44, 11), ((-927, 722, 316), (.1, .97, -.25), 52, 46, 11),
                    ((-924, 741, 346), (.25, .92, -.3), 50, 48, 11), ((-897, 774, 378), (.45, .8, -.4), 50, 50, 11), ((-868, 804, 414), (.15, .97, -.15), 51, 52, 11), ((-861, 809, 452), up, 48, 52, 11),
                    ((-857, 811, 516), up, 48, 52, 11), *path[9:]]
        return old(path, *a)
    ducts.duct = round_bracket
    solids = next(iter(ducts.left().values()))
    ducts.duct = old
    k = atlas.parts(449)[0]['material']
    atlas.parts(449)[:] = [prim(atlas, k, solids)]
    side_only(atlas, behind)

    # 429 și 430: urechile flanșei de jos urcă în dreptul prezoanelor.
    def flange(v):
        q = v-col.SEAT
        t, a, b = q@col.D, q@col.SIDE, q@col.UP
        k = ease(382.2, 382.9, t)*ease(24.5, 31, np.abs(a))
        return v+col.UP*(EAR*k)[:, None]
    warp(atlas, 429, flange)
    warp(atlas, 430, lambda v: v+col.UP*(EAR*((v-col.SEAT)@col.D > 300))[:, None])

    def loom(v):                                             # 270: trunchiul trece peste traversă și peste prinderile coloanei
        z, inside = v[:, 2], (v[:, 0] > -880) & (v[:, 1] > 700)
        w = v.copy()
        over = ease(-215, -180, z)*(1-ease(-137, -108, z))
        behind = ease(-160, -140, z)*(1-ease(-95, -60, z))
        nuts = ease(255, 300, z)*(1-ease(405, 450, z))
        w[:, 1] += inside*(30*over+26*nuts*(1-ease(785, 815, v[:, 1])))
        w[:, 0] += inside*13*behind
        return w
    warp(atlas, 270, loom)

    def strut(v):                                            # 1182: capătul de sus stă pe spatele țevii
        w, k = v.copy(), ease(640, 748, v[:, 1])
        bolt = v[:, 1] > 760
        c = on(-107.)[0]
        w[:, 0] += np.where(bolt, c[0]+R+4-(-796), k*(c[0]+R+4-(-796)))
        w[:, 1] += np.where(bolt, c[1]-770, k*(c[1]+13-758))
        return w
    warp(atlas, 1182, strut)
