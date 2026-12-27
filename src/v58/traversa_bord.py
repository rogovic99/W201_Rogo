"""Traversa de sub planșa de bord, 62/120: țeava 5, consola 8, placa 11, șuruburile 14 și piulițele 17 (nodurile 1176–1180).

Forma vine din două piese fotografiate (classicmercedesparts 53956, din 1989, și 10489, din 1991), ambele de pe mașini cu volanul pe dreapta.
Aici piesa este oglindită: furca și șaua coloanei stau în stânga, la șofer, iar placa cu trei găuri în dreapta. Pe un 190 E din 1987 cu volanul pe
stânga (The MB Market 3267) stâlpul stâng are doi prezoni unul sub altul, iar cel drept găuri. Scara: 1.402 mm între stâlpi; eroare ±5%.
"""
import numpy as np
from kit import A, curve, pipe, raised, sheet, trail
from tabla import *

BLACK, STEEL, ZINC, YELLOW = 2, 3, 233, 233
X0, Y0, JOIN, END, R = -887., 740., 592., -702., 19.
# (fracția de la furcă la placă, spre spate, în sus). În fotografie, lăsătura de la coloană are vreo 36 mm; aici 14, ca să treacă peste coloana din model.
PROFILE = np.array([(0, 0, 0), (.03, 14, 3), (.096, 56, 8), (.15, 84, -7), (.18, 88, -14), (.215, 90, -8), (.25, 88, 2), (.288, 84, 8), (.356, 82, 18), (.425, 91, 30),
                    (.51, 91, 32), (.541, 90, 29), (.589, 84, 20), (.671, 54, 9), (.733, 42, 3), (1, 0, 0)], float)


def spine():
    from scipy.interpolate import PchipInterpolator
    f = np.linspace(0, 1, 150)
    x, y = (PchipInterpolator(PROFILE[:, 0], PROFILE[:, k])(f) for k in (1, 2))
    from scipy.ndimage import gaussian_filter1d
    x, y = gaussian_filter1d(x, 2, mode='nearest'), gaussian_filter1d(y, 2, mode='nearest')
    return np.c_[X0+x, Y0+y, JOIN+(END-JOIN)*f]


PATH = spine()


def on(z):
    """Centrul țevii la cota z și direcția ei."""
    k = np.argsort(PATH[:, 2])
    p = A(*[np.interp(z, PATH[k, 2], PATH[k, j]) for j in range(3)])
    q = A(*[np.interp(z+4, PATH[k, 2], PATH[k, j]) for j in range(3)])
    return p, unit(q-p)


def clip_tab(z, d):
    """Urechiușă sudată pentru cablaj: bandă îngustă ridicată de pe țeavă, cu două tălpi."""
    p, t = on(z)
    d = unit(np.asarray(d, float)-t*(np.asarray(d, float)@t))
    return fold([(-26, R-.4), (-13, R-.2), (-11, R+4.6), (11, R+4.6), (13, R-.2), (26, R-.4)], 1.6, 9, p, t, d, 1.5)


def fork():
    """Capătul din tablă ambutisată: jumătate de tub care se desface în două brațe cu margini ridicate și găuri lungi."""
    c = poly([(-3, 19), (30, 13), (63, 9), (76, 13), (108, 12), (108, -13), (62, -14), (53, -24), (52, -44), (60, -54), (78, -56), (112, -56), (112, -84), (58, -88), (40, -76), (20, -47), (8, -26), (-3, -19)], 3)
    dome = raised(poly([(-40, 17), (28, 12), (44, 2), (44, -26), (46, -56), (56, -74), (36, -72), (18, -44), (4, -21), (-40, -18)], 3), 13, 9, 0., 1.)
    tube = lambda u, v: np.sqrt(np.clip((R-.6)**2-np.asarray(v)**2, 0, None))*(1-np.clip(np.asarray(u)/26, 0, 1))
    edge = trail([(66, 11), (110, 12)], 1.7) + trail([(66, -13), (110, -13)], 1.7) + trail([(80, -56), (113, -56)], 1.7) + trail([(60, -87), (113, -84)], 1.7)
    from kit import Field
    rim = Field(edge, 1., 40)
    relief = lambda u, v: np.maximum(np.maximum(dome(u, v), tube(u, v)), 5*np.clip((rim(u, v)+2.6)/3, 0, 1))
    s = sheet(c, relief, 2.2, 1.6, .05)
    for u, v in ((92, 0), (95, -70)):
        s -= (cylinder((u-4.5, v, -9), (u-4.5, v, 20), 4.3, n=24)+cylinder((u+4.5, v, -9), (u+4.5, v, 20), 4.3, n=24)).hull()
    p = PATH[0]
    return at(s, p, (0, 0, 1), (0, 1, 0)), p


