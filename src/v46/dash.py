"""Planșa de bord, după bordul albastru demontat 54686 și punctele măsurate prin triangulație din șase fotografii ale unui 190 E Evolution I.

Pielea bordului este o singură suprafață: din dreptul parbrizului peste pernă, buza moale, panoul înclinat cu duzele, treapta și fața de jos.
Secțiunea este dată la fiecare Z, deci bordul se arcuiește ca cel real: treapta este cu circa 55 mm mai în spate la mijloc decât la capete.
Precizia triangulației este de 5–10 mm. Cotele din spatele pielii sunt estimate.
"""
import numpy as np
import clear
import post
from shop import *

SKIN, GRAIN, DIAL, GREY, WHEEL, PRINT = 43, 35, 29, 30, 215, 216
CENTRE = 344.                                             # Z al volanului, al ceasurilor și al arcului coloanei

_z = lambda *rows: (np.array([r[0] for r in rows], float), np.array([r[1] for r in rows], float))
CREST = _z((-722, 922), (-690, 927), (-600, 929), (-300, 931), (-157, 934), (-74, 944), (0, 954), (86, 965), (180, 977), (270, 988), (330, 990), (474, 989), (520, 976), (600, 953), (690, 929), (722, 922))
LIP = _z((-722, 25), (-157, 28), (57, 18), (177, 14), (286, 14), (474, 16), (560, 20), (722, 25))             # grosimea buzei
FRONT = _z((-722, -845), (-690, -856), (-650, -868), (-600, -883), (-550, -898), (-450, -920), (-345, -940), (-200, -957), (0, -966), (200, -957), (345, -940), (450, -920), (550, -898), (600, -883), (650, -868), (690, -856), (722, -845))


def crest(z):
    return np.interp(z, *CREST)


def step(z):
    """X al muchiei treptei de sub duze."""
    return -566-54*(z/690)**2


def ease(t):
    t = np.clip(t, 0, 1)
    return t*t*(3-2*t)


def top(x, z):
    """Înălțimea pernei la (x, z), fără șanțuri."""
    a, b = np.interp(z, *FRONT)+96, step(z)-92
    return 890+(crest(z)-890)*ease((x-a)/(b-a))**.8


def section(z, back=0.):
    """Pielea la un Z: puncte (x, y) de la parbriz până la flanșa de jos. `back` retrage panoul și fața de jos, pentru locașul torpedoului."""
    s, c, f = step(z), crest(z), np.interp(z, *FRONT)
    low = c-np.interp(z, *LIP)
    sunk = 3.5*ease((560-abs(z))/40)
    xs = np.r_[f, f+4, f+12, f+40, f+66, f+68, f+72, f+74, np.linspace(f+94, s-116, 14), s-108, s-100, s-92, s-80, s-66]
    ys = np.array([top(x, z) for x in xs])
    ys[:3] -= [9, 2, .4]
    ys[5:7] -= 1.5
    ys[9:22] -= sunk*np.r_[.3, .7, np.ones(11)]
    pad = np.c_[xs, ys]
    nose = [(s-52, c-1.2), (s-42, c-4), (s-34, c-9), (s-30.5, c-14 if c-14 > low+4 else low+5), (s-31, low+3.5), (s-34, low+.8), (s-40, low), (s-46, low-1)]
    tilt = 1 if z < 158 or z > 530 else 0
    flat = 0. if tilt else 1.
    dx = -44*(1-flat)-34*flat
    p1 = np.array([s+dx-2, min(901, low-3)])
    band = [p1, (s+dx, 897), (s-20-(24*.5)*(1-flat)-7*flat, 866), (s-20, 835)]
    ledge = [(s-18.5, 832.6), (s-14, 831.6), (s-6, 831), (s-2.2, 829.4), (s-.4, 826), (s, 822), (s-.5, 816)]
    face = [(s-3, 805), (s-7, 790), (s-13, 770), (s-22, 748), (s-33, 727), (s-43, 711), (s-46, 707), (s-50, 705)]
    hem = [(s-57, 704), (s-60, 702), (s-62, 698), (s-64, 688), (s-65.5, 676)]
    p = np.vstack([pad, nose, band, ledge, face, hem]).astype(float)
    if back:
        p[len(pad)+len(nose):-5, 0] -= back
        p[len(pad)+len(nose):-5, 0] = np.minimum(p[len(pad)+len(nose):-5, 0], s-20-back+4)
    return p


