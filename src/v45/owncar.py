"""Corecții după fotografiile compartimentului motor trimise de proprietar: 163–166, 427, 655, 656, 932, 933, 1078.

Bateria stă transversal, iar peretele din dreapta merge în diagonală de la peretele frontal pe lângă turn, care rămâne în
compartimentul bateriei. Tubul de admisie este lung și gofrat. Capacul motorului are nervuri, stea și prag. Cote estimate.
"""
import airbox
from bay import *
from towers import shelf, step

PAINT, SEAL, GREY = 15, 14, 213
GALV_OLD = 183                                                            # agrafele erau galbene; pe mașină sunt argintii
YELLOW = dict(name='Etichetă galbenă', doubleSided=True, pbrMetallicRoughness=dict(baseColorFactor=[.85, .68, .015, 1], metallicFactor=0, roughnessFactor=.42))


# ---------------------------------------------------------------- tubul de admisie
def intake():
    """Tub gofrat de la carcasa filtrului în jos, printre filtrul de ulei și unitatea ABS, până lângă radiator."""
    p = smooth_path([(-1700, 689, 414), (-1722, 689, 412), (-1762, 688, 403), (-1826, 662, 408), (-1858, 598, 420), (-1863, 548, 414), (-1884, 504, 404)], 1.04, 45)
    d = np.gradient(p, axis=0)
    d /= np.linalg.norm(d, axis=1)[:, None]
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    u, out, bore = np.cross(d[0], [0, 1, 0]), [], []
    ribbed = step(60, 64, s)*step(216, 210, s)                          # nervuri dese, apoi manșoane netede, ca în fotografii
    r = 35.3+ribbed*(.7+1.6*np.sin(2*np.pi*s/5.4))+1.6*(s > s[-1]-10)+1.8*(abs(s-222) < 5)+1.2*(s > 262)
    c = circle(1, 40)
    for q, e, k in zip(p, d, r):
        u = u-e*(u@e)
        u /= np.linalg.norm(u)
        w = np.cross(e, u)
        ring_ = c[:, :1]*u+c[:, 1:]*w
        out.append(q+ring_*k)
        bore.append(q+ring_*31.5)
    bore[0], bore[-1] = bore[0]-d[0]*3, bore[-1]+d[-1]*3
    return {PLASTIC: [loft(out)-loft(bore)]}


# ---------------------------------------------------------------- peretele din dreapta
LINE = [(-1000., -246.), (-1100., -246.), (-1220., -297.), (-1426., -430.), (-1490., -470.), (-1515., -532.), (-1515., -640.)]


def track():
    p = smooth_path([(x, 0, z) for x, z in LINE], 6, 45)[:, [0, 2]]
    d = np.gradient(p, axis=0)
    d /= np.linalg.norm(d, axis=1)[:, None]
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    return p, np.c_[-d[:, 1], d[:, 0]], s


def seal_height(x, z):
    """Mijlocul chederului, sub izolația capotei."""
    y = np.interp(x, [-1573, -1545, -1515, -1486, -1460, -1426, -1400, -1300, -1200, -1150, -1112], [796, 800, 805, 812, 820, 829.5, 838, 852, 859, 862, 862])
    return np.where(z < -532, y+np.interp(z, [-640, -532], [-1.5, 0]), y)


def wall(hole):
    """Panou vertical cu nervură ondulată, urcat peste umărul turnului."""
    p, side, s = track()
    rings = []
    for (x, z), n, t in zip(p, side, s):
        if z < -588:
            break
        high = float(seal_height(x, z))-9 if x < -1108 else np.interp(x, [-1000, -1070, -1090, -1108], [801, 832, 838, 841])
        low = np.interp(x, [-1498, -1446, -1438, -1380, -1326], [752, 752, 706, 640, 545])
        if x < -1498:
            low = max(low-(low-shelf(x, abs(z)))*step(-1498, -1514, x), shelf(x, abs(z)))
        low = min(low, high-24)
        room = step(60, 120, high-low)
        mid = (high-46*room+6*np.sin(2*np.pi*t/62)*room) if room else (low+high)/2
        a, w = 4.2*room+.01, 6*room+1
        prof = [(-.8, low), (-.8, mid-2*w), (-.8-a, mid-w*.6), (-.8-a, mid+w*.6), (-.8, mid+2*w), (-.8, high),
                (.8, high), (.8, mid+2*w), (.8-a, mid+w*.6), (.8-a, mid-w*.6), (.8, mid-2*w), (.8, low)]
        rings.append(np.array([[x+n[0]*k, y, z+n[1]*k] for k, y in prof]))
    sheet = loft(rings)
    for q, d, r in hole:
        sheet -= cylinder(q-d*20, q+d*20, r, n=32)
    return sheet


