"""Deschiderile ușilor: flanșele caroseriei, bordura textilă și chederul de pe ușă. Estimări în mm glTF.

Conturul pornește din mediile pieselor V38 și elimină treptele de la X -340, de la baza montantului A și de la talia
ușii spate. Secțiunile urmează chederul 201 720 05 78 și prim-planurile din docs/V39.md. Dreapta este oglindită.
"""
import importlib.util
from pathlib import Path

import numpy as np
from manifold3d import CrossSection

from doors import poly, smooth
from solid import box, circle, loft, merge, mesh

RUBBER, CLOTH, PAINT = 14, 69, 15
LABELS = {
    306: 'Flanșă continuă de la baza montantului A la montantul B, fără treapta de lângă plafon',
    307: 'Flanșă continuă, cu colț rotunjit la talia ușii',
    311: 'Bordură textilă albastră pe flanșă, cu tub de etanșare și buză peste ornamente',
    312: 'Bordură textilă albastră pe flanșă, cu tub de etanșare și buză peste ornamente',
    117: 'Cheder de cauciuc cu bază lată, două caneluri și tub, pe contur continuu',
    129: 'Cheder de cauciuc cu bază lată, două caneluri și tub, pe contur continuu',
    860: 'Ornament bombat, cu marginea ascunsă sub bordura textilă',
    861: 'Ornament continuat până sub căptușeala plafonului',
    863: 'Panou întreg cu fantă, cu marginea din față ascunsă sub bordura textilă',
}
MIRROR = {306: 298, 307: 299, 311: 303, 312: 304, 117: 110, 129: 123, 860: 865, 861: 866, 863: 868}

# Conturul exterior al deschiderii: X, Y și Z pe fața dinspre habitaclu a flanșei.
FRONT = [(218, 1318, 531), (100, 1316, 527), (0, 1315, 528), (-100, 1311, 531), (-180, 1300, 535), (-262, 1283, 542), (-350, 1251, 562), (-445, 1200, 592),
         (-512, 1152, 611), (-579, 1100, 629), (-642, 1050, 653), (-704, 1000, 676), (-752, 960, 692), (-800, 916, 709), (-846, 868, 730), (-882, 812, 750),
         (-903, 748, 760), (-907, 680, 761), (-907, 600, 761), (-907, 480, 761), (-907, 360, 761), (-902, 306, 761), (-880, 284, 760), (-800, 276, 756),
         (-740, 268, 754), (-600, 265, 753), (-300, 265, 753), (0, 265, 753), (76, 266, 753), (103, 281, 754), (115, 306, 756), (125, 330, 761),
         (133, 360, 761), (141, 400, 759), (149, 440, 760), (156, 480, 760), (162, 520, 762), (167, 560, 763), (171, 600, 763), (175, 640, 763),
         (178, 680, 758), (181, 720, 757), (185, 760, 752), (189, 800, 731), (191, 840, 714), (188, 880, 692), (182, 920, 667), (177, 960, 643),
         (176, 1000, 627), (179, 1040, 611), (184, 1080, 596), (190, 1120, 580), (198, 1160, 564), (206, 1200, 549), (211, 1240, 533), (217, 1285, 530)]
REAR = [(279, 1318, 531), (281, 1285, 530), (281, 1240, 532), (277, 1200, 549), (272, 1160, 564), (267, 1120, 580), (261, 1080, 596), (256, 1040, 611),
        (251, 1000, 627), (246, 960, 643), (245, 920, 667), (247, 880, 692), (249, 840, 714), (250, 800, 729), (252, 760, 752), (254, 720, 757),
        (258, 680, 758), (263, 640, 763), (267, 600, 763), (271, 560, 763), (276, 520, 762), (282, 480, 760), (289, 440, 760), (297, 400, 759),
        (305, 360, 760), (316, 320, 757), (328, 292, 756), (348, 271, 754), (410, 265, 753), (530, 265, 753), (650, 262, 753), (740, 263, 753),
        (798, 270, 753), (824, 292, 752), (832, 330, 752), (848, 360, 752), (853, 400, 752), (858, 440, 754), (866, 480, 760), (877, 520, 768),
        (893, 560, 779), (920, 600, 780), (955, 635, 780), (1000, 666, 779), (1055, 697, 777), (1100, 725, 773), (1134, 757, 764), (1159, 800, 746), (1172, 840, 731),
        (1181, 880, 712), (1181, 912, 694), (1168, 943, 673), (1143, 971, 657), (1111, 1000, 643), (1060, 1050, 625), (1008, 1100, 608), (952, 1150, 588),
        (894, 1200, 567), (850, 1231, 560), (780, 1268, 548), (700, 1293, 534), (600, 1310, 527), (500, 1317, 524), (380, 1318, 525)]
