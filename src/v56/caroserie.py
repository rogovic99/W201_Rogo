"""Traversele și consolele scaunelor față, prinderile de pe tunel și scurgerile de apă de sub parbriz.

Forme: planșele 61/015 și 62/105. Locul traversei, urma ei de sudură, capătul rămas la tunel și întăritura de dedesubt se văd la un
190 E din 1987 cu interiorul scos (The MB Market). Cotele sunt estimate, iar înălțimea traversei vine din golul dintre podea și cadrul
scaunului. Șinele scaunelor stăteau pe podea; aici urcă pe traversă și pe consolele din spate, iar mocheta trece peste traversă.
"""
import numpy as np
from base import module
from bay import across, area, rbox, turned
from kit import A, circle, curve, cylinder, hull, nut, sweep, trail, union
from manifold3d import Manifold
from skin import mirror

FLOOR, STEEL, BLACK, RUBBER, ZINC, PLASTIC = 273, 3, 2, 14, 233, 4
X0, X1 = -404., -322.                                      # traversa pe X
TOP = 250.
HOSE = 746.                                                # furtunul coboară între unitatea ABS și aripă
FRONT, REAR = -390., 175.
WALL = [(190, 190), (175, 215), (159, 240), (152, 252)]    # fața tunelului în dreptul traversei: (z, y)


def lift(x):
    """Cât urcă șina scaunului: 58 mm pe traversă, 29 mm pe consolele din spate."""
    return 29+(REAR-np.asarray(x, float))*(58-29)/(REAR-FRONT)


def strip(path, t, lo, hi, axis='x'):
    """Tablă îndoită după `path`, cu lățimea între `lo` și `hi` pe axa dată."""
    c = trail(path, t/2)
    if axis == 'x':                                        # path în (z, y)
        return across(c, lo, hi)
    return c.extrude(hi-lo).translate([0, 0, lo])          # path în (x, y)


def cross_member():
    path = [(X0-12, 191.2), (X0, 191.2), (X0+3, TOP), (X1-3, TOP), (X1, 191.2), (X1+12, 191.2)]
    s = strip(path, 2, 145, 684, 'z')
    s += area([(X0, 190.4), (X0+3, TOP), (X1-3, TOP), (X1, 190.4)]).extrude(2).translate([0, 0, 682])
    s ^= across(area([*WALL, (690, 252), (690, 190)]), X0-20, X1+20)
    s -= rbox((X0-20, 170, 396), (X1+20, 224, 523), 8, 0)   # trecerea canalului de aer
    s += (rbox((X0-1, 170, 392), (X0+4.5, 228, 527), 10, 0)-rbox((X0-5, 160, 396), (X0+8, 224, 523), 8, 0)) ^ rbox((X0-9, 190.4, 380), (X0+9, 260, 540), 1, 0)
    for k in range(3):                                     # nervurile feței de sus
        s += rbox((X0+20+k*20, TOP-.5, 232), (X0+26+k*20, TOP+2.2, 380), 2.5, 1)
    for z0, z1 in ((176, 214), (536, 574)):                # tălpile șinelor
        c = (z0+z1)/2
        pad = hull(np.array([(x, y, z) for x, e in ((-398, 0), (-354, 0)) for z in (z0, z1) for y in (TOP-1,)]+[(x, 207+lift(x)-.4, z) for x in (-396, -356) for z in (z0+3, z1-3)], float))
        s += pad-cylinder((-388, TOP-8, c), (-388, 290, c), 4.6, n=20)
        s += nut(A(-388, TOP-9, c), A(-388, TOP-1, c), 14, 8)
    return s


def rear_consoles():
    top = float(207+lift(188))-1.2
    inner = strip([(161, top-26), (165, top), (218, top), (222, 191.6), (242, 191.6)], 2, 166, 210)
    inner += hull(np.array([(x, y, z) for x in (166, 168) for y, z in ((191, 192), (191, 221), (top, 219), (top, 166))], float))
    inner += hull(np.array([(x, y, z) for x in (208, 210) for y, z in ((191, 192), (191, 221), (top, 219), (top, 166))], float))
    outer = strip([(502, 191.6), (523, 191.6), (529, top), (583, top), (590, 191.6), (612, 191.6)], 2.2, 170, 206)
    out = []
    for s, c in ((inner, 195), (outer, 555)):
        s -= cylinder((188, top-9, c), (188, top+9, c), 4.6, n=20)
        out.append(s+nut(A(188, top-9, c), A(188, top-1, c), 14, 8))
    return out


