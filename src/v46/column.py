"""Coloana de direcție: axul de sus în manta, articulația elastică, axul de jos cu țeavă gofrată și burduful din peretele despărțitor.

Forma vine din coloanele demontate 38767, 42852 și 53957, burduful 53958 și cuplajul 38794. Scara vine din șurubul M8 (Ø13) și din rulmentul de 25 mm din planșa 46/075.
Capătul de la volan și înclinarea vin din desenul de fabrică al lui 190 D (volan la circa 1.070 mm în spatele axei față).
"""
import numpy as np
from shop import *

SEAT = np.array([-452., 825., 344.])                        # capătul canelurilor pentru volan
TILT = np.radians(25.)
FRONT = np.array([-452-805*np.cos(TILT), 825-805*np.sin(TILT), 358.])
D = (FRONT-SEAT)/np.linalg.norm(FRONT-SEAT)                  # de la volan spre casetă
SIDE = np.array([0, 0, 1.])-D*D[2]
SIDE /= np.linalg.norm(SIDE)
UP = np.cross(SIDE, D)
UP = UP if UP[1] > 0 else -UP
EARS = 212.                                                 # t, urechile de prindere pe grinda bordului
JACKET, LIGHT, IRON, MACHINE = 2, 155, 180, 182


def point(t, a=0., b=0.):
    """t mm de la volan spre casetă, a spre stânga, b în sus, perpendicular pe ax."""
    return SEAT+D*t+SIDE*a+UP*b


def put_down(shape):
    """Din (t, stânga, sus) în mașină."""
    return shape.transform(np.c_[D, SIDE, UP, SEAT])


def tube(t0, t1, r, bore=0, n=48):
    s = cylinder(point(t0), point(t1), r, n=n)
    return s-cylinder(point(t0-1), point(t1+1), bore, n=n) if bore else s


def lathe(profile, n=56):
    return turned([(t, r) for t, r in profile], SEAT, D, n)


def across_axis(contour, t0, t1):
    """Contur în (stânga, sus), gros pe direcția axului."""
    return contour.extrude(t1-t0).transform(np.c_[SIDE, UP, D, point(t0)] if np.linalg.det(np.c_[SIDE, UP, D]) > 0 else np.c_[SIDE, UP, D, point(t0)])


# Ramura contactului: iese spre dreapta șoferului și urcă spre fața mașinii.
LOCK = np.array([-582., 787., 187.])                         # centrul rozetei din bord
BRANCH = 200.                                                # t, unde ramura atinge mantaua
LOCK_AXIS = np.array([1., 0, 0])
NECK = LOCK+np.array([-65., 0., 0])                          # axul gâtului, în corpul contactului


def branch_axis():
    p = NECK
    t = (p-SEAT)@D
    q = point(t-14)
    d = (q-p)/np.linalg.norm(q-p)
    return p, q, d


def disc_coupling(origin, d, turn):
    """Cuplaj elastic: disc de cauciuc cu patru urechi, doi bolți pe fiecare parte. Întoarce discul și cadrul."""
    d = d/np.linalg.norm(d)
    x = np.cross(d, [0, 0, 1.]); x /= np.linalg.norm(x)
    y = np.cross(d, x)
    c, s = np.cos(turn), np.sin(turn)
    x, y = c*x+s*y, -s*x+c*y
    return np.c_[x, y, d, origin]


def yoke(length, bore, flat=False, ear=1):
    """Furcă forjată: butuc despicat cu șurub M8 și flanșă cu doi bolți nituiți. Butucul merge de la 0 spre -length."""
    hub = pin((0, 0), -length, 0, 14.5)+rbox((6, -11, -length+2), (25, 11, -length+20), 4, 1)
    flange = up(CrossSection.batch_hull([disc((-21, 0), 9.5), disc((0, 0), 16), disc((21, 0), 9.5)]), -6, 0)
    s = hub+flange
    s -= rbox((0, -1.6, -length-1), (30, 1.6, -6.2), .3, 1)
    s -= pin((0, 0), -length-1, 1, bore)
    if flat:
        s += rbox((-bore-1, -bore, -length+1), (-bore+2.2, bore, -7), .3, 1)
    s -= cylinder([18.5, -14, -length+11], [18.5, 14, -length+11], 4.2, n=20)
    rivets = [pin((k*21, 0), -8.5, 15.4, 5.2, 24)+pin((k*21, 0), -8.4, -6, 8, 28) for k in (1, -1)]
    screw = turned([(0, 6.5), (7.4, 6.5), (8, 5.8)], (18.5, 11.2, -length+11), (0, 1, 0), 28)-nut(np.array([18.5, 16, -length+11.]), np.array([18.5, 21, -length+11.]), 6)
    screw += cylinder([18.5, -13, -length+11], [18.5, 12, -length+11], 4, n=20)
    ring = cylinder([18.5, 11.05, -length+11], [18.5, 11.2, -length+11], 6, n=20)
    return s, rivets, screw+ring