def facet(p, z):
    """Capătul bordului: colțul se teșește spre față între 690 și 722 mm."""
    k = ease((abs(z)-692)/32)*78
    if k:
        w = np.clip((p[:, 0]+850)/170, 0, 1)
        p = p-np.c_[k*w, 5*ease((abs(z)-700)/22)*(p[:, 1] > 880)]
    return p


def pinch(v):
    """Capetele pernei se strâng între garniturile ușilor: în fața panoului ușa este mai aproape de axul mașinii."""
    d = 58*ease((-652-v[:, 0])/84)
    a = np.abs(v[:, 2])
    k = np.clip((a-594)/128, 0, None)
    return np.c_[v[:, 0], v[:, 1], np.sign(v[:, 2])*(a-d*k)]


ZS = np.unique(np.r_[np.arange(-690, 691, 11.5), -722, -716, -709, -702, -696, 696, 702, 709, 716, 722, 158, 158.2, 530, 530.2, *CREST[0]])
GLOVE = (-539., -155.)
RECESS = 24.


def stations():
    out = []
    for z in ZS:
        if any(abs(z-g) < 4 for g in GLOVE):
            continue
        out.append((z, RECESS if GLOVE[0] < z < GLOVE[1] else 0.))
    for g, a, b in ((GLOVE[0], 0., RECESS), (GLOVE[1], RECESS, 0.)):
        out += [(g-.3, a), (g+.3, b)]
    return sorted(out)


def sheet(outer, inner, grow=0., rows=None):
    """Perete lipit de piele: de la `outer` la `inner` mm spre interior."""
    rings = []
    for z, back in rows or stations():
        p = facet(section(z, back), z)
        t = np.gradient(p, axis=0)
        t[1:-1] = [(lambda a, b: a/np.linalg.norm(a)+b/np.linalg.norm(b))(p[i]-p[i-1], p[i+1]-p[i]) for i in range(1, len(p)-1)]
        n = np.c_[t[:, 1], -t[:, 0]]/np.linalg.norm(t, axis=1)[:, None]                # spre interiorul bordului
        a, b = p+n*outer, p+n*inner
        rings.append(np.c_[np.vstack([a, b[::-1]]), np.full(2*len(p), z)])
    s = loft(rings)
    s = s if s.volume() > 0 else loft([r[::-1] for r in rings])
    zs = [r[0, 2] for r in rings]                                       # capetele concave se taie, ca să rămână plane
    return s^rbox((-1200, 400, min(zs)+.3), (0, 1200, max(zs)-.3), .1, 2)


def look(contour, x0=-730., x1=-540.):
    """Contur (z, y) văzut de pe scaun, întins pe X."""
    return contour.extrude(x1-x0).transform([[0, 0, 1, x0], [0, 1, 0, 0], [1, 0, 0, 0]])


def oblong(z0, z1, y0, y1, r):
    return shape([(z0, y0), (z1, y0), (z1, y1), (z0, y1)], r)


def panel_frame(z, y=866.):
    """Reperul panoului înclinat: lățime, în sus, spre pasageri."""
    slope = -108*z/690**2
    u = np.array([slope, 0, 1.])/np.hypot(slope, 1)
    v = np.array([-np.sin(np.radians(20.3)), np.cos(np.radians(20.3)), 0])
    n = np.cross(v, u); n /= np.linalg.norm(n)
    n = n if n[0] > 0 else -n
    v = np.cross(n, u) if np.cross(n, u)[1] > 0 else -np.cross(n, u)
    o = np.array([step(z)-20-(y-835)*np.tan(np.radians(20.3)), y, z])
    m = np.c_[u, v, n, o]
    return m


def place(s, m):
    return s.transform(m) if np.linalg.det(m[:, :3]) > 0 else s.mirror([1, 0, 0]).transform(np.c_[-m[:, 0], m[:, 1:]])


OPEN = 67.6                                                    # înălțimea golului duzelor, în planul panoului