def floor():
    p, _, _ = track()
    edge = [q for q in p if q[0] > -1340]
    s = CrossSection([[(q[0], -q[1]) for q in edge]+[(-1372, 380), (-1386, 500), (-1386, 584), (-1000, 584)]][::1])
    if s.area() < 1:
        s = CrossSection([[(q[0], -q[1]) for q in edge][::-1]+[(-1000, 584), (-1386, 584), (-1386, 500), (-1372, 380)]])
    s -= CrossSection([[(-1338, 570), (-1298, 570), (-1298, 600), (-1338, 600)]])
    return s.extrude(1.6).transform(np.array([[1, 0, 0, 0], [0, 0, 1, 546.6], [0, -1, 0, 0]], float))


def grommet(q, d, r, inner):
    ring_ = turned([(-6, r+3), (-1.6, r+4), (-1.5, r-.2), (1.5, r-.2), (1.6, r+4), (6, r+3)], q, d, 32)
    return ring_-cylinder(q-d*9, q+d*9, inner, n=24)


def seal():
    p, side, _ = track()
    keep = p[:, 0] < -1111
    p, side = p[keep], side[keep]
    y = seal_height(p[:, 0], p[:, 1])
    half = np.where(p[:, 1] < -532, np.interp(p[:, 1], [-640, -532], [8.5, 14]), np.interp(p[:, 0], [-1515, -1426], [14, 16.5]))
    t = np.linspace(0, 2*np.pi, 25)[:-1]
    bulb = [np.c_[c[0]+n[0]*10*np.cos(t)*(1+.12*np.sin(t)), h+k*np.sin(t), c[1]+n[1]*10*np.cos(t)*(1+.12*np.sin(t))] for c, n, h, k in zip(p, side, y, half)]
    on = p[:, 1] > -586
    clip_ = [np.array([[c[0]+n[0]*a, h+b, c[1]+n[1]*a] for a, b in ((-4, -5), (-4, -24), (4, -24), (4, -5))]) for c, n, h in zip(p[on], side[on], y[on])]
    return {SEAL: [loft(bulb), loft(clip_)]}


def loom():
    """Capătul cablajului din cheder coboară pe fața dinspre motor a peretelui, până la conectorul albastru."""
    out = []
    for k in (-1, 0, 1):
        points = [(-1086, 820, -206), (-1089, 820, -220), (-1108, 818, -232), (-1132, 813, -243), (-1185, 792, -262), (-1260, 764, -302), (-1322, 746, -338)]
        q = np.array(points, float)+[0, 7.4*k, 0]
        out.append(pipe(list(q)+[[-1337-7*k, 734, -345], [-1337-7*k, 712, -345]], 3.7, 16, 10, 6))
    n = np.array([-.501, 0, .866])
    m = np.c_[[.866, 0, .5], [0, 1, 0], n, np.array([-1337, 0, -361.])+n*2]
    place = lambda s: s.transform(m)
    black = [place(rbox((-24, 672, 0), (24, 706, 20), 3)), place(rbox((-14, 704, 5), (14, 720, 19), 3))]
    blue = place(rbox((-20, 684, 17), (20, 701, 27), 2))
    return out, black, blue


# ---------------------------------------------------------------- bateria transversală
OLD, NEW = np.array([-1115., 0, -485.5]), np.array([-1090., 0, -440.])
TURN = np.array([[0, 0, -1.], [0, 1, 0], [1, 0, 0]])


def turned_part(atlas, p, drop=0.):
    v, n, f, c, uv = atlas.data_of(p)
    return atlas.primitive(p['material'], (v-OLD)@TURN.T+NEW-[0, drop, 0], n@TURN.T, f, c)