def rubber_disc(t0, t1):
    c = shape([(-31, -20), (-20, -31), (20, -31), (31, -20), (31, 20), (20, 31), (-20, 31), (-31, 20)], 9)
    s = up(c, t0, t1)+up(c.offset(-2.5), t0-1.3, t1+1.3)
    return s-pin((0, 0), t0-2, t1+2, 11)


def coupling(origin, d, turn, back, forward):
    """Cuplaj complet; back și forward dau (lungimea butucului, alezajul, tăietura plată). Butucul din față e pe direcția d."""
    frame = disc_coupling(origin, d, turn)
    flip_ = np.array([[1, 0, 0, 0], [0, -1, 0, 0], [0, 0, -1, 0]], float)
    quarter = np.array([[0, -1, 0, 0], [1, 0, 0, 0], [0, 0, 1, 0]], float)
    near = yoke(*back)
    far = yoke(*forward)
    move = lambda s, *ms: [s := s.transform(m) for m in ms][-1]
    n = [move(q, np.c_[np.eye(3), [0, 0, -7.2]], frame) if not isinstance(q, list) else [move(p, np.c_[np.eye(3), [0, 0, -7.2]], frame) for p in q] for q in near]
    f = [move(q, np.c_[np.eye(3), [0, 0, -7.2]], flip_, quarter, frame) if not isinstance(q, list) else [move(p, np.c_[np.eye(3), [0, 0, -7.2]], flip_, quarter, frame) for p in q] for q in far]
    hole = up(joined([disc((21, 0), 5.3), disc((-21, 0), 5.3), disc((0, 21), 5.3), disc((0, -21), 5.3)]), -12, 12)
    return (rubber_disc(-5.7, 5.7)-hole).transform(frame), n, f


OLD_HUB, OLD_AXIS = np.array([-566.2, 818.7, 370.]), np.array([-.851, -.525, 0])     # spatele butucului și axul volanului din V8


def follow(v, turn=True):
    """Mută piesele prinse pe coloană odată cu axul: butucul volanului ajunge la capătul canelurilor."""
    a = OLD_AXIS/np.linalg.norm(OLD_AXIS)
    u = np.cross([0, 0, 1.], a)
    R = np.c_[D, UP, SIDE]@np.c_[a, -u if u[1] < 0 else u, [0, 0, 1.]].T
    return ((v-OLD_HUB)@R.T if turn else v)+(point(15) if turn else 0)


def box_in(t0, t1, a0, a1, b0, b1):
    """Cutie în sistemul coloanei: t în lungul axei, a lateral, b în sus."""
    return Manifold.hull_points(np.array([point(t, a, b) for t in (t0, t1) for a in (a0, a1) for b in (b0, b1)]))