def grille(w, h, slats=6, vanes=6):
    """O duză: ramă, lamele orizontale mobile cu rotița de prins, lamele verticale în spate. Local, centrată."""
    frame = oblong(-w/2, w/2, -h/2, h/2, 3)
    ring = up(frame-oblong(-w/2+2.6, w/2-2.6, -h/2+2.6, h/2-2.6, 1.6), -30, -1)
    dark = [up(oblong(-w/2+2.6, w/2-2.6, -h/2+2.6, h/2-2.6, 1), -30, -28.6)]
    blades = []
    for y in np.linspace(-h/2+7, h/2-9, slats):
        b = up(CrossSection.batch_hull([disc((-2.5, 0), 1.1), disc((-17, -.6), .7)]), -w/2+3, w/2-3)              # profil în adâncime
        blades.append(b.transform([[0, 0, 1, 0], [np.sin(.2), np.cos(.2), 0, y+1.6], [np.cos(.2), -np.sin(.2), 0, 0]]))
    cross = [rbox((x-.8, -h/2+3, -27.5), (x+.8, h/2-3, -19), .4, 1).rotate([0, 0, 0]) for x in np.linspace(-w/2+w/vanes/2, w/2-w/vanes/2, vanes)]
    y = np.linspace(-h/2+7, h/2-9, slats)[slats//2-1]
    tab = rbox((-10, y-1.2, -6), (10, y+3.4, 2.4), 1.6, 2)
    ribs = [rbox((k-.4, y-1.6, 1.4), (k+.4, y+3.8, 2.9), .2, 0) for k in np.arange(-8, 8.1, 2)]
    return [ring], blades+cross, dark, [union([tab, *ribs])]


def slider(h):
    """Reglajul debitului: placă îngustă, fantă, cursor cu nervuri, semne."""
    w = 17.
    plate = up(oblong(-w/2, w/2, -h/2, h/2, 1.5), -6, -1.6)-rbox((-1.8, -h/2+15, -8), (1.8, h/2-13, 0), .4, 2)
    dark = rbox((-3, -h/2+12, -8), (3, h/2-10, -6.2), .3, 2)
    y = h/2-17
    knob = rbox((-5.6, y-4, -4), (5.6, y+4, 4.4), 1.6, 0)-union(rbox((-6.4, y+k-.35, 3.7), (6.4, y+k+.35, 5), .1, 0) for k in (-2.4, -.8, .8, 2.4))
    marks = [up(CrossSection.circle(2.3, 20).translate([0, -h/2+6.5])-CrossSection.circle(1.6, 20).translate([0, -h/2+6.5]), -1.6, -1.45)]
    marks += [up(oblong(-4.2+k*3, -1.8+k*3, h/2-7.6, h/2-4.6, .4)-oblong(-3.8+k*3, -2.2+k*3, h/2-7.2, h/2-5, .2), -1.6, -1.45) for k in range(3)]
    return plate, dark, knob, marks


def vents(spans):
    """Duzele pe panou: spans = (z0, z1, 'v' duză sau 's' reglaj)."""
    out = {GREY: [], DIAL: [], WHEEL: [], PRINT: []}
    h = OPEN-1.8
    for z0, z1, kind in spans:
        m = panel_frame((z0+z1)/2)
        if kind == 'v':
            ring, blades, dark, tab = grille(z1-z0, h)
            groups = ((GREY, ring+blades), (DIAL, dark), (WHEEL, tab))
        else:
            plate, dark, knob, marks = slider(h)
            groups = ((GREY, [plate]), (DIAL, [dark]), (WHEEL, [knob]), (PRINT, marks))
        for k, items in groups:
            out[k] += [place(s, m) for s in items]
    return out


ARCH = shape([(CENTRE-79, 600), (CENTRE+79, 600), (CENTRE+79, 744), (CENTRE+76, 779), (CENTRE+62, 804), (CENTRE+36, 815), (CENTRE-36, 815), (CENTRE-62, 804), (CENTRE-76, 779), (CENTRE-79, 744)], 24)
LOCK_AT = (187., 787.)                                       # (z, y)
CLUSTER = shape([(161, 838), (161, 906), (203, 958), (232, 964), (456, 964), (485, 958), (527, 916), (527, 838)], 7)
SPEAKER = [(-722, 536), (-728, 689), (-830, 684), (-846, 536)]          # (x, |z|), capacul difuzorului


def openings():
    tight = lambda z: crest(z)-np.interp(z, *LIP)-3
    under = CrossSection([[(158, 830)]+[(530, 830)]+[(z, tight(z)) for z in np.linspace(530, 158, 32)]])
    cuts = [CLUSTER^under, disc(LOCK_AT, 27, 48), ARCH]
    for z0, z1 in ((-684, -545), (-157, 157), (545, 684)):
        cuts.append(oblong(z0+1.5, z1-1.5, 836.4, 896.6, 3))
    cuts += [oblong(z, z+36, 906, 926, 2) for z in (10, 50, 90)]+[oblong(560, 602, 908, 927, 2)]
    cuts.append(oblong(-524, -171, 728, 888, 9))                    # torpedoul
    cuts.append(oblong(561, 633, 757, 805, 6))                      # locașul comutatorului de lumini
    return cuts


def grid(side):
    """Capacul difuzorului: trapez cu șiruri de fante, pe forma pernei."""
    plan = lambda q: q.extrude(200).transform([[1, 0, 0, 0], [0, 0, 1, 820], [0, side, 0, 0]] if side > 0 else [[1, 0, 0, 0], [0, 0, 1, 820], [0, -1, 0, 0]])
    c = shape(SPEAKER, 5)
    slots = [oblong(x, x+7, z, z+17.6, 1.2) for x in np.arange(-834, -728, 10.5) for z in np.arange(546, 672, 20.6)]
    inner = c.offset(-8)
    return plan(c), plan(joined(slots)^inner), plan(c.offset(1.2))


def shell(atlas):
    skin, deep = sheet(0, 3.2), sheet(0, 17)
    keep, rims = skin, []
    # Fața de jos lipsește între torpedou și contact: acolo stă rama consolei.
    centre = rbox((-760, 600, GLOVE[1]+.5), (-540, 812, 147), .5, 0)
    cuts = openings()
    for k, c in enumerate(cuts):
        x0 = -668. if k == 0 else -705.                      # golul ceasurilor nu atinge perna din spatele cozorocului
        keep -= look(c, x0)
        rims.append((look(c.offset(2.4, JoinType.Round, 2, 32), x0)-look(c, x0-1))^deep)
    rims = [r-centre for r in rims]
    # Buza inelară din jurul contactului.
    ring = look(disc(LOCK_AT, 35, 48))^sheet(-2.4, 3)
    ring -= look(disc(LOCK_AT, 27, 48))
    body = union([keep-centre-look(disc(LOCK_AT, 34, 48)), *rims, ring])
    grills, dark = [], []
    for side in (1, -1):
        c, slots, hole = grid(side)
        body -= hole
        grills.append((c^sheet(-.6, 3.2))-slots)
        dark.append(c^sheet(8, 9.5))
        body += (hole-c)^sheet(1, 9)
    # Fantele de dezaburire, arcuite după marginea din față.
    slits, frames, backs = [], [], []
    for side in (1, -1):
        line = [(np.interp(side*z, *FRONT)+107, side*z) for z in np.linspace(66, 520, 24)]
        flat_ = lambda q: q.extrude(200).transform([[1, 0, 0, 0], [0, 0, 1, 820], [0, 1, 0, 0]]).mirror([0, 0, 0]) if False else q.extrude(200).transform(np.array([[1, 0, 0, 0], [0, 0, -1, 1020], [0, 1, 0, 0]], float))
        slot = flat_(trail(line, 9.5))
        body -= slot
        frames.append((slot-flat_(trail(line, 7.6)))^sheet(.4, 9))
        backs.append(slot^sheet(9, 10.2))
        frames += [((flat_(bar((x-9, z), (x+9, z), .8)))^sheet(1.6, 8.5))^slot for x, z in [(np.interp(side*q, *FRONT)+107, side*q) for q in np.arange(66, 524, 7.)]]
    # Fețele de capăt, îndoite spre față, cu marginea arcuită.
    ends = []
    for side in (1, -1):
        p = facet(section(side*722.), 722.)
        p = p[p[:, 0] > -812]
        low, high = p[-6], p[0]
        t = np.linspace(0, 1, 14)[1:-1, None]
        mid = np.array([-802., 748.])
        curve = (1-t)**2*(low+[-8, 0])+2*t*(1-t)*mid+t*t*high
        ends.append(up(shape(np.vstack([p[:-5], curve])), side*718.6, side*721.6))
    body = union([body, *ends])
    tips = []
    for a, b in ((-800, -592), (592, 800)):                             # numai capetele se îndesesc, ca strângerea să fie netedă
        half = rbox((-1200, 400, a), (0, 1200, b), .1, 2)
        tips.append((body^half).refine_to_length(11).warp_batch(pinch))
        body -= half
    body = union([body, *tips])
    grills, dark = [s.warp_batch(pinch) for s in grills], [s.warp_batch(pinch) for s in dark]
    clips = []
    for z in (-655, -432, -186, 188, 448, 640):
        s = step(z)
        clips.append(rbox((s-66.5, 679, z-7), (s-62.2, 700, z+7), .8, 0)-look(oblong(z-3, z+3, 686, 693, 1)))
    # Cele trei locașe de lângă ceasuri: comutator, martor și două capace.
    blanks = []
    for z0 in (10, 50, 560):
        w = 42 if z0 == 560 else 36
        blanks.append(look(oblong(z0+1, z0+w-1, 907, 925 if z0 != 560 else 926, 1.6))^sheet(-.6, 5))
    put(atlas, 203, {SKIN: [body], GREY: blanks, 18: clips})
    put(atlas, 204, {DIAL: backs, GRAIN: frames})
    put(atlas, 205, {GRAIN: grills, DIAL: dark})
    return {203: 'Refăcută ca bordul demontat 54686: arcuită, cu panoul înclinat, treaptă, locaș de torpedou, arc pentru coloană, capete îndoite',
            204: 'Două fante arcuite după marginea parbrizului', 205: 'Capace trapezoidale cu fante, pe forma pernei'}


def carry(atlas, i, move, turn=None):
    """Mută o piesă veche; `turn` este matricea aplicată normalelor când mutarea nu este doar o deplasare."""
    out = []
    for p in atlas.parts(i):
        v, n, f, c, t = atlas.data_of(p)
        if turn is not None:
            n = n@np.linalg.inv(turn)
            n /= np.linalg.norm(n, axis=1)[:, None]
        out.append(atlas.primitive(p['material'], move(v), n, f, c, t))
    atlas.g['meshes'][atlas.g['nodes'][i]['mesh']]['primitives'] = out


def affine(scale, origin, target, tilt=0.):
    """Scalare pe axe în jurul lui `origin`, înclinare în planul X, Y, apoi mutare în `target`."""
    c, s = np.cos(np.radians(tilt)), np.sin(np.radians(tilt))
    m = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.]])@np.diag(np.broadcast_to(np.asarray(scale, float), 3))
    return (lambda v: (v-origin)@m.T+target), m


