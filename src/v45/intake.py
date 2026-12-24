"""Partea de sus a motorului după fotografiile proprietarului și galeria demontată 25388: 820, 821, 651, 975, 657, 800.

Galeria are cinci tuburi late, separate, care coboară fiecare în manșonul lui de la filtrul de aer. Pe galeria de evacuare stă
supapa EGR. Filtrul de motorină are cap turnat cu trei racorduri verticale. Furtunul radiatorului trece prin fața filtrelor.
Cotele sunt estimate; flanșele galeriei și manșoanele 653 rămân cele vechi și fixează capetele tuburilor.
"""
from bay import *

HEAD = [-1682, -1585, -1488, -1391, -1294]             # axele porturilor din chiulasă
from airbox import BOOT                                # axele manșoanelor de la filtru
TOP = [762, 762, 762, 749, 742]                        # tuburile 4 și 5 stau mai jos, sub tija accelerației 1137
ARCH = [20, 20, 14, 10, 1]                              # cât urcă mijlocul tubului peste umeri, din fotografiile proprietarului
BULGE = [-12, -20, 14, 13, 4]                             # curba în S, văzută de sus în 25388, imaginea 02
YELLOW_HOSE, BROWN = 155, 212


def ovals(path, wide, high, n=28):
    """Tub cu secțiune ovală: `wide` în lungul mașinii, `high` perpendicular pe traseu."""
    d = np.gradient(path, axis=0)
    d /= np.linalg.norm(d, axis=1)[:, None]
    t, out = np.linspace(0, 2*np.pi, n+1)[:-1], []
    for q, e, a, b in zip(path, d, wide, high):
        u = np.array([1., 0, 0])-e*e[0]
        u /= np.linalg.norm(u)
        w = np.cross(e, u)
        out.append(q+np.cos(t)[:, None]*u*a+np.sin(t)[:, None]*w*b)
    return loft(out)


def runner(k):
    x, e, y, b = HEAD[k], BOOT[k], TOP[k], BULGE[k]
    h = ARCH[k]
    p = smooth_path([(x, 672, 129), (x, 677, 148), (x+b*.7, y-h*.2, 180), (x+b, y+h, 214), (e+b*.4+(22 if k == 3 else 0), y+h*.5, 242), (e, y-17, 264), (e, 703, 264)], 5, 24)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    s /= s[-1]
    wide = np.interp(s, [0, .12, .35, .7, .9, 1], [21, 22, 24.5, 24.5, 23, 22.5])
    high = np.interp(s, [0, .12, .35, .7, .9, 1], [21, 21, 22, 22, 22.5, 22.5])
    return ovals(p, wide, high)


def manifold(atlas):
    """820: flanșele și șuruburile vechi, tuburi noi, punți nervurate la capătul dinspre filtru și capsula de vacuum."""
    keep = cut_flanges(atlas)
    cast = [runner(k) for k in range(5)]
    for k in range(4):
        a, b = BOOT[k]+18, BOOT[k+1]-18
        y = min(TOP[k], TOP[k+1])-16 if k != 1 else 719                  # peste puntea 2–3 trece furtunul de aerisire 657
        cast.append(rbox((a, y-11, 251), (b, y, 273), 3))
        for x in np.linspace(a+10, b-10, 4):
            cast.append(rbox((x-2, y-3, 252), (x+2, y+3.5, 272), 1.2))
    for k, y, z in ((0, 706, 164), (1, 706, 164), (3, 733, 196)):        # grinzile dinspre chiulasă, din 25388
        cast.append(rbox((HEAD[k]+8, y-9, z-5), (HEAD[k+1]-8, y+9, z+5), 2.5))
    cast.append(Manifold.batch_hull([box((-1436, 722, 232), (-1350, 736, 236)), box((-1434, 716, 262), (-1362, 728, 268))]))
    cast.append(cylinder((-1397, 728, 250), (-1397, 741, 250), 7, n=20))  # ochiul de pe placa dintre tuburile 4 și 5
    for x, y, z in ((-1701, 789, 190), (-1487, 789, 190), (-1387, 779, 203)):   # bosajele suportului conductelor și al accelerației
        cast.append(cylinder((x, 762 if y > 780 else 750, z), (x, y, z), 13, 11, 32))
    bolts = []
    for k in (0, 1, 3):                                                  # urechile cu șurub de pe tuburi
        q = np.array([BOOT[k]+15., TOP[k]+15+ARCH[k]*.45, 240])
        cast.append(rbox(q-[9, 16, 9], q+[9, 3, 9], 3))
        bolts.append(nut(q+[0, 2.8, 0], q+[0, 8.5, 0], 11)+cylinder(q+[0, 2.6, 0], q+[0, 4, 0], 7.5, n=20))
    # Capsula de vacuum: corp dublu cu margine sertizată, cu axa în lungul mașinii.
    o = (-1692, 799, 266)
    pot = turned([(0, 11), (.5, 17), (4, 18.5), (21, 18.5), (24, 22), (27.5, 24), (32, 24), (35, 21), (46, 19), (54, 14), (56, 5)], o, (1, 0, 0), 44)
    pot -= cylinder((-1696, 799, 266), (-1683, 799, 266), 8, n=24)
    rod = cylinder((-1640, 799, 266), (-1606, 799, 266), 2.6, n=12)
    plate = rbox((-1612, 776, 258), (-1594, 801, 274), 2, axis=2)
    foot = rbox((-1678, 772, 258), (-1662, 784, 274), 2)
    hose = pipe([(-1686, 799, 266), (-1704, 799, 264), (-1724, 806, 250), (-1722, 813, 226), (-1690, 814, 220), (-1610, 812, 232), (-1586, 792, 262)], 5, 14, 12, 5)
    return keep, {ALU: [union(cast), foot], ZINC: bolts, GALV: [pot, rod, plate], RUBBER: [hose]}