def tunnel_brace():
    """Întăritura de sub tunel (61/015:47), consolele ei (:50) și șuruburile (:53)."""
    arch = [(-144, 187.4), (-100, 187.4), (-82, 199), (-55, 211), (-20, 217), (20, 217), (55, 211), (82, 199), (100, 187.4), (144, 187.4)]
    s = strip(arch, 2.6, X0+8, X1-6)
    for x in (X0+8, X1-8.6):
        s += across(area([*[(z, y-1) for z, y in arch[1:-1]], *[(z, y+13) for z, y in arch[1:-1][::-1]]]), x, x+2.6)
    s -= union([cylinder((x, 180, z*122), (x, 190, z*122), 4.6, n=20) for x in (X0+24, X1-22) for z in (-1, 1)])
    for z in (-1, 1):
        s -= rbox((-370, 180, z*110-5), (-356, 260, z*110+5), 4, 1)
    arms, bolts = [], []
    k = strip([(100, 192), (140, 192), (149, 204), (150, 228), (146, 246)], 2, X0+6, X1-4)
    k -= union([rbox((x-9, 206, 130), (x+9, 236, 170), 6, 2) for x in (X0+30, X1-28)])
    for x in (X0+24, X1-22):
        k = k-cylinder((x, 185, 122), (x, 199, 122), 4.6, n=20)+nut(A(x, 193, 122), A(x, 200, 122), 14, 8)
        b = cylinder((x, 184, 122), (x, 204, 122), 4, n=20)+cylinder((x, 184, 122), (x, 186, 122), 9.5, n=30)+nut(A(x, 178, 122), A(x, 184.5, 122), 13)
        bolts += [b, mirror(b)]
    return s, [k, mirror(k)], bolts


def tunnel_top():
    """Consola frânei de mână, suportul lagărului cardanic, prinderile cablurilor și întăriturile suportului din spate."""
    brake = rbox((52, 427, 6), (150, 438.6, 78), 10, 1)-rbox((56, 400, 10), (146, 460, 74), 7, 1)
    brake += rbox((44, 436.4, -2), (158, 438.6, 86), 12, 1)-rbox((56, 400, 10), (146, 460, 74), 7, 1)
    brake += rbox((60, 424, 74), (96, 438, 90), 3, 1)-rbox((62, 420, 70), (94, 436, 88), 3, 1)
    brake += cylinder((78, 410, 83), (78, 438, 83), 4, n=20)
    saddle = strip([(-101, 409), (-60, 409), (-54, 440), (-40, 448), (0, 454), (40, 448), (54, 440), (60, 409), (101, 409)], 2.6, 350, 406)
    for x in (350, 403.4):
        ring = [(-54, 440), (-40, 448), (0, 454), (40, 448), (54, 440)]
        saddle += across(area([*[(z, y+1) for z, y in ring], *[(z*.86, y-11) for z, y in ring[::-1]]]), x, x+2.6)
    for z in (-77, 77):
        saddle -= cylinder((379, 400, z), (379, 420, z), 5.2, n=20)
        saddle += nut(A(379, 410, z), A(379, 420, z), 17, 10.2)
    guide = strip([(28, 454.5), (34, 454.5), (38, 446), (44, 432), (52, 432), (58, 446), (62, 453.5), (70, 451.5)], 2, 440, 462)
    lever = strip([(-8, 456.6), (4, 456.6), (8, 414), (38, 414), (38, 420)], 2.4, 556, 666)-cylinder((600, 405, 20), (600, 420, 20), 5.4, n=20)
    clips = []
    for z, s in ((79, 1), (-41, -1)):
        end = z+3*s
        clips.append(strip([(end-26*s, 455), (end-8*s, 453), (end, 392), (end, 380)], 2.2, 750, 774)-cylinder((762, 387, end-9), (762, 387, end+9), 4.4, n=20))
    return brake, saddle, guide, lever, clips