def cluster(atlas, text):
    """Blocul de ceasuri 53769: carcasă cu colțurile de sus teșite, pereți înclinați spre cadrane, prag și fereastra martorilor.

    Lățimea de 374 mm vine din fotografii; blocul vechi avea 452 mm. Cadranele stau la circa 40 mm în spatele marginii."""
    c, s = np.cos(np.radians(11.)), np.sin(np.radians(11.))
    turn = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.]])
    origin = np.array([step(CENTRE)-22., 838., CENTRE])
    def part(i, scale, centre, shift, only=None):
        """Scară egală pe toate axele în jurul lui `centre` (y, z vechi); `shift` = în adâncime, în sus."""
        k = np.asarray(scale, float)*np.ones(3)
        mid = np.array([0, (centre[0]-789)*.832, (centre[1]-370)*.832])
        def move(v):
            q = np.c_[(v[:, 0]+640)*k[0]+shift[0], (v[:, 1]-centre[0])*k[1]+mid[1]+shift[1], (v[:, 2]-centre[1])*k[2]+mid[2]]
            return q@turn.T+origin
        carry(atlas, i, move, turn@np.diag(k))
        text[i] = 'Adus la mărimea și la adâncimea reală'
    part(188, .832, (860, 370), (-28, 8))
    part(187, .75, (860, 486), (-28, 8))
    part(189, .75, (860, 254), (-28, 8))
    for i in (190,):
        part(i, .832, (800, 370), (3, 1.5))
    for i in (191, 192):
        part(i, .832, (800, 370), (3, 1.5))
    for i in (186, *range(193, 202), 271):
        part(i, (.832, .78, .74 if i in (186, 200) else .78), (860, 370), (-20, 15))
    outer = shape([(-187, 0), (-187, 61), (-166, 120), (-152, 129), (152, 129), (166, 120), (187, 61), (187, 0)], 6)
    local = lambda q: q.transform(np.c_[[0, 0, 1.], turn[:, 1], turn[:, 0], origin])                  # (z, sus, spre șofer)
    gap = 3.
    upper = outer.offset(-gap, JoinType.Round, 2, 24)^oblong(-190, 190, 29.4, 130, .1)
    glass = (outer.offset(-19, JoinType.Round, 2, 24)^oblong(-190, 190, 33, 109, .1))
    funnel = Manifold.batch_hull([up(upper, -1, .5), up(glass, -40, -39)])
    lamps = up(oblong(-180, 180, 3.4, 25.6, 1.5), -14, 1)
    case = Manifold.batch_hull([up(outer, -14, 0), up(outer.offset(-7, JoinType.Round, 2, 24), -46, -44)])
    dials = [disc(((254-370)*.832, 71*.832+8), 39.4, 64), disc((0, 71*.832+8), 48.2, 72), disc(((486-370)*.832, 71*.832+8), 39.4, 64)]
    body = case-funnel-lamps-up(joined(dials), -60, 0)
    body += union((up(d.offset(1.6)-d, -41, -38.4)) for d in dials)
    back = up(oblong(-150, 150, 14, 112, 10), -62, -45)-up(joined(dials), -70, -20)
    ears = [up(oblong(x-9, x+9, 126, 133, 2), -48, -45) for x in (-70, 70)]
    arrows = [up(shape([(k*70, 104), (k*62, 97.5), (k*62, 101.4), (k*55, 101.4), (k*55, 106.6), (k*62, 106.6), (k*62, 110.5)]), -39.4, -38.6) for k in (1, -1)]
    put(atlas, 185, {GREY: [local(body)], DIAL: [local(back), *[local(e) for e in ears]], 40: [local(a) for a in arrows]})
    text[185] = 'Carcasă nouă după blocul 53769: colțuri teșite, pereți înclinați spre cadrane, prag și fereastra martorilor'