def saddle():
    """Șaua coloanei de volan: tablă în jurul țevii, două urechi găurite spre spate, cu margini răsfrânte."""
    p, t = on(370)
    t = A(0, 0, np.sign(t[2]))
    out = []
    wrap = [(R+3, 15.5), (R-4, 19), (0, R+1.2), (-R*.72, R*.75), (-R-1.4, 0), (-R*.72, -R*.75), (-4, -R-1.4)]   # (x, y) în jurul țevii
    out.append(fold(wrap, 2.4, 62, p, (1, 0, 0), (0, 1, 0), 4))
    for s in (-1, 1):
        c = p+t*s*31
        ear = poly([(-4, -32), (8, -24), (20, -2), (32, 3), (45, -5), (49, 4), (49, 19), (43, 26), (20, 27), (-10, 29), (-29, 14), (-31, -12), (-24, -28)], 4)
        out.append(plate(ear-CrossSection.circle(R-.6, 40)-ear.offset(-9).translate([4, 3]), 2.2, c+t*s*7, (1, 0, 0), (0, 1, 0)))
        lug = poly([(R-6, -16), (44, -14), (50, -8), (50, 8), (44, 9), (R-6, 9)] if s > 0 else [(R-6, 16), (44, 14), (50, 8), (50, -8), (44, -9), (R-6, -9)], 3)-CrossSection.circle(5.6, 28).translate([36, 0])
        out.append(plate(lug, 2.4, c+A(0, 15.5, 0), (1, 0, 0), t))
    out.append(stud(p+A(-R-1, 0, 0), (-1, 0, 0), 15, 3))
    return out


def lug(z, d, w, h, t=2., bolt=False):
    """Ureche sudată pe țeavă, cu piuliță-clemă zincată."""
    p, axis = on(z)
    d = unit(np.asarray(d, float)-axis*(np.asarray(d, float)@axis))
    n = np.cross(axis, d)
    c = poly([(-w/2-5, R*.45), (w/2+5, R*.45), (w/2, R+7), (w/2, R+h), (-w/2, R+h), (-w/2, R+7)], 2)
    base = p+n*R*.55
    body = plate(c, t, base, axis, d)-hole(base+d*(R+h-9), n, 4)
    nutclip = plate(poly([(-8, R+h-20), (8, R+h-20), (8, R+h+1), (-8, R+h+1)], 1), t+2.2, base, axis, d)-plate(poly([(-9, 0), (9, 0), (9, R+h), (-9, R+h)]), t+.1, base, axis, d)
    nutclip += cylinder(base+d*(R+h-9)-n*(t/2+3.4), base+d*(R+h-9)-n*(t/2+.6), 5.4, n=20)
    return body, nutclip-hole(base+d*(R+h-9), n, 3), base+d*(R+h-9), n, axis, d


def end_plate():
    """Placa cu trei găuri de pe stâlpul drept, cu brațul și urechea ei."""
    p = PATH[-1]+A(0, 0, -.2)
    c = poly([(34, -18), (31, -33), (16, -40), (-34, -14), (-82, 4), (-82, 18), (-66, 24), (-22, 30), (-14, 62), (8, 62), (30, 40), (64, 50), (106, 58), (110, 46), (106, 36), (62, 24), (38, 4)], 4)
    for u, v in HOLES:
        c -= CrossSection.circle(5.2, 24).translate([u, v])
    for u, v, r in ((-27, 6, 5), (24, 6, 4)):
        c -= CrossSection.circle(r, 24).translate([u, v])
    s = plate(c, 2.6, p, (1, 0, 0), (0, 1, 0))
    tab = fold([(0, 0), (4, 14), (4, 34)], 2.2, 24, p+A(94, 47, 1), (0, .12, 1), (1, .1, 0), 2)
    tab = tab-hole(p+A(94, 47, 26), (1, .1, 0), 3.2)
    return s, tab, p