def rear_rails():
    """Benzile cu găuri de lângă suportul cutiei (61/015:44), cu talpa V48 și peretele care le prinde de podea. Întâi stânga.

    Până la V52 benzile țineau de nodurile podelei și stăteau la 12 mm sub ea, fără prindere. În dreapta au degajare pentru suportul țevii 1233.
    """
    a, b = np.array([-845., 113+47]), np.array([-508., 113.])          # muchia dinspre tunel, în (x, z)
    length = float(np.hypot(*(b-a)))
    d = (b-a)/length
    s = Manifold.cube((length, 14.5, 2))+rbox((0, 0, 0), (length, 2, 32), .01, 0)
    s -= union([cylinder((q, -3, 16), (q, 5, 16), 5, n=20) for q in np.arange(18, length-8, 40)])
    left = s.transform(np.array([[d[0], 0, -d[1], a[0]], [0, 1, 0, 172], [d[1], 0, d[0], a[1]]]))
    return [left, mirror(left)-rbox((-606, 160, -200), (-566, 215, -60), 5, 1)]


def rear_belt():
    """Prinderile închizătoarelor din spate (61/015:71), legătura lor pe sub tunel (:74) și piulițele (:77)."""
    chucks, nuts = [], []
    for z in (-121, 121):
        chucks.append(rbox((938, 543, z-24), (982, 546, z+24), 6, 1)-cylinder((960, 530, z), (960, 550, z), 5.6, n=20))
        chucks.append(hull(np.array([(938, 545, z-24), (938, 545, z+24), (941, 545, z-24), (941, 545, z+24), (925, 516, z-20), (925, 516, z+20), (928, 516, z-20), (928, 516, z+20)], float)))
        nuts.append(nut(A(960, 530.5, z), A(960, 539, z), 17, 10.4)+cylinder((960, 520, z), (960, 548, z), 5, n=20))
    path = [(-143, 541.4), (-98, 541.4), (-60, 500), (-20, 474), (20, 474), (60, 500), (98, 541.4), (143, 541.4)]
    strap = strip([tuple(p) for p in np.array(path, float)], 3, 944, 976)
    for z in (-121, 121):
        strap -= cylinder((960, 530, z), (960, 550, z), 5.6, n=20)
    return chucks, strap, nuts


def drains():
    """Scurgerile 62/105:17 și :20, furtunul din stânga cu brida lui și jgheabul din dreapta cu niturile."""
    def bowl(z0, z1):
        lo, hi = min(z0, z1), max(z0, z1)
        s = hull(np.array([(x, y, z) for x, y in ((-1031, 868), (-983, 868), (-1026, 829), (-986, 829)) for z in ((lo, hi) if y > 850 else (lo+5, hi-5))], float))
        c = hull(np.array([(x, y, z) for x, y in ((-1029, 870), (-985, 870), (-1024, 831), (-988, 831)) for z in ((lo+2, hi-2) if y > 850 else (lo+7, hi-7))], float))
        rim = rbox((-1042, 866, lo-8), (-978, 868.4, hi+8), 8, 1)-rbox((-1029, 860, lo+2), (-985, 875, hi-2), 3, 1)
        return s, c, rim

    def spout(z, side, end):
        route = curve([(-1003, 838, z), (-1003, 812, z+side*32), (-999, 806, z+side*62), *end], 4, 18)
        return sweep(route, circle(11.5, 24)), sweep(route, circle(9.7, 24))
    s, c, rim = bowl(506, 588)
    p, q = spout(576, 1, [(-1000, 800, 700), (-1003, 786, HOSE), (-1003, 764, HOSE)])
    left = s+rim+p-c-q-cylinder((-1003, 760, HOSE), (-1003, 770, HOSE), 9.7, n=30)
    s, c, rim = bowl(-506, -563)
    p, q = spout(-551, -1, [(-999, 742, -676)])
    right = s+rim+p-c-q-cylinder((-999, 738, -676), (-999, 748, -676), 9.7, n=30)
    route = curve([(-1003, 782, HOSE), (-1003, 700, HOSE), (-1003, 620, HOSE-2), (-1010, 560, 734), (-1034, 520, 722), (-1050, 470, 712)], 5, 40)
    hose = sweep(route, circle(14, 26), up=(0, 0, 1))-sweep(np.vstack([route[0]*2-route[1], route[1:-1], route[-1]*2-route[-2]]), circle(11.4, 26), up=(0, 0, 1))
    hose += turned([(0, 11.6), (0, 15.6), (46, 15.6), (48, 14.2), (48, 11.6)], (-1003, 640, HOSE-1.5), (0, 1, 0), 32)
    clip = (cylinder((-1003, 676, HOSE), (-1003, 694, HOSE), 16.2, n=36)-cylinder((-1003, 670, HOSE), (-1003, 700, HOSE), 14.1, n=36))-rbox((-1034, 660, HOSE-7), (-1010, 710, HOSE+7), 1, 1)
    clip += strip([(-988.5, 685), (-976, 685)], 18, HOSE-1, HOSE+1, 'z')+rbox((-977, 668, HOSE-13), (-974.8, 702, HOSE+13), 4, 0)
    # jgheabul: pâlnie triunghiulară, deschisă sus, cu ștuț rotund în colțul de jos
    out = lambda x0, x1, e: hull(np.array([(x, y, z) for x in (x0, x1) for y, z in ((700+e, -642-e), (700+e, -796+e), (560-e*0, -780+e), (560, -752-e))], float))
    gutter = out(-1046, -986, 0)-out(-1044, -988, 2).translate([0, 2, 0])
    gutter += cylinder((-1016, 522, -766), (-1016, 562, -766), 13, n=32)
    gutter -= cylinder((-1016, 515, -766), (-1016, 575, -766), 11, n=32)
    gutter += rbox((-988, 690, -716), (-974.8, 716, -650), 4, 1)-rbox((-986, 680, -720), (-977, 713, -640), 2, 1)
    rivets = [cylinder((-990, 703, z), (-973, 703, z), 3, n=16)+turned([(0, .1), (0, 7), (2, 6), (3.4, .1)], (-986, 703, z), (-1, 0, 0), 24) for z in (-664, -702)]
    return left, right, hose, clip, gutter, rivets