def cut_flanges(atlas):
    """Flanșele, șuruburile și atât: tuburile vechi, colectorul și interiorul lor se scot."""
    out = []
    for p in atlas.parts(820):
        v, _, f, *_ = atlas.data_of(p)
        label = np.arange(len(v))
        _, same = np.unique(v.round(2), axis=0, return_inverse=True)
        g = same.ravel()[f]
        label = np.arange(same.max()+1)
        while True:                                                      # componente conexe prin propagarea minimului
            low = label[g].min(1)
            new = label.copy()
            for c in range(3):
                np.minimum.at(new, g[:, c], low)
            if (new == label).all():
                break
            label = new
        far = np.full(len(label), -np.inf)
        np.maximum.at(far, label[same.ravel()], v[:, 2])
        k = far[label[g[:, 0]]] < 140
        if k.any():
            out.append(p if k.all() else atlas.keep(p, k))
    return out


def egr():
    """Supapa EGR: burduf din galerie, tub, colier, corp ruginit cu talpă și capsulă de vacuum."""
    p = smooth_path([(-1586, 662, -168), (-1584, 692, -172), (-1540, 716, -190), (-1478, 734.5, -194)], 2, 24)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    fold = (s > 12) & (s < 60)
    r = np.where(fold, 15+2.4*np.sin(2*np.pi*(s-12)/6.8), 12.5)
    tube = ovals(p[s > 60-2], r[s > 60-2], r[s > 60-2], 24)
    dense = smooth_path([(-1586, 662, -168), (-1584, 692, -172), (-1540, 716, -190), (-1478, 734.5, -194)], 1.2, 24)
    t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(dense, axis=0), axis=1))]
    m = t < 62
    rr = np.where((t > 10) & (t < 60), 15.2+2.3*np.sin(2*np.pi*(t-10)/6.8), 14.5)
    bellows = ovals(dense[m], rr[m], rr[m], 24)
    a = np.array([-1478., 734.5, -194])
    d = np.array([78., 23.5, -4])
    d /= np.linalg.norm(d)
    ring_ = lambda q, e: turned([(-5, 15), (-5, 17.5), (-1.5, 19.5), (1.5, 19.5), (5, 17.5), (5, 15)], q, e, 36)
    base = turned([(0, 21), (6, 21), (8, 17), (14, 16)], (-1586, 660, -168), (0, 1, 0), 32)
    body = turned([(0, 15), (4, 18), (22, 18), (24, 20), (32, 20), (34, 15)], a, d, 32)
    q = a+d*14
    arm = Manifold.batch_hull([cylinder(q+[-12, 0, 0], q+[12, 0, 0], 13, n=24), box((q[0]-16, 688, -170), (q[0]+16, 712, -158))])
    foot = Manifold.batch_hull([box((q[0]-18, 676, -172), (q[0]+18, 700, -156)), box((q[0]-14, 655, -170), (q[0]+14, 676, -158))])
    screw = q+[0, -20, 20]
    neck = a+d*33
    can = turned([(0, 14), (3, 24), (15, 25.5), (17, 32), (21, 32.5), (24, 30), (28, 22), (30, 15.5), (46, 14.5), (48, 11), (48.5, 4)], neck, d, 48)
    side = np.cross(d, [0, 0, 1.])
    for ang in np.radians([30, 150, 270]):                               # ferestrele carcasei capsulei
        e = np.cos(ang)*side+np.sin(ang)*np.cross(d, side)
        can -= cylinder(neck+d*9+e*19, neck+d*9+e*30, 5.5, n=16)
    tip = neck+d*40
    nipple = cylinder(tip+[0, 8, 0], tip+[0, 24, 0], 3, n=12)
    hose = pipe([tip+[0, 18, 0], tip+[2, 30, 1], tip+[14, 34, -14], (-1376, 770, -262), (-1352, 742, -304), (-1330, 737, -318), (-1312, 742, -314)], 4.2, 14, 12, 5)
    hose += cylinder((-1331, 727, -317.5), (-1331, 737, -317.5), 4.2, n=16)+rbox((-1341, 720, -324), (-1319, 729, -311), 2)   # ramificația în T de lângă conectorul albastru
    lugs = [ring_(p[-1]-d*2, d), ring_(dense[np.searchsorted(t, 5)], [0, 1, 0])]
    lugs.append(nut(a-d*2+[0, 0, -18], a-d*2+[0, 0, -30], 9))
    return {BROWN: [body+arm+foot, base], MACHINED: [tube, bellows, can, nipple]+lugs, ZINC: [nut(screw, screw+[0, 0, 7], 11)], RUBBER: [hose]}


