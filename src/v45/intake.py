"""Partea de sus a motorului după fotografiile proprietarului și galeria demontată 25388: 820, 821, 651, 975, 657, 800.

Galeria are cinci tuburi late, separate, care coboară fiecare în manșonul lui de la filtrul de aer. Pe galeria de evacuare stă
supapa EGR. Filtrul de motorină are cap turnat cu trei racorduri orizontale, spre spate. Furtunul radiatorului trece prin fața filtrelor.
Cotele sunt estimate; flanșele galeriei și manșoanele 653 rămân cele vechi și fixează capetele tuburilor.
"""
from bay import *

HEAD = [-1682, -1585, -1488, -1391, -1294]             # axele porturilor din chiulasă
from airbox import BOOT                                # axele manșoanelor de la filtru
TOP = [762, 762, 762, 749, 742]                        # tuburile 4 și 5 stau mai jos, sub tija accelerației 1137
ARCH = [20, 20, 14, 10, 1]                              # cât urcă mijlocul tubului peste umeri, din fotografiile proprietarului
BULGE = [-12, -20, 14, 13, 4]                             # curba în S, văzută de sus în 25388, imaginea 02
YELLOW_HOSE, BROWN = 155, 212
from brakes import RING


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


RISE = 18.                                                # capul filtrului stă mai sus decât în V44; măsurat în fotografii