HOLES = ((21, -27), (-70, 12), (-3, 52))


def parts():
    f, p0 = fork()
    tube = pipe(np.vstack([PATH[0]+A(0, 0, 3), PATH[1:-1], PATH[-1]]), R, 32)-pipe(np.vstack([PATH[0]+A(0, 0, 9), PATH[1:-1], PATH[-1]+A(0, 0, -4)]), R-1.8, 24)
    plate3, tab, p1 = end_plate()
    body = [tube, f, *saddle(), plate3, tab]
    body.append(pipe([PATH[0]+A(0, 0, -.8), PATH[0]+A(0, 0, .8)], R+1.4, 32))              # cordoanele de sudură
    body.append(cylinder(p1+A(0, 0, .8), p1+A(0, 0, 3.6), R+3.2, R+.4, 36))
    zinc = []
    for z, d, w, h in ((232, (.4, -1, 0), 24, 20), (246, (0, 1, 0), 0, 0), (-290, (1, 0, 0), 24, 24), (178, (-.2, 1, 0), 34, 30)):
        if not w:
            continue
        b, n, *_ = lug(z, d, w, h)
        body.append(b)
        zinc.append(n)
    q, axis = on(-290)                                      # clema galbenă cu brațul ei îndoit
    zinc.append(fold([(-12, R+15), (12, R+15), (14, R+25), (40, R+26), (46, R+22)], 1.4, 14, q+A(0, -3, 0), (0, 0, -1), (1, 0, 0), 2))
    for z, d in ((-600, (.2, -1, 0)), (-440, (.2, -1, 0)), (-250, (-.1, -1, 0)), (-215, (-.2, -1, 0)), (20, (-1, -.2, 0)), (160, (-1, -.3, 0)), (285, (-1, -.3, 0)), (470, (-1, -.2, 0)), (545, (-1, -.2, 0))):
        body.append(clip_tab(z, d))
    b, t = on(330)                                          # colțarul mic de lângă șa
    body.append(fold([(0, 0), (0, 26), (-22, 30)], 1.8, 20, b+A(-8, -R+1, 0), (0, 0, 1), (0, -1, 0), 2)-hole(b+A(-8, -R-28, -12), (0, 1, 0), 3))
    foot = p0+A(-14, -10, -2)                               # cutia mică cu prezon de sub furcă
    body += [fold([(-15, 0), (-15, 20), (15, 20), (15, 0)], 1.8, 26, foot+A(0, 0, 14), (0, 0, 1), (-.95, -.3, 0), 3), stud(foot+A(-19, -6, 14), (-.95, -.3, 0), 13, 3)]
    bolts = [flange_bolt(p1+A(u, v, 1.4), (0, 0, 1), 13, 22, 4) for u, v in HOLES]
    nuts, pins = [], []
    for u, v in ((92, 0), (95, -70)):
        c = p0+A(0, v, u)
        nuts.append(flange_nut(c+A(1.2, 0, 0), (1, 0, 0), 13, 3.9))
        pins.append(stud(c+A(-3, 0, 0), (1, 0, 0), 19, 4))
    c = p1+A(0, 0, -2.9)                                    # placa triunghiulară 11, cu piulița ei
    tri = poly([(-84, 2), (-84, 22), (-6, 64), (12, 60), (36, -22), (24, -40), (8, -40)], 5)
    for u, v in HOLES:
        tri -= CrossSection.circle(4.4, 20).translate([u, v])
    tri = [plate(tri-CrossSection.circle(13, 32), 2, c, (1, 0, 0), (0, 1, 0))]
    top = p0+A(6.4, 24, 40)                                 # consola 8: colțar cu braț rotunjit deasupra furcii
    arm = fold([(-44, 26), (0, 26), (16, 20), (22, 4), (22, -36)], 2, 24, top, (0, 0, 1), (0, 1, 0), 8)-hole(top+A(0, 26, -32), (0, 1, 0), 4)
    arm -= hole(top+A(0, -26, 22), (0, 0, 1), 4)
    return {1176: {BLACK: body, ZINC: zinc}, 1177: {STEEL: bolts}, 1178: {STEEL: nuts+pins}, 1179: {BLACK: [arm]}, 1180: {BLACK: tri}}