def shroud():
    """Carcasa coloanei, din două jumătăți (38765): butoi rotund spre volan, mai îngust spre bord, cu locaș oval pentru manetă."""
    def ring(t, w, h, r, b=0.):
        c = rounded(2*w, 2*h, r, 14)
        return np.array([point(t, a_, b_+b) for a_, b_ in c])
    def skin(k):
        from scipy.interpolate import PchipInterpolator
        rows = np.array([(8, 60, 60, 59.9, 0), (11, 62, 62, 61.9, 0), (60, 64, 63, 60, 0), (95, 64, 61, 50, 0), (125, 61, 56, 38, -1), (150, 55, 48, 28, -3), (166, 50, 43, 22, -4), (169, 49, 42, 21, -4), (191, 48, 39, 18, -6)])
        at_ = np.unique(np.r_[rows[:, 0], np.arange(16, 190, 6)])
        return loft([ring(t, w-k, h-k, max(r-k, 4), b) for t, (w, h, r, b) in zip(at_, PchipInterpolator(rows[:, 0], rows[:, 1:])(at_))])
    outer, inner = skin(0), skin(2.6)
    body = outer-inner-tube(3, 11.5, 57.4)-tube(188, 210, 60)
    body -= box_in(168, 240, 3, 60, -70, -12)          # golul mufei și al cablurilor comutatorului, deschis spre bord
    bulk = (inner^across_axis(disc((0, 0), 80), 71, 73.2))-tube(68, 76, 26)-box_in(66, 78, 3, 70, -70, -12)       # peretele interior, prins pe flanșa comutatorului
    # Locașul manetei: gură ovală, cu margine trasă spre interior.
    mouth = Manifold.batch_hull([cylinder(point(t, 40, -3), point(t, 80, -3), 11, 24, 40) for t in (35, 49)])
    body -= mouth
    funnel = Manifold.batch_hull([cylinder(point(t, 40, -3), point(t, 80, -3), 13, 26, 40) for t in (35, 49)])-mouth
    body += funnel^outer
    body -= rbox((-800, 793, 200), (-566, 900, 500), 1, 1)       # marginea arcului din bord
    p, q, _ = branch_axis()
    body -= cylinder(p, q, 18, n=40)+Manifold.batch_hull([cylinder(p, q, 18, n=40), cylinder(p+[-60, -30, 0], q+[-60, -30, 0], 18, n=40)])      # degajarea ramurii contactului
    keep = lambda lo, hi: across_axis(shape([(-90, lo), (90, lo), (90, hi), (-90, hi)]), 0, 215)
    top, low = body^keep(.25, 90), (body+bulk)^keep(-90, -.25)
    big = lambda s: union([q for q in s.decompose() if q.volume() > 60])
    screws = [cylinder(point(70.8, *c), point(67.4, *c), 4, n=20) for c in ((-24, -37), (26, -37))]
    return big(top), big(low), screws


def lock():
    """Contactul cu blocarea volanului (54080): corp de zamac în L, capac negru în două trepte, priză rotundă cu șapte contacte."""
    import steering
    p, q, d = branch_axis()
    at = np.array([-644., 729., 250.])                       # construit în jurul vechii rozete, apoi mutat
    LOCK, move = at, globals()['LOCK']-at
    p = p-move
    x = lambda v, r, r2=None, a=0., n=48: cylinder([a, *LOCK[1:]], [v, *LOCK[1:]], r, r2, n)
    solid = [x(-748, 20.5, a=-684), x(-752, 23.5, a=-734), cylinder(p, p+d*42, 14.6, n=40), Manifold.batch_hull([cylinder(p, p+d*8, 15.5), cylinder(p+d*20, p+d*24, 13)]),
             rbox((-744, 729-12, 226), (-700, 729+12, 231), 2, 0), rbox((-738, 746, 240), (-704, 751.5, 262), 2, 1), rbox((-722, 706, 228), (-706, 710, 268), 2, 1)]
    cup = [(26.5*np.cos(w), 26.5*np.sin(w)) for w in np.radians(np.arange(0, 360, 10))]
    lobes = CrossSection.batch_boolean([disc((0, 0), 25.5, 48), *(disc((23*np.cos(w), 23*np.sin(w)), 6) for w in np.radians((25, 90, 155, 270)))], OpType.Add).offset(-3, JoinType.Round, 2, 32).offset(6, JoinType.Round, 2, 32).offset(-3, JoinType.Round, 2, 32)
    turn = np.array([[0, 0, 1, 0], [1, 0, 0, LOCK[1]], [0, 1, 0, LOCK[2]]], float)       # (y, z, x)
    solid.append(up(lobes, -776, -748).transform(turn))
    body = steering.cast(union(solid), 1.2, 1.9, .08)
    body += cylinder(p+d*40, p+d*94, 12.3, n=40)
    body -= up(lobes.offset(-2.4, JoinType.Round, 2, 32), -780, -756).transform(turn)
    clamp = cylinder(p+d*44, p+d*58, 17, n=40)-cylinder(p+d*43, p+d*59, 14.5, n=40)
    side = np.cross(d, [0, 1., 0]); side /= np.linalg.norm(side)
    clamp += cylinder(p+d*51+np.array([0, -15, 0])-side*8, p+d*51+np.array([0, -15, 0])+side*8, 6, n=6)-cylinder(p+d*43, p+d*59, 14.5, n=40)
    screw = bolt(p+d*51+np.array([0, -15, 0])+side*8.2, side, 10, 5, 18, 2.9)
    bolt_ = cylinder(p+d*93, p+d*98, 5, n=4)
    out = {1217: {232: [body], 17: [clamp], MACHINE: [screw, bolt_]}}
    cap = x(-676, 17, a=-658)+x(-684.5, 20.3, a=-672)
    cap -= x(-690, 11.7, a=-640)
    face = x(-647.6, 11.4, a=-686)-rbox((-653, 729-5, 250-1.3), (-640, 729+5, 250+1.3), .4, 0)
    out[1218] = {30: [cap], 233: [face]}
    base = x(-760, 22.8, a=-757)
    pins = [cylinder([-759, 729+15*np.cos(w), 250+15*np.sin(w)], [-771, 729+15*np.cos(w), 250+15*np.sin(w)], 2.2, 1.7, 16) for w in np.radians(np.arange(7)*45+45)]
    out[1219] = {BLACK: [base], 155: [rbox((-768, 729-5, 245), (-759, 729+5, 255), 2, 0)], FITTING: pins}
    plug = x(-790, 20, 18.5, a=-761.5)-union(cylinder([-758, 729+15*np.cos(w), 250+15*np.sin(w)], [-773, 729+15*np.cos(w), 250+15*np.sin(w)], 2.5, n=16) for w in np.radians(np.arange(7)*45+45))-rbox((-770, 723, 244), (-750, 735, 256), 2, 0)
    out[273] = {155: [plug, x(-797, 12, 9, a=-789.9)]}
    return {i: {m: [s.translate(move.tolist()) for s in items] for m, items in g.items()} for i, g in out.items()}