def battery():
    x0, x1, z0, z1 = -1183., -997., -579., -301.
    case = [rbox((x0+4, 562, z0+4), (x1-4, 726, z1-4), 6), rbox((x0-1, 562, z0+1), (x1+1, 573, z1-1), 4), rbox((x0, 722, z0), (x1, 741, z1), 6)]
    case.append(rbox((x0+48, 738, z0), (x1, 758, z1), 5))                # treapta din spate, mai înaltă
    for z in np.linspace(z0+30, z1-30, 9):                               # nervurile feței dinspre motor
        case.append(box((x0+2, 590, z-1.5), (x0+6, 715, z+1.5)))
    top = union(case)
    top -= rbox((-1124, 747, -516), (-1072, 770, -372), 4)               # locașul mânerului
    rim = rbox((-1131, 750, -526), (-1065, 763, -362), 5)-rbox((-1124, 740, -516), (-1072, 780, -372), 4)
    black = [box((-1058, 757.6, -500), (-1001, 758.7, -304))]
    grey = [box((-1058, 757.6, -576), (-1001, 758.6, -502))]
    plane = lambda x, z: np.array([[0, 1, 0, x], [0, 0, 1, 758.9], [1, 0, 0, z]], float)
    red, white = [letters('BOSCH', plane(-1039, -392), 17, .5, .2)], [letters('S5', plane(-1038, -492), 15, .5, .16)]
    posts = [cylinder((-1146.5, 739, z), (-1146.5, 757, z), 9.5, 8.5, 32) for z in (-545, -345)]
    return {GREY: [top, rim]+grey, 23: black, RED: red, WHITE: white, 25: posts}


def crossing(atlas, i, spot):
    """Locul în care traseul i trece prin panou: centru, direcție și raza ocupată."""
    v = np.vstack([atlas.data_of(p)[0] for p in atlas.parts(i)])
    p, side, _ = track()
    v = v[np.linalg.norm(v-np.asarray(spot, float), axis=1) < 45]
    k = np.linalg.norm(v[:, None, [0, 2]]-p[None], axis=2).argmin(1)
    off = ((v[:, [0, 2]]-p[k])*side[k]).sum(1)
    near = v[abs(off) < 14]
    d = np.linalg.svd(v-v.mean(0))[2][0]
    c = near.mean(0)
    r = np.linalg.norm(np.cross(near-c, d), axis=1).max()
    return c, d, r


def cables(atlas):
    """164 și 165: colierele vechi, rotite odată cu bateria; trasee noi până la cablul existent și la caroserie."""
    keep = [turned_part(atlas, p, 17) for p in atlas.parts(164) if p['material'] == 27]
    old = [p for p in atlas.parts(164) if p['material'] in (2, 5)]
    v = atlas.data_of(old[0])[0]
    start = v[abs(v[:, 2]+190) < 14].mean(0)
    after = v[abs(v[:, 2]+150) < 14].mean(0)
    keep += [atlas.keep(p, k) for p in old for k in [atlas.data_of(p)[0][atlas.data_of(p)[2]].mean(1)[:, 2] > -190] if k.any()]
    r = np.linalg.norm(np.cross(v[abs(v[:, 2]+190) < 14]-start, (after-start)/np.linalg.norm(after-start)), axis=1).max()
    a = start+(after-start)*.4
    plus = [(-1147, 757, -345), (-1172, 760, -340), (-1199, 735, -334), (-1204, 650, -330), (-1196, 606, -306), (-1168, 602, -262), start-[4, 4, 22], start, a]
    put(atlas, 164, {BLACK: [pipe(plus, r, 24, 14, 6)]}, keep)
    lug = [turned_part(atlas, p, 17) for p in atlas.parts(165) if p['material'] == 25]
    minus = [(-1147, 757, -545), (-1172, 758, -541), (-1201, 738, -532), (-1207, 650, -528), (-1210, 562, -526), (-1224, 552, -526), (-1240, 551.5, -526)]
    end = np.array([-1246., 548.2, -526])
    put(atlas, 165, {BLACK: [pipe(minus, 5.5, 18, 12, 6)], STEEL: [cylinder(end, end+[0, 3, 0], 10, n=24)+nut(end+[0, 3, 0], end+[0, 9, 0], 13)]}, lug)
    q = np.array([-1182., 604., -284.])
    return [(q, np.array([.53, -.06, .845])/np.linalg.norm([.53, -.06, .845]), r)]


def front_branch(atlas):
    """427, partea din stânga față: ramura veche trecea peste releul de bujii; se oprește acum la mufa mică de lângă aripă."""
    out = []
    for p in atlas.parts(427):
        v, _, f, *_ = atlas.data_of(p)
        c = v[f].mean(1)
        m = ~((c[:, 0] > -1662) & (c[:, 0] < -1450) & (c[:, 2] > 300) & (c[:, 2] < 598.5))
        if m.any():
            out.append(atlas.keep(p, m))
    return out