def follow(atlas, text):
    """Piesele prinse pe bord ajung la locul lor de pe bordul nou."""
    cluster(atlas, text)
    put(atlas, 211, vents([(-664, -545.5, 'v'), (-683, -665.5, 's'), (545.5, 664, 'v'), (665.5, 683, 's')]))
    put(atlas, 493, vents([(-155, -10, 'v'), (-8.5, 8.5, 's'), (10, 155, 'v')]))
    text[211] = 'Duze noi: șase lamele, rotiță de prins și reglaj lateral, după fotografii'
    text[493] = 'Două duze noi cu reglajul la mijloc, după fotografii'


def lid(atlas, text):
    """Capacul torpedoului: aceeași secțiune ca bordul, cu bandă netedă sus, mâner încastrat și încuietoare."""
    z0, z1 = GLOVE[0]+2.2, GLOVE[1]-2.2
    rows = [(z, 0.) for z in np.linspace(z0-8, z1+8, 34)]
    skin, deep = sheet(0, 3, rows=rows), sheet(0, 9, rows=rows)
    outer = oblong(z0, z1, 707.5, 899, 2)
    full = look(outer)
    s = (skin^full)+((full-look(outer.offset(-2.4)))^deep)
    band = look(oblong(z0-2, z1+2, 834.4, 905, 0))
    strip = s^band
    pocket = oblong(-224, -172, 846, 886, 3)
    strip -= look(pocket)
    m = panel_frame(-198, 866)
    cup = Manifold.batch_hull([up(oblong(-26, 26, -21.4, 21.4, 3), -.3, 0), up(oblong(-24.6, 24.6, -20, 20, 3), -12.4, -12)])
    cup -= Manifold.batch_hull([up(oblong(-24.6, 24.6, -20, 20, 2), -.4, .2), up(oblong(-23.4, 23.4, -18.6, 18.6, 2), -11, -10.6)])
    flap = up(oblong(-24.4, 24.4, 1, 19.6, 1.5), -3.4, -1.2)
    ml = panel_frame(-246, 863)
    put(atlas, 1149, {SKIN: [s-band]})
    put(atlas, 1151, {185: [strip-place(pin((0, 0), -20, 10, 11), ml), place(cup, m), place(flap, m)], 21: [place(pin((0, 0), -14, .6, 9.4, 40)-rbox((-4.6, -.8, -2), (4.6, .8, 2), .2, 2), ml)], GREY: [place(pin((0, 0), -6, 1, 11.4, 40)-pin((0, 0), -8, 2, 9.4, 40), ml)]})
    text[1149] = 'Capacul are aceeași secțiune ca bordul, cu treapta în continuarea celei de sub duze'
    text[1151] = 'Bandă netedă cu mâner încastrat și încuietoare rotundă, după fotografii'