def wheel_bolt():
    """Șurubul volanului: cap înecat lat, locaș hexagonal, urmă de siguranță albastră pe filet (38767, 42852)."""
    head = lathe([(-14.5, 13.4), (-13.3, 14.2), (-12.2, 14.2), (-5.6, 7.2), (-5, 7)])+tube(-6, 22, 6.9)
    head -= nut(point(-16), point(-7), 8)
    return {233: [head]}


def build(gear_axis, gear_end):
    out = {}
    p, q, d = branch_axis()
    # Mantaua: țeavă de 43 mm, evazată la capătul din față, brățară cu două urechi, flanșa comutatorului și ramura contactului.
    shell = [tube(24, 372, 21.6), lathe([(366, 21.6), (374, 24.2), (383, 25.2), (385.5, 25.2)]), lathe([(EARS-17, 23.4), (EARS-16, 24.4), (EARS+16, 24.4), (EARS+17, 23.4)])]
    foot = across_axis(joined([CrossSection.batch_hull([disc((34, 0), 10), disc((-34, 0), 10), disc((0, 0), 28)])])-disc((35, 0), 3.6)-disc((-35, 0), 3.6), 383, 386)
    shell.append(foot)
    for k in (1, -1):                                        # urechile stau cu fața în sus, sub suportul bordului
        ear = rbox((EARS-15, min(k*20, k*49), 2), (EARS+15, max(k*20, k*49), 15.5), 5, 2)-rbox((EARS-12, min(k*23, k*46), -1), (EARS+12, max(k*23, k*46), 12.8), 4, 2)
        tab = rbox((EARS-6, min(k*47, k*57), 13), (EARS+6, max(k*47, k*57), 15.5), 1.5, 2)
        shell.append(put_down((ear+tab)-cylinder([EARS, k*35, 0], [EARS, k*35, 20], 4.4, n=24)))
    plate = CrossSection.batch_hull([disc((-41, 23), 11), disc((-42, -22), 10), disc((0, 0), 27)])
    plate = plate-disc((-41, 22), 5)-disc((-48, 0), 6)-disc((-42, -23), 2.4)
    shell.append(across_axis(plate, 62, 64.6)+across_axis(CrossSection.batch_hull([disc((-41, 23), 11), disc((-42, -22), 10), disc((0, 0), 27)])-CrossSection.batch_hull([disc((-41, 23), 9), disc((-42, -22), 8), disc((0, 0), 25)]), 62, 70))
    bumps = [cylinder(point(60.4, *c), point(62.4, *c), 5, 8, 28) for c in ((-24, 24), (-30, -26))]
    shell += bumps
    s = union(shell)
    arm = cylinder(p+d*42, q, 14.4, n=40)
    s = s+arm-cylinder(p-d*2, q-d*20, 12.6, n=40)
    s = s-cylinder(point(20), point(390), 19.6, n=48)
    out[429] = {JACKET: [s]}
    nuts = [nut(point(379.5, k*35), point(374, k*35), 10, 0) for k in (1, -1)]+[cylinder(point(381.8, k*35), point(379.6, k*35), 8, n=24) for k in (1, -1)]
    screws = [put_down(bolt((EARS, k*35, 2.0), (0, 0, -1), 13, 6, 0, 0, 9)+cylinder([EARS, k*35, 2.5], [EARS, k*35, 34], 3.9, n=20)) for k in (1, -1)]
    out[430] = {ZINC: [*nuts, *screws]}
    # Axul de sus, de 25 mm la rulmenți, cu caneluri și umăr conic pentru volan.
    import steering
    knurl = steering.spline(9.6, point(0), point(14), 48, .6)
    out[431] = {MACHINE: [union([knurl, lathe([(13, 9.8), (17, 12.4), (27, 12.45), (60, 12.45), (62, 11.6), (362, 11.6), (364, 12.45), (412, 12.45)])])]}
    ball = lambda t: [tube(t, t+11, 19.5, 17), tube(t, t+11, 14.6, 12.6), *[Manifold.sphere(2.4, 16).translate(list(point(t+5.5, 15.8*np.cos(w), 15.8*np.sin(w)))) for w in np.linspace(0, 2*np.pi, 12, endpoint=False)]]
    pale = lathe([(386.5, 13), (386.5, 21.5), (388, 23.2), (392, 23.2), (394, 20)])-tube(380, 400, 12.6)
    snap = tube(395, 396.6, 17.5, 12.6)
    out[432] = {MACHINE: [*ball(27), *ball(371), snap, tube(24.6, 26.4, 19.4, 16.6)], LIGHT: [pale, tube(23.4, 26.6, 16.2, 12.7)]}
    # Articulația dintre axe: butuc cu șurub M8 pe axul de sus, disc de cauciuc, flanșa țevii gofrate.
    joint_at = 427
    r, n, f = coupling(point(joint_at), D, .5, (22, 12.6), (10, 11.8))
    out[433] = {RUBBER: [r], IRON: [n[0], f[0]], MACHINE: [*n[1], *f[1]], FITTING: [n[2]]}
    # Axul de jos: țeavă gofrată, manșoane, capăt pătrat rotunjit cu tăietură pentru șurub.
    ribs = [(444, 14.5), (447, 18.2), (452, 18.4), (453, 17), (456, 17), (457, 19.6), (474, 19.6), (475, 17.8)]
    count, start, stop = 26, 478., 722.
    pitch = (stop-start)/count
    for k in range(count):
        for w, r_ in ((0, 17.6), (.18, 19.6), (.34, 21.9), (.5, 22.6), (.66, 21.9), (.82, 19.6)):
            ribs.append((start+pitch*(k+w), r_))
    ribs += [(stop, 17.6), (723, 19.4), (738, 19.4), (739, 12), (742, 12)]
    stub = lathe([(738, 9.6), (770, 9.6), (771, 9.2), (799, 9.2), (800, 8.6)])
    stub -= put_down(rbox((772, -20, 6.6), (801, 20, 20), .3, 1))+put_down(rbox((772, -20, -20), (801, 20, -6.6), .3, 1))
    out[434] = {JACKET: [lathe(ribs, 64)], MACHINE: [stub]}
    # Burduful: gât strâns pe inelul alb, umăr, clopot și buză dublă în perete.
    prof = [(742, 22.5), (742, 25), (722, 25.4), (717, 27.5), (711, 32), (706, 33.8), (700, 34.6), (694, 38), (686, 44.5), (681, 48), (680, 54.5), (675, 55.5), (674, 51), (671, 51), (670, 55.5), (664, 56.5), (662, 53)]
    inner = [(754, 21.6), (722, 22.6), (712, 28), (700, 31), (690, 38), (680, 45), (661, 48)]
    boot = lathe(sorted(prof), 64)-lathe(sorted(inner), 64)
    collar = lathe([(732, 21.4), (742.6, 21.4), (743, 25.6), (748, 25.8), (750, 23), (750.6, 12.4)])-tube(730, 752, 9.8)-tube(730, 740, 19.6)
    out[435] = {RUBBER: [boot], LIGHT: [collar]}
    # Cuplajul de la casetă: jumătatea de sus pe axul de jos, jumătatea de jos pe canelurile casetei.
    middle = gear_end+gear_axis*4
    r, n, f = coupling(middle, -gear_axis, .9, (21, 9.3), (19, 9.1))
    out[436] = {RUBBER: [r], IRON: [n[0]], MACHINE: n[1], FITTING: [n[2]]}
    out[394] = {IRON: [f[0]], MACHINE: f[1], FITTING: [f[2]]}
    top, low, screws = shroud()
    out[359], out[360] = {43: [top]}, {43: [low], MACHINE: screws}
    out.update(lock())
    out[1212] = wheel_bolt()
    return out