def split(data, axis, value):
    """Taie triunghiurile cu planul dat; toate datele vârfurilor se interpolează."""
    v, f = data
    d = v[:, axis]-value
    s = d[f]
    cut = (s.min(1) < -1e-4) & (s.max(1) > 1e-4)
    keep, more, new = f[~cut], [], []
    n = len(v)
    for t in f[cut]:
        e = d[t]
        k = [j for j in range(3) if np.sign(e[j]) != 0 and all(np.sign(e[j])*np.sign(e[q]) <= 0 for q in range(3) if q != j)][0]
        a, b, c = t[k], t[(k+1) % 3], t[(k+2) % 3]
        pts = []
        for q in (b, c):
            r = d[a]/(d[a]-d[q])
            new.append(v[a]+(v[q]-v[a])*r)
            pts.append(n+len(new)-1)
        more += [(a, pts[0], pts[1]), (pts[0], b, c), (pts[0], c, pts[1])]
    if not new:
        return data
    return np.vstack([v, new]), np.vstack([keep, np.array(more)])


def drape(atlas):
    """Mocheta și izolația trec peste traverse, la aceeași grosime."""
    wall = np.array(WALL, float)

    def rise(p):
        x, z = p[:, 0], np.abs(p[:, 2])
        r = np.clip((x-(X0-9))/8, 0, 1)*np.clip(((X1+9)-x)/8, 0, 1)*np.clip((694-z)/8, 0, 1)
        base = np.interp(z, wall[::-1, 0], wall[::-1, 1])
        # umflătura mochetei peste canalul de aer dispare pe traversă: canalul trece prin ea
        bulge = np.maximum(0, p[:, 1]-206.4)*((z > 340) & (z < 560))
        return r*(np.maximum(0, TOP+1.4-np.maximum(base, 193.))-bulge)
    for i in (771, 773):
        for k, p in enumerate(atlas.parts(i)):
            v, n, f, color, uv = atlas.data_of(p)
            box = v[f]
            near = (box[:, :, 0].max(1) > X0-20) & (box[:, :, 0].min(1) < X1+20) & (box[:, :, 1].min(1) < TOP) & (np.abs(box[:, :, 2]).max(1) > 148)
            if not near.any():
                continue
            cols = [v.astype(float), n.astype(float)]+[np.asarray(a, float) for a in (color, uv) if a is not None]
            data, rest = np.hstack(cols), f[~near]
            g = f[near]
            for axis, values in ((0, (X0-9, X0-5, X0-1, X1+1, X1+5, X1+9)), (2, [s*z for s in (-1, 1) for z in (152, 159, 175, 190, 686, 694)])):
                for value in values:
                    data, g = split((data, g), axis, value)
            f = np.vstack([rest, g]).astype(np.uint32)
            q = data[:, :3]
            h = rise(q)
            m = (np.abs(h) > .01) & (q[:, 1] < TOP)
            q[m, 1] += h[m]
            # normalele zonei mutate se refac din fețe
            touched = m[f].any(1)
            fn = np.cross(q[f[:, 1]]-q[f[:, 0]], q[f[:, 2]]-q[f[:, 0]])
            acc = np.zeros((len(q), 3))
            for j in range(3):
                np.add.at(acc, f[:, j], fn)
            who = np.unique(f[touched])
            ln = np.linalg.norm(acc[who], axis=1)
            data[who[ln > 1e-9], 3:6] = acc[who][ln > 1e-9]/ln[ln > 1e-9][:, None]
            at, c, u = 6, None, None
            if color is not None:
                w = np.asarray(color).shape[1]
                c, at = np.clip(data[:, at:at+w], 0, None), at+w
            if uv is not None:
                u = data[:, at:at+2]
            if c is not None and np.asarray(color).dtype.kind in 'ui':
                c = np.round(c).astype(np.asarray(color).dtype)
            atlas.parts(i)[k] = atlas.primitive(p['material'], q.astype(np.float32), data[:, 3:6].astype(np.float32), f, *([c] if c is not None else [None]), *([u.astype(np.float32)] if u is not None else []))
    for i in (774, 776):                                   # covorașele se opresc înaintea traversei
        for k, p in enumerate(atlas.parts(i)):
            v = atlas.data_of(p)[0].astype(float)
            hi = v[:, 0].max()
            if hi > X0-14:
                m = v[:, 0] > -600
                v[m, 0] = -600+(v[m, 0]+600)*(X0-14+600)/(hi+600)
            # aceleași triunghiuri, ca marginea să rămână închisă; atlas.place le-ar scoate pe cele sub 0,1 mm
            atlas.parts(i)[k] = dict(p, attributes=dict(p['attributes'], POSITION=atlas.append((v/1000).astype(np.float32))))