def fuel_filter(atlas):
    """651: cap turnat, pătrat spre motor și rotund spre aripă, cu trei racorduri spre spate, inscripție, șurub central și suportul furtunului galben."""
    keep = [dict(p, material=GALV if p['material'] == 95 else p['material']) for p in atlas.parts(651) if p['material'] in (95, 180)]
    old = [p for p in atlas.parts(651) if p['material'] == MACHINED]
    keep += [atlas.keep(p, k) for p in old for k in [atlas.data_of(p)[0][atlas.data_of(p)[2]].mean(1)[:, 1] < 722] if k.any()]
    for k, p in enumerate(keep):                              # recipientul zincat e mai lat și mai sus, ca în fotografie
        v = atlas.data_of(p)[0]
        keep[k] = atlas.place(p, np.c_[(v[:, 0]+1785)*1.083-1783, v[:, 1]+RISE, (v[:, 2]-236)*1.083+239])
    flat = lambda s, a, b: s.extrude(b-a).transform(np.array([[1, 0, 0, 0], [0, 0, 1, a], [0, 1, 0, 0]], float))
    plan = lambda q, a, b: flat(CrossSection([q]) if CrossSection([q]).area() > 1 else CrossSection([q[::-1]]), a, b)
    cx, cz, top = -1783., 239., 772.
    rect = lambda x0, x1, z0, z1: CrossSection.square([x1-x0, z1-z0]).translate([x0, z0])
    outline = CrossSection.batch_hull([CrossSection.circle(37, 72).translate([cx, cz]), rect(-1811, -1753, 188, 236).offset(-7).offset(7)])
    soft = lambda q, rows: hull(np.vstack([np.c_[r[:, 0], np.full(len(r), y), r[:, 1]] for y, g in rows for r in [q.offset(g).to_polygons()[0]]]))
    head = flat(outline, 742, 763)+soft(outline, ((762.5, 0), (768, -1.2), (771, -4), (top, -7)))
    ring = CrossSection.circle(29.5, 64)-CrossSection.circle(26.5, 64)      # treapta rotundă din jurul șurubului
    head += flat((ring ^ rect(-29.5, 29.5, -40, 26)).translate([cx, cz]), top-1, top+1.6)
    head += cylinder((cx, top-1, cz), (cx, top+6, cz), 14.5, 13.4, 44)
    ends, clamps, hoses = [], [], []
    for z, r in ((206, 9), (234, 9.5), (260, 9.5)):                        # cele trei racorduri, ca nervuri rotunde pe cap
        head += cylinder((-1776, 766, z), (-1748, 768.5, z), r, n=32)+Manifold.sphere(r, 32).translate([-1776, 766, z])
    head += hull([(x, y, z) for x, y, z in ((-1786, 771, 203), (-1786, 771, 209), (-1757, 771, 198), (-1757, 771, 215), (-1764, 778.5, 203), (-1757, 778.5, 209))])
    for x, z, y in ((-1766, 206, 776), (-1763, 234, 775)):                   # dopurile mici de turnare
        head += cylinder((x, y-4, z), (x, y+2.4, z), 5, 4.6, 24)
    text = lambda t, x, z, h, w: letters(t, np.array([[1, 0, 0, x], [0, 0, 1, top], [0, -1, 0, z]], float), h, .7, w)
    head += text('MERCEDES-BENZ', -1802, 196.6, 3.6, .17)+text('601 092', -1806, 202.2, 3.6, .17)
    head += (cylinder((-1806, top-.3, 194.8), (-1806, top+.7, 194.8), 2.1, n=24)-cylinder((-1806, top, 194.8), (-1806, top+1, 194.8), 1.6, n=24))
    bolt = nut((cx, top+5.5, cz), (cx, top+14.5, cz), 19.5, 1)+cylinder((cx, top+5.5, cz), (cx, top+7, cz), 12.4, n=36)
    # Racordul 1: inel cu șurub și furtunul textil crem către returul injectorului 1.
    ends.append(cylinder((-1748, 768.5, 206), (-1746.5, 768.5, 206), 8.6, n=28)+cylinder((-1746.5, 768.5, 206), (-1739.5, 768.5, 206), 7.6, n=28)+nut((-1739.5, 768.5, 206), (-1735, 768.5, 206), 14))
    route = smooth_path([(-1743, 769, 200), (-1743, 772, 193), (-1743.5, 782, 183), (-1742, 789.5, 170), (-1740.5, 789, 155), (-1740.5, 786, 135), (-1730, 773, 108), (-1712, 767, 100.5)], 3, 14)
    cream = [sweep(route, circle(4.2, 14)), *woven(route, 4.1, 7, 24, .3)]
    # Racordurile 2 și 3: ștuțuri cu coliere. Conducta spre pompa de alimentare este cea veche; furtunul al treilea coboară pe un drum presupus.
    for z in (234, 260):
        ends.append(cylinder((-1748, 768.5, z), (-1741, 768.5, z), 4.4, n=24))
    line = lambda z, last: [(-1746.5, 768.5, z), (-1743, 767.5, z+.2), (-1741.5, 757, z+1), (-1741.5, 742, z+2)]+last
    hoses.append(pipe(line(234, [(-1741.5, 726, 237.5)]), 5.6, 7, 18, 4))
    hoses.append(pipe(line(260, [(-1746, 702, 261), (-1749, 664, 261)]), 5.6, 7, 18, 4))
    feed = pipe([(-1741.5, 740, 236), (-1741.4, 720, 238), (-1741, 646, 238), (-1743, 635.4, 238), (-1758, 634.6, 238)], 2.4, 5, 12, 5)
    clamps.append(turned([(-3, 5.4), (-3, 6.6), (3, 6.6), (3, 5.4)], (-1741.5, 731, 237), (0, 1, -.12), 28))
    # Suportul: ureche îndoită în spate, placă lată cu două șuruburi, apoi braț îngust care coboară la inelul de cauciuc.
    plate_ = plan([(-1744, 252), (-1744, 271), (-1757, 274), (-1764, 280), (-1777, 278), (-1788, 279), (-1793, 278), (-1791, 270), (-1786, 262), (-1777, 259), (-1768, 260), (-1760, 252)], 777.5, 779.7)
    rows = [((-1788, 778.6, 271), 7.6), ((-1797, 784, 275), 6), ((-1807, 787.4, 279), 5.2), ((-1816, 786, 283), 5), ((-1823, 780.5, 287), 5), ((-1827.5, 773, 290.5), 5), ((-1830, 766, 293), 4.6)]
    pts, wide = np.array([q for q, _ in rows], float), [w for _, w in rows]
    t = np.gradient(pts, axis=0)
    t /= np.linalg.norm(t, axis=1)[:, None]
    across = np.cross(t, [0, 1., 0])
    across /= np.linalg.norm(across, axis=1)[:, None]
    n = np.cross(across, t)
    edge = [np.array([q+a*w-m*1.1, q+a*w+m*1.1, q-a*w+m*1.1, q-a*w-m*1.1]) for q, a, m, w in zip(pts, across, n, wide)]
    arm = union([hull(np.vstack(edge[k:k+2])) for k in range(len(edge)-1)])
    tab = box((-1746.2, 777.5, 254), (-1744, 786, 270))+box((-1746, 784, 254), (-1735, 786, 270))-box((-1743, 780, 260), (-1738, 790, 264))
    post = cylinder((-1780, top-1, 268), (-1780, 777.5, 268), 7, n=28)+cylinder((-1752, 766, 266), (-1752, 777.5, 266), 6.4, n=28)
    screws = [nut((-1780, 779.7, 268), (-1780, 786, 268), 10)+cylinder((-1780, 779.6, 268), (-1780, 780.9, 268), 7.4, n=28)]
    ring_ = turned([(-6, 6.4), (-6, 14), (-5, 15), (-1.8, 15), (-1.4, 12), (1.4, 12), (1.8, 15), (5, 15), (6, 14), (6, 6.4)], RING, (-.13, -.12, -1), 40)
    return keep, {CAST: [head, post], STEEL: ends+[feed], MACHINED: [bolt], YELLOW_HOSE: cream, GALV: [plate_+tab, arm, *clamps], ZINC: screws, RUBBER: [ring_, *hoses]}


def update(atlas):
    for i, (keep, group) in ((820, manifold(atlas)), (651, fuel_filter(atlas))):
        put(atlas, i, group, keep)
    put(atlas, 821, egr(), atlas.parts(821))
    return {
        820: 'Cinci tuburi late, separate, curbate în S și unite prin punți nervurate, cu capsulă de vacuum; flanșele sunt cele vechi',
        821: 'Galeria veche, cu supapa EGR, burduful și capsula ei de vacuum',
        651: 'Cap turnat cu inscripție și trei racorduri spre spate, șurub central, furtun crem împletit și suport cu inel de cauciuc pentru furtunul galben',
    }