def fuel_filter(atlas):
    """651: recipientul vechi; cap turnat cu un colț drept și unul rotunjit, trei racorduri, șurub central și brațul furtunului galben."""
    keep = [dict(p, material=GALV if p['material'] == 95 else p['material']) for p in atlas.parts(651) if p['material'] in (95, 180)]
    old = [p for p in atlas.parts(651) if p['material'] == MACHINED]
    keep += [atlas.keep(p, k) for p in old for k in [atlas.data_of(p)[0][atlas.data_of(p)[2]].mean(1)[:, 1] < 722] if k.any()]
    for k, p in enumerate(keep):                              # recipientul zincat e mai lat, ca în fotografie
        v = atlas.data_of(p)[0]
        keep[k] = atlas.place(p, np.c_[(v[:, 0]+1785)*1.083-1785, v[:, 1], (v[:, 2]-236)*1.083+239])
    flat = lambda s, a, b: s.extrude(b-a).transform(np.array([[1, 0, 0, 0], [0, 0, 1, a], [0, 1, 0, 0]], float))
    cx, cz = -1785., 236.
    disc = CrossSection.circle(36, 64).translate([cx, cz])
    block = CrossSection([[(-1786, 199), (-1750, 199), (-1750, 268), (-1786, 268)]])
    block = block if block.area() > 1 else CrossSection([[(-1786, 268), (-1750, 268), (-1750, 199), (-1786, 199)]])
    plan = CrossSection.batch_hull([disc, block.offset(-5).offset(5)])
    head = flat(plan, 724, 744)+hull(np.vstack([np.c_[q[:, 0], np.full(len(q), y), q[:, 1]] for y, g in ((743.5, 0), (751, -3), (754, -8)) for q in [plan.offset(g).to_polygons()[0]]]))
    arc = CrossSection.circle(25, 48)-CrossSection.circle(20.5, 48)
    arc = arc ^ CrossSection.square([60, 60]).translate([-60, -30])
    head += flat(arc.translate([cx, cz]), 753, 757)
    head += cylinder((cx, 750, cz), (cx, 757.5, cz), 15, 14, 40)
    union_, washers = [], []
    for z in (210, 233, 256):
        head += cylinder((-1762, 748, z), (-1762, 762, z), 9.5, n=28)
        union_.append(cylinder((-1762, 762, z), (-1762, 764, z), 10, n=24)+cylinder((-1762, 764, z), (-1762, 774, z), 8.8, n=24)+nut((-1762, 774, z), (-1762, 783, z), 16, 1))
    bolt = nut((cx, 757, cz), (cx, 767, cz), 22, 1)+cylinder((cx, 757, cz), (cx, 759, cz), 14, n=32)
    # Furtunul crem ajunge la returul injectorului 1, iar conducta scurtă la pompa de alimentare.
    cream = pipe([(-1762, 769, 204), (-1761, 776, 192), (-1749, 786, 180), (-1740.5, 789, 160), (-1740.5, 786, 135), (-1730, 773, 108), (-1712, 767, 100.5)], 4.3, 14, 12, 5)
    feed = pipe([(-1756, 769, 233), (-1744, 769, 234), (-1741, 756, 236), (-1741, 646, 238), (-1743, 635.4, 238), (-1758, 634.6, 238)], 2.4, 5, 12, 5)
    # Brațul galvanizat și inelul de cauciuc al furtunului 1082.
    arm = CrossSection([[(-1772, 268), (-1786, 280), (-1812, 275), (-1838, 268), (-1838, 257), (-1812, 262), (-1790, 262), (-1776, 258)]])
    arm = arm if arm.area() > 1 else CrossSection([[(-1776, 258), (-1790, 262), (-1812, 262), (-1838, 257), (-1838, 268), (-1812, 275), (-1786, 280), (-1772, 268)]])
    bracket = flat(arm, 754, 757)
    screw = nut((-1787, 757, 268), (-1787, 763, 268), 10)
    return keep, {CAST: [head], STEEL: union_+[feed], MACHINED: [bolt], YELLOW_HOSE: [cream], GALV: [bracket], ZINC: [screw]}


def update(atlas):
    for i, (keep, group) in ((820, manifold(atlas)), (651, fuel_filter(atlas))):
        put(atlas, i, group, keep)
    put(atlas, 821, egr(), atlas.parts(821))
    return {
        820: 'Cinci tuburi late, separate, curbate în S și unite prin punți nervurate, cu capsulă de vacuum; flanșele sunt cele vechi',
        821: 'Galeria veche, cu supapa EGR, burduful și capsula ei de vacuum',
        651: 'Cap turnat cu trei racorduri verticale, șurub central, furtun crem și braț pentru furtunul de vacuum; recipientul este cel vechi',
    }