def rails(atlas):
    for i in (1024, 1036):
        for k, p in enumerate(atlas.parts(i)):
            v = atlas.data_of(p)[0].astype(float)
            x, y = v[:, 0], v[:, 1]
            free = (y > 249) & (((x > -341) & (x < -299)) | ((x > 49) & (x < 91)))
            v[:, 1] = np.where(free, y, y+lift(x))
            atlas.parts(i)[k] = atlas.place(p, v.astype(np.float32))


def patch(atlas):
    from clear import carve
    for i in (960, 961):                                   # benzile cu găuri trec la piesa lor, 61/015:44
        (k, p), = [(k, p) for k, p in enumerate(atlas.parts(i)) if atlas.g['materials'][p['material']]['name'] == 'Oțel zincat mat']
        v, _, f, *_ = atlas.data_of(p)
        atlas.parts(i)[k] = atlas.keep(p, v[f][:, :, 0].min(1) > -500)
    drape(atlas)
    rails(atlas)
    for i, side in ((486, 1), (488, -1)):                  # căptușeala de jos a consolei are decupaj peste capătul traversei
        carve(atlas, i, [(np.array([X0-3, 0, 120.]), np.array([X1+3, TOP+5, 260.]), 0., np.zeros(3))], side)


def parts():
    import noduri
    N, both = noduri.ID, lambda q: [*q, *[mirror(s) for s in q]]
    cm = cross_member()
    brace, arms, bolts = tunnel_brace()
    brake, saddle, guide, lever, clips = tunnel_top()
    chucks, strap, nuts = rear_belt()
    left, right, hose, clip, gutter, rivets = drains()
    return {
        N['traverse']: {FLOOR: both([cm])}, N['console']: {FLOOR: both(rear_consoles())},
        N['intaritura']: {BLACK: [brace], FLOOR: arms, ZINC: bolts},
        N['prinderi_tunel']: {FLOOR: [brake, saddle, guide, lever, *clips]}, N['suport_cutie']: {ZINC: rear_rails()},
        N['prinderi_centuri']: {FLOOR: chucks, BLACK: [strap], ZINC: nuts},
        N['scurgeri']: {PLASTIC: [left, right]}, N['furtun_apa']: {RUBBER: [hose], ZINC: [clip]},
        N['jgheab']: {PLASTIC: [gutter], BLACK: rivets},
    }