# Linia mediană a chederului de pe ușă.
DOOR_FRONT = [(218, 1284, 552), (100, 1285, 533), (0, 1285, 535), (-98, 1280, 537), (-170, 1269, 541), (-248, 1253, 546), (-328, 1226, 556), (-387, 1200, 563),
              (-448, 1160, 580), (-503, 1120, 595), (-555, 1080, 612), (-606, 1040, 629), (-656, 1000, 645), (-704, 960, 662), (-747, 922, 677),
              (-784, 884, 698), (-808, 840, 718), (-826, 795, 737), (-836, 755, 752), (-841, 715, 769), (-842, 680, 776), (-841, 640, 780), (-839, 600, 780),
              (-835, 550, 781), (-829, 510, 782), (-819, 480, 781), (-810, 440, 779), (-801, 400, 777), (-793, 360, 775), (-786, 325, 776), (-774, 306, 780),
              (-740, 302, 786), (-620, 301, 791), (-440, 300, 797), (-140, 300, 797), (100, 297, 798), (150, 298, 796), (174, 308, 791), (180, 335, 787), (169, 400, 791),
              (162, 440, 793), (157, 480, 794), (158, 520, 793), (159, 560, 790), (159, 600, 789), (159, 640, 789), (159, 680, 786), (160, 720, 781),
              (163, 760, 773), (168, 800, 753), (173, 840, 734), (175, 880, 711), (175, 920, 687), (177, 960, 671), (182, 1000, 656), (187, 1040, 640),
              (192, 1080, 624), (197, 1120, 608), (202, 1160, 593), (207, 1200, 577), (212, 1240, 568), (217, 1266, 561)]
DOOR_REAR = [(276, 1284, 552), (274, 1262, 562), (271, 1240, 567), (266, 1200, 574), (260, 1160, 593), (255, 1120, 607), (250, 1080, 622), (245, 1040, 637),
             (240, 1000, 653), (235, 960, 669), (232, 920, 688), (232, 880, 713), (236, 840, 737), (236, 800, 755), (232, 760, 774), (229, 720, 787),
             (226, 680, 792), (224, 640, 794), (224, 600, 794), (223, 560, 794), (221, 520, 792), (225, 480, 788), (232, 440, 786), (239, 400, 784),
             (245, 360, 782), (252, 325, 784), (264, 309, 787), (290, 305, 790), (410, 301, 788), (590, 299, 787), (710, 302, 788), (770, 305, 786), (796, 312, 780),
             (806, 332, 777), (816, 360, 777), (821, 400, 779), (826, 440, 781), (834, 480, 784), (845, 520, 789), (862, 562, 790), (892, 614, 789), (933, 657, 788),
             (961, 688, 788), (979, 720, 787), (1000, 754, 785), (1032, 782, 782), (1072, 802, 777), (1112, 821, 757), (1137, 848, 738), (1149, 878, 722), (1147, 905, 702),
             (1132, 929, 684), (1106, 958, 662), (1068, 1000, 647), (1027, 1040, 633), (984, 1080, 619), (940, 1120, 604), (894, 1160, 588), (844, 1200, 570),
             (771, 1240, 552), (710, 1261, 542), (650, 1273, 537), (590, 1281, 533), (470, 1287, 531), (350, 1289, 535)]


def closed(points, sigma=11., step=4.):
    """Contur închis, reeșantionat uniform și netezit gaussian. Colțurile rămân, treptele mici dispar."""
    p = np.array(points, float)
    p = np.vstack([p, p[:1]])
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    n = int(s[-1]/step)
    t = np.arange(n)*s[-1]/n
    q = np.column_stack([np.interp(t, s, p[:, k]) for k in range(3)])
    k = np.arange(-40, 41)
    w = np.exp(-(k*s[-1]/n/sigma)**2/2)
    w /= w.sum()
    return sum(np.roll(q, -j, 0)*c for j, c in zip(k, w))