def small_plug():
    """Mufa pătrată din fața turnului, pe un suport cu șurub; locul triangulat este (-1641, 722, 625)."""
    turn = lambda m: m.rotate([0, 35, 0]).translate([-1629, 0, 629])
    body = rbox((-17, 706, -15), (17, 720, 15), 3)+rbox((-12, 719, -10), (12, 723, 10), 2)
    body -= rbox((-9, 722, -7), (9, 725, 7), 1.5)
    tab = box((-13, 703.5, -13), (13, 706, 13))+box((-13, 651, 11), (13, 706, 13))+box((-13, 651, 11), (13, 653, 26))
    bolt = cylinder((0, 652.5, 20), (0, 654, 20), 5.5, n=20)+nut((0, 654, 20), (0, 658, 20), 8)
    wire = pipe([(-1648, 730, 597), (-1650, 729, 604), (-1650, 722, 613), (-1643, 714, 619), (-1636, 713, 624)], 4.6, 8, 12, 3)
    return {BLACK: [turn(body), wire], GALV: [turn(tab)], ZINC: [turn(bolt)]}


def terminal(atlas):
    """427: capătul rămas liber intră într-o clemă neagră prinsă de pasajul roții."""
    v = np.vstack([atlas.data_of(p)[0] for p in atlas.parts(427)])
    v = v[(v[:, 0] > -1275) & (v[:, 1] < 790) & (v[:, 2] < -560)]
    end = v[v[:, 2] > v[:, 2].max()-8].mean(0)
    back = v[(v[:, 2] < end[2]-9) & (v[:, 2] > end[2]-22)].mean(0)
    body = rbox((-1282, 690, -597), (-1222, 722, -566), 4)
    for x in (-1270, -1252, -1234):
        body -= cylinder((x, 706, -570), (x, 706, -560), 5, n=20)
    screws = [cylinder((x, 706, -572), (x, 706, -567.5), 4, n=18) for x in (-1270, -1252, -1234)]
    route = [back, end, [-1240, end[1]-12, -575], [-1246, 735, -580], [-1246, 718, -580]]
    extra = small_plug()
    put(atlas, 427, {BLACK: [body, pipe(route, 5, 8, 14, 5)]+extra[BLACK], ZINC: screws+extra[ZINC], GALV: extra[GALV]}, front_branch(atlas))


# ---------------------------------------------------------------- capacul filtrului de aer
def filter_lid():
    """Buză dreaptă spre motor, un rând de pene triunghiulare, apoi o față netedă înclinată spre aripă."""
    x0, x1, z0, z1 = airbox.X0, airbox.X1, 290., 446.
    plan = airbox.plan(z0=z0, z1=z1)
    flat = lambda s, a, b: s.extrude(b-a).transform(np.array([[1, 0, 0, 0], [0, 0, 1, a], [0, 1, 0, 0]], float))
    body = flat(plan, 737, 800)
    along = lambda pts: hull([(x, y, z) for x in (x0-9, x1+9) for z, y in pts])
    top = along([(280, 700), (280, 782), (313, 782), (313, 700)])+along([(312, 700), (312, 773), (367, 775), (367, 700)])
    top += along([(366, 700), (366, 783), (371, 787), (398, 784), (418, 773), (456, 760), (456, 700)])
    body = body ^ top
    rim = flat(plan.offset(2.5), 737, 745)
    wedges = [hull([(x-8, 772, 311), (x+8, 772, 311), (x-8, 781.5, 311), (x+8, 781.5, 311), (x, 772, 362), (x, 775.6, 362)]) for x in np.linspace(x0+34, x1-30, 9)]
    front = [hull([(x0+1, 748, z-5), (x0+1, 748, z+5), (x0+1, 770, z), (x0-1.6, 748, z-5), (x0-1.6, 748, z+5)]) for z in (330, 372, 414)]
    solid = body+rim+union(wedges)+union(front)
    return {PLASTIC: [solid-flat(plan.offset(-3.5), 730, 755)]}