def skin_x(y, z):
    """X al pielii pe panou și pe fața de jos."""
    global _grid
    if _grid is None:
        from scipy.interpolate import RegularGridInterpolator
        zs, ys = np.arange(-720, 721, 8.), np.arange(676, 899, 2.)
        rows = []
        for a in zs:
            p = section(a)
            p = p[np.argmin(np.abs(p[:, 0]-step(a)+44)+np.abs(p[:, 1]-900)):]
            rows.append(np.interp(-ys, -p[:, 1], p[:, 0]))
        _grid = RegularGridInterpolator((zs, ys), np.array(rows), bounds_error=False, fill_value=None)
    return _grid(np.c_[np.atleast_1d(z), np.atleast_1d(y)]) if np.ndim(y) else float(_grid((z, y)))


_grid = None


def attached(atlas, text):
    """Torpedoul, comutatoarele, difuzoarele, canalele și cablurile din spatele bordului."""
    ox = lambda y: np.interp(y, [640, 649, 700, 740, 778, 840], [-672, -668, -645, -632, -622, -634])
    def glove(v):
        x, y, z = v.T
        y1, z1 = 703+(y-649)*1.0, -157+(z+169)*.905
        z1 = np.clip(z1, GLOVE[0]+3, GLOVE[1]-3)
        dx = skin_x(np.clip(y1, 704, 896), z1)-ox(y)
        return np.c_[x+dx-1.5, y1, z1]
    def box(v):                                                      # cutia intră în gura locașului și se oprește înaintea țevii de sprijin
        x, y, z = glove(v).T
        y = np.interp(y, [703, 892], [731, 885.5])
        z = np.interp(z, [-536, -158], [-521.5, -173.5])
        mouth = skin_x(np.clip(y, 704, 896), z)-RECESS
        return np.c_[np.where(x < mouth, mouth+(x-mouth)*.62, x), y, z]
    def panel(v):                                                    # capacul interior este plat, între muchia capacului și locaș
        x, y, z = glove(v).T
        s = skin_x(np.clip(y, 704, 896), z)
        return np.c_[s-10+np.minimum(x-s+4.5, 0)*.17, y, z]
    for i in (1150, *range(1152, 1163)):
        carry(atlas, i, panel if i in (1150, 1156) else box if i in (1153, 1154, 1155, 1158, 1160, 1162) else glove)
        text[i] = 'Urmează capacul și locașul nou al torpedoului'
    # Comutatorul de lumini: 85 mm lățime în fotografii, 104 în modelul vechi.
    m = panel_frame(597, 781)
    x = skin_x(781, 597)
    move, mat = affine(.82, (-638., 723.5, 645.), (x-1.5, 781., 597.), 2)
    for i in (206, 207, 208):
        carry(atlas, i, move, mat)
        text[i] = 'Adus la scara și la locul din fotografii, în locașul bordului'
    ring = np.array([skin_x(LOCK_AT[1], LOCK_AT[0])+3+632, LOCK_AT[1]-729, LOCK_AT[0]-250])
    carry(atlas, 209, lambda v: v+ring)
    text[209] = 'Mutat odată cu contactul'
    # Comutatorul lunetei stă în locașul de lângă ceasuri.
    move, mat = affine((1, .95, .8), (-630., 867., 119.), (skin_x(916, 108)+1.5, 916., 108.), 2)
    carry(atlas, 498, move, mat)
    text[498] = 'În primul locaș de lângă ceasuri'
    def speaker(v):
        k = np.sign(v[:, 2])
        return v+np.c_[np.full(len(v), 27.), [top(-785, 0*q+620)-top(-805, 660)+12 for q in k], -48*k]
    carry(atlas, 980, speaker)
    text[980] = 'Mutate sub capacele noi'


def update(atlas, both, text):
    text.update(shell(atlas))
    lid(atlas, text)
    follow(atlas, text)
    attached(atlas, text)