def frames(p):
    """Tangenta, direcția spre interiorul deschiderii și normala spre exteriorul mașinii."""
    t = np.roll(p, -1, 0)-np.roll(p, 1, 0)
    t /= np.linalg.norm(t, axis=1)[:, None]
    y = p[:, 1]
    lean = .4*smooth((y-730)/90)*(1-.85*smooth((y-1190)/90))
    w = np.c_[0*y, lean, 1+0*y]
    w -= t*(w*t).sum(1)[:, None]
    w /= np.linalg.norm(w, axis=1)[:, None]
    d = np.cross(w, t)
    center = np.array([p[:, 0].mean(), 760, 0])
    side = np.sign(((center-p)*[1, 1, 0]*d).sum(1))
    d *= np.sign(side.sum())
    return t, d, w


def outline(section):
    """Conturul exterior al unei secțiuni manifold3d, în sens pozitiv."""
    loops = section.simplify(.04).to_polygons()
    assert len(loops) == 1, len(loops)
    return np.array(loops[0])


def thin(p, first=0, last=None):
    """Inele dese în colțuri și rare pe drept."""
    last = len(p)-1 if last is None else last
    t = frames(p)[0]
    out = [first]
    for k in range(first+1, last):
        a = out[-1]
        if t[k]@t[a] < np.cos(np.radians(2.6)) or np.linalg.norm(p[k]-p[a]) > 42:
            out.append(k)
    return out if last == len(p)-1 else out+[last]


def track(p, section, wrap=True, scale=None, keep=None):
    """Secțiunea (d, w) dusă de-a lungul conturului."""
    _, d, w = frames(p)
    q = outline(section) if isinstance(section, CrossSection) else np.array(section, float)
    rings = []
    for k in thin(p) if keep is None else keep:
        s = q if scale is None else scale(k, q)
        rings.append(p[k]+s[:, :1]*d[k]+s[:, 1:]*w[k])
    return loft(rings, wrap)


def disc(x, y, r):
    return CrossSection([circle(r, 20)]).translate([x, y])


# Bordura: miez care strânge flanșa, tub spre ușă, buză subțire peste ornamentul interior.
TRIM = (poly([(-1, -5), (18.5, -5), (18.5, 5), (-1, 5)], 4.4)+disc(9, 5.4, 5.6)+poly([(-9.5, -5.2), (4, -6.6), (4, -3.6), (-9.5, -3.4)], .8)).offset(-.6).offset(.6)
# Chederul de pe ușă: baza pe tablă, două caneluri pe față și tubul spre margine.
SEAL = (poly([(-9, .5), (9, .5), (9, 5), (-9, 5)], 1)+disc(-3.4, -1.2, 5)+poly([(2.5, -2.6), (9, -1), (9, 3), (2.5, 3)], 1)
        - poly([(1.6, -9), (3, -9), (3, -.4), (1.6, -.4)], .3)-poly([(5.4, -9), (6.7, -9), (6.7, -.2), (5.4, -.2)], .3))


def cloth_uv(v, n):
    """Aceeași scară ca mocheta din podea."""
    return np.c_[v[:, 0]+v[:, 2]*.3, v[:, 1]+v[:, 2]*.7]/UV


UV = 31482.                         # mm pe unitate, din nodul 771; textura se repetă la 200 mm


def flange(p, first, last, plate):
    """Colțar din tablă: placa spre exterior și marginea de 16 mm din deschidere."""
    s = thin(p, first, last)
    def width(k, q):
        q = q.copy()
        q[q[:, 1] > 5, 1] = plate(p[k])
        return q
    base = [(-1.6, 0), (15.6, 0), (15.6, 1.4), (0, 1.4), (0, 40), (-1.6, 40)]
    return track(p, base, False, width, s)


def on_frame(p):
    """Pe montantul A, chederul stă pe marginea ramei ușii, cu 11 mm mai spre geam decât în V38."""
    _, d, w = frames(p)
    k = smooth((-p[:, 0]-250)/260)*smooth((p[:, 1]-845)/50)*(p[:, 0] < 0)
    return p+k[:, None]*(11*d+6*w)


def nearest(p, x, y):
    return int(np.hypot(p[:, 0]-x, p[:, 1]-y).argmin())