# ---------------------------------------------------------------- eticheta servofrânei
def label(atlas):
    """Plăcuță dreaptă pe fața servofrânei, deasupra rezervorului. Rândul scris de mână nu se citește; este redat prin liniuțe."""
    from brakes import S
    x = -1110.6
    at_ = lambda z, y: np.array([[0, 0, -1, x], [0, 1, 0, y], [1, 0, 0, z]], float)
    turn = np.array([[1, 0, 0, 0], [0, np.cos(.05), -np.sin(.05), 0], [0, np.sin(.05), np.cos(.05), 0]])
    c = np.array([0, 758.5, 413.])
    place = lambda m: m.translate((-c).tolist()).transform(turn).translate((c+[S, 0, 0]).tolist())
    patch = rbox((x, 750, 386), (x+5, 767, 440), 2.5, 0)
    ring = (CrossSection.circle(3.9, 32)-CrossSection.circle(3.3, 32)).extrude(.5).transform(at_(410.5, 758.8))
    star = [hull([(x-d, 758.8+r*np.sin(t)+w*np.cos(t), 410.5+r*np.cos(t)-w*np.sin(t)) for d in (-.1, .5) for r, w in ((0, .7), (0, -.7), (3.5, 0))]) for t in np.radians([90, 210, 330])]
    text = [letters('Girling', at_(389, 759.6), 5, .5, .17), letters('003', at_(421, 761), 3, .5, .15), letters('430', at_(416.5, 753.8), 3.2, .5, .13), ring]
    dashes = [box((x-.4, 753.6+.5*(k % 2), 389+3.1*k), (x+.1, 754.3+.5*(k % 2), 391.2+3.1*k)) for k in range(6)]
    keep = [p for p in atlas.parts(1078) if p['material'] != LABEL]
    atlas.g['materials'].append(YELLOW)
    put(atlas, 1078, {len(atlas.g['materials'])-1: [place(patch)], 23: [place(union(text+star+dashes))]}, keep)


def update(atlas):
    put(atlas, 656, intake())
    lid, wire = filter_lid(), airbox.clips()
    put(atlas, 655, {PLASTIC: lid[PLASTIC]+wire[airbox.CASE], airbox.WIRE: wire[airbox.WIRE]})
    terminal(atlas)
    holes = cables(atlas)
    trunk = crossing(atlas, 284, (-1125, 782, -250))
    left932 = [p if k.all() else atlas.keep(p, k) for p in atlas.parts(932) for k in [atlas.data_of(p)[0][atlas.data_of(p)[2]].mean(1)[:, 2] > 0] if k.any()]
    left933 = [p if k.all() else atlas.keep(p, k) for p in atlas.parts(933) 
               for c in [atlas.data_of(p)[0][atlas.data_of(p)[2]].mean(1)] for k in [c[:, 2] > (-212 if p['material'] == 210 else -350)] if k.any()]
    cut = [(q, d, r+4) for q, d, r in (trunk, *holes)]
    rubber = [grommet(q, d, r+4, max(r-1, 3)) for q, d, r in (trunk, *holes)]
    put(atlas, 932, {PAINT: [mesh(wall(cut), 34), floor()], RUBBER: rubber}, left932)
    wires, black, blue = loom()
    put(atlas, 933, {**seal(), 210: wires, BLACK: black, LABEL: [blue]}, left933)
    put(atlas, 163, battery())
    parts = [turned_part(atlas, p) for p in atlas.parts(166)]
    atlas.g['meshes'][atlas.g['nodes'][166]['mesh']]['primitives'] = parts
    label(atlas)
    return {
        163: 'Baterie așezată transversal, carcasă gri cu treaptă, locaș de mâner și bandă de etichetă, ca pe mașina proprietarului',
        164: 'Colier la borna dinspre motor și traseu nou prin perete; de la motor în jos cablul este cel vechi',
        165: 'Colier la borna dinspre aripă și cablu scurt până la podeaua compartimentului',
        166: 'Cadrul vechi, rotit odată cu bateria',
        427: 'Traseul vechi, cu capătul din dreapta legat la o clemă pe pasajul roții și cu ramura din stânga oprită la mufa mică din fața turnului',
        655: 'Capac cu un rând de pene triunghiulare spre motor și față netedă spre aripă; clemele sunt cele din V45',
        656: 'Tub lung gofrat, de la carcasa filtrului în jos printre filtrul de ulei și unitatea ABS',
        932: 'Perete diagonal în dreapta, cu nervură ondulată, care lasă turnul în compartimentul bateriei; în stânga, linia din V45',
        933: 'Chederul din dreapta urmează peretele diagonal și ocolește turnul prin față, iar cablajul coboară la un conector albastru; în stânga ocolește servofrâna',
        1078: 'Servofrână cu două carcase ambutisate, margine sertizată, email negru și etichetă galbenă',
    }