def tuck(atlas, paths):
    """Căptușeala V38 trecea peste flanșă, spre ușă. Marginea ei se oprește acum pe fața interioară a flanșei."""
    for p in atlas.parts(938):
        v, n, f, c, uv = atlas.data_of(p)
        v = v.copy()
        for sign in (1, -1):
            q = v*[1, 1, sign]
            for path in paths:
                _, d, w = frames(path)
                near = np.flatnonzero((q[:, 2] > 400) & (q[:, 1] > 1200))
                e = np.linalg.norm(q[near][:, None]-path[None], axis=2)
                k = e.argmin(1)
                off = q[near]-path[k]
                a, b = (off*d[k]).sum(1), (off*w[k]).sum(1)
                move = (e.min(1) < 60) & (b > -3) & (a > -30)
                near, k, a = near[move], k[move], a[move]
                q[near] = path[k]+np.minimum(a, -1.8)[:, None]*d[k]-3*w[k]
            v = q*[1, 1, sign]
        p.update(atlas.primitive(p['material'], v, n, f, color=c, uv=uv))


def update(atlas):
    # Generatorul V38 al ornamentelor, reluat pe conturul nou.
    spec = importlib.util.spec_from_file_location('pillars_v38', Path(__file__).resolve().parent.parent/'v38/pillars.py')
    pillars = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(pillars)
    body = pillars.Body(atlas)
    front, rear = closed(FRONT), closed(REAR)
    made = {}
    # Flanșele există numai pe sectoarele din V38. Pragul și montantul B sunt în alte noduri.
    def roll(p, x, y):
        return np.roll(p, -nearest(p, x, y), 0)
    f = roll(front, 211, 1318)
    end = nearest(f, -838, 877)
    made[306] = {PAINT: [flange(f, 0, end, lambda q: 9+27*smooth((q[0]+380)/130))]}
    r = roll(rear, 899, 566)
    end = nearest(r, 283, 1318)
    made[307] = {PAINT: [flange(r, 0, end, lambda q: 45.-33*smooth((q[0]-1060)/60)*smooth((q[1]-840)/50))]}
    envelope, under = {}, {}
    for i, p in ((311, front), (312, rear)):
        made[i] = {CLOTH: [track(p, TRIM)]}
        envelope[i] = track(p, [(-8.8, -5.4), (34, -5.4), (34, 26), (-8.8, 26)])
        under[i] = track(p, [(-1.5, -30), (34, -30), (34, 26), (-1.5, 26)])
    made[117] = {RUBBER: [track(on_frame(closed(DOOR_FRONT)), SEAL)]}
    made[129] = {RUBBER: [track(closed(DOOR_REAR), SEAL)]}
    # Întoarcerea ornamentului A coboară până sub buza bordurii.
    first, last = nearest(front, -326, 1261), nearest(front, -768, 945)
    lip = track(front, [(-4.2, -21.5), (-1.7, -20.5), (-1.7, -4.6), (-4.2, -4.6)], False, None, thin(front, first, last))
    made[860] = {43: [pillars.a_trim(body)-envelope[311]-under[311]-box((-420, 1282, 400), (-200, 1300, 700))+lip]}
    made[863] = {43: [pillars.c_trim(pillars.CTrim(body))-envelope[312]-under[312]]}
    for i in (860, 863):
        big = max(made[i][43][0].decompose(), key=lambda s: s.volume())
        made[i][43] = [big]
    changed = {938: 'Marginea căptușelii oprită pe flanșă, sub bordură'}
    tuck(atlas, (front, rear))
    # Capătul de sus al ornamentului B, între borduri, până sub căptușeală.
    made[861] = {43: [box((219, 1222, 527), (277, 1317, 530))]}
    for i, groups in made.items():
        data = {m: merge(*[mesh(s, 40 if i not in (860, 863) else 50) for s in items]) for m, items in groups.items()}
        for k, sign in ((i, 1), (MIRROR[i], -1)):
            # Clemele chederului rămân cele din V38.
            kept = [q for q in atlas.parts(k) if i == 861 or i in (117, 129) and q['material'] != RUBBER]
            fresh = [atlas.primitive(m, v*[1, 1, sign], n*[1, 1, sign], g[:, ::sign], uv=cloth_uv(v, n) if m == CLOTH else None) for m, (v, n, g) in data.items()]
            atlas.parts(k)[:] = fresh+kept
            changed[k] = LABELS[i]
    return changed
