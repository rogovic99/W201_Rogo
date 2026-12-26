"""Panoul comenzilor de încălzire: rama 480, banda ventilatorului 441, comutatorul de recirculare 499, inelele 442 și butoanele 439/440.

Din V46 rama avea propria bandă neagră, iar cursorul V37 aducea încă una, mai înclinată și mai sus cu 3 mm: se vedeau două plăci decalate,
una peste simbolurile celeilalte. Inelele micșorate la 95 % lăsau în jur un gol de 1 mm, prin care se vedea suportul alb 438.

Cotele sunt estimate din fotografii, cu axele butoanelor la 71 mm (docs/V52.md). Reperul: u spre dreapta șoferului (−Z), v în sus pe față, w spre pasageri.
"""
import numpy as np
from manifold3d import CrossSection, JoinType, Manifold
import console
import post
from console import FACE, SKIN, BLACKP, frame_solid, prism_z, tilted
from dash import carry, oblong, place
from shop import *

RINGS, MATT, INK, RED, GLASS = 442, 4, 216, 38, 29
RADIO = 684.                                   # mijlocul radioului; în V46 era la 692, la 1 mm de inele
PITCH, HOLE, BOWL, DEEP = 71., 29.6, 34.2, 3.      # pasul butoanelor, golul inelului, marginea și adâncimea pâlniei
WIDE, HIGH = 118., 8.3                         # jumătățile benzii ventilatorului
SLOT = (-58., 57., 1.8)
STOPS = (('min', -53.), ('I', -9.5), ('II', 11.5), ('III', 31.), ('max', 51.))
BACK = 2.6                                     # cât se retrag inelele și butoanele în pâlnie
STRIP_Y = 800.


def upright(m):
    """Același reper, cu prima axă spre dreapta șoferului: simbolurile nu ies în oglindă."""
    return np.c_[-m[:, 0], m[:, 1:]]


def strip_frame():
    """Reperul benzii: partea de sus a ramei este plană între Y 790 și 812."""
    v = np.array([FACE(811)-FACE(791), 20., 0]); v /= np.linalg.norm(v)
    return np.c_[[0, 0, -1.], v, [v[1], -v[0], 0], [FACE(STRIP_Y), STRIP_Y, 0]]


# --- rama -------------------------------------------------------------------------------------------------
def bow(v):
    """Cât se abate fața ușor curbată a ramei de la planul butoanelor, la înălțimea v."""
    m = tilted(758)
    return (FACE(m[1, 3]+v*m[1, 1])-m[0, 3]-v*m[0, 1])*m[0, 2]


def funnel(u):
    """Tăietura din jurul unui inel: buza ramei se rotunjește spre interior, fără muchie."""
    t = np.radians(np.linspace(0, 90, 13))
    edge = [(BOWL+(HOLE-BOWL)*np.sin(a), -DEEP*(1-np.cos(a))) for a in t]
    prof = [(0, 6), (BOWL+1.6, 6), (BOWL+.3, .05), *edge, (HOLE, -30), (0, -30)]
    s = CrossSection([[list(p) for p in prof][::-1]]).revolve(120)
    return s.warp_batch(lambda p: np.c_[p[:, 0]+u, p[:, 1], p[:, 2]+bow(p[:, 1])])


def frame():
    """Rama V46 cu pâlnii în jurul inelelor, o singură fereastră pentru bandă și radioul coborât."""
    outline = prism_z(console.SIDE_VIEW)
    s = (frame_solid()-frame_solid(3.4))^outline
    s = s^rbox((-860, 490, -220), (-460, 811.8, 220), .5, 1)
    m, mk, ms = tilted(RADIO), tilted(758), strip_frame()
    collar = place(union([pin((PITCH*k, 0), -4.8, 6, BOWL+1.2, 64) for k in (-1, 0, 1)]), mk)
    s += collar^frame_solid()^outline              # peretele mai gros pe care se sprijină pâlnia
    s -= place(union([funnel(PITCH*k) for k in (-1, 0, 1)]), mk)
    s -= place(up(oblong(-WIDE-.3, WIDE+.3, -HIGH-.3, HIGH+.3, 1.8), -14, 20), ms)
    s -= place(up(oblong(-112, 112, -33, 33, 7), -60, 30), m)
    ring = Manifold.batch_hull([up(oblong(-115.5, 115.5, -36, 36, 8), -.8, -.4), up(oblong(-98, 98, -30, 30, 5), -17, -16.6)])-Manifold.batch_hull([up(oblong(-112, 112, -33, 33, 6), -.4, 1), up(oblong(-94.5, 94.5, -27, 27, 3), -18, -16)])
    s += place(ring-up(oblong(-90.6, 90.6, -25.6, 25.6, 2), -30, 0), m)
    s -= prism_z([(-470, 470), (-470, 638), (-560, 638), (-560, 470)], -84, 84, 0)
    for k in (1, -1):
        s += (hull([[FACE(y)+e, y, k*w] for y in (505, 637) for e in (-20, -.6) for w in (83.8, 86.4)])^outline)
    s += hull([[FACE(638)+e, y, k*85] for e in (-26, -.5) for y in (637, 639.4) for k in (1, -1)])
    ma = tilted(console.ASH_Y)
    seat = oblong(-97, 97, -90, 60.5, 5)
    s -= place(up(seat, -7, 40), ma)
    floor = up(seat-oblong(-84, 84, -90, 55, 3), -9.4, -7)
    floor += union(pin((90*k, 44), -9, -4.4, 5.4, 24) for k in (1, -1))
    floor -= union(pin((90*k, 44), -14, 0, 2.2, 20) for k in (1, -1))
    s += place(floor, ma)^outline^rbox((-860, 505, -220), (-460, 811, 220), .5, 1)
    s -= prism_z(console.GRILLE, 118, 260, 8)+prism_z(console.GRILLE, -260, -118, 8)
    box_ = place(up(oblong(-99, 99, -32, 32, 2)-oblong(-87.5, 87.5, -23.5, 23.5, 1), -20.4, -18.4), m)
    return s, box_


# --- serigrafia -------------------------------------------------------------------------------------------
def arc(c, r, a, b, n=14):
    t = np.radians(np.linspace(a, b, n))
    return np.c_[c[0]+r*np.cos(t), c[1]+r*np.sin(t)]


def closed(points, n=10):
    """Curbă netedă închisă prin puncte (Catmull–Rom)."""
    p = np.asarray(points, float)
    t = np.linspace(0, 1, n, endpoint=False)[:, None]
    out = [.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t**2+(3*b-a-3*c+d)*t**3)
           for a, b, c, d in zip(np.roll(p, 1, 0), p, np.roll(p, -1, 0), np.roll(p, -2, 0))]
    out = np.vstack(out)
    return np.vstack([out, out[:1]])


def word(text, u, v, h=2.6, w=.52):
    """„min” și „max” cu litere mici îngroșate; I, II și III sunt liniuțe."""
    if set(text) == {'I'}:
        return joined(oblong(u+x-.5, u+x+.5, v-1.3, v+1.3, .1) for x in (np.arange(len(text))-(len(text)-1)/2)*1.9)
    r, items, x = h*.3, [], 0.
    block = lambda x, a, b: items.append(CrossSection.square([w, b-a]).translate([x-w/2, a]))
    stem = lambda x, y=h: block(x, 0, y)
    for ch in text:
        if ch in 'mn':
            stem(x)
            for _ in range(2 if ch == 'm' else 1):
                items.append(trail(arc((x+r, h-r-w/2), r, 180, 0), w/2)); x += 2*r; stem(x, h-r-w/2)
        elif ch == 'i':
            stem(x); block(x, h+.35, h+.95)
        elif ch == 'a':                        # cu două etaje: burta jos, arcul sus
            q, top = h*.25, h-w/2
            belly = CrossSection.circle(1, 28).scale([q+w/2, h*.3]).translate([x+q, h*.3])
            hole = CrossSection.circle(1, 24).scale([q-w*.35, h*.3-w*.8]).translate([x+q, h*.3])
            items += [belly-hole, trail(np.r_[[(x+2*q, h*.3), (x+2*q, top-q)], arc((x+q, top-q), q, 0, 160)], w/2)]
            x += 2*q
            block(x, 0, h*.6)
        elif ch == 'x':
            items += [trail([(x, w/2), (x+h*.72, h-w/2)], w/2), trail([(x, h-w/2), (x+h*.72, w/2)], w/2)]; x += h*.72
        x += w+.42
    s = joined(items)
    a = s.bounds()
    return s.translate([u-(a[0]+a[2])/2, v-h/2])


def fan(u, v, r=4.9):
    """Ventilatorul cu patru palete, ca pe panoul demontat."""
    blade = [(.9, 4), (2.4, -20), (3.9, -28), (4.8, -14), (4.8, 8), (3.9, 22), (2.3, 24)]
    items = [disc((u, v), .85)-disc((u, v), .4)]
    for k in range(4):
        q = [(u+r/4.9*a*np.cos(np.radians(90*k+b)), v+r/4.9*a*np.sin(np.radians(90*k+b))) for a, b in blade]
        items.append(trail(closed(q), .24))
    return joined(items)


def windscreen(u, v):
    """Parbrizul cu trei jeturi de aer și cele trei ventilatoare de sub el."""
    glass = [*arc((u, v-10.4), 13.2, 111, 69), *arc((u, v-10.4), 8.9, 71, 109)]
    items = [trail(np.vstack([glass, glass[:1]]), .27)]
    for x in (-1.9, 0, 1.9):
        y = np.linspace(-1.5, 1.6, 12)
        items.append(trail(np.c_[u+x+.35*np.sin((y+1.5)*2.1), v+y], .2))
        items.append(CrossSection([[(u+x-.6, v+1.2), (u+x+.6, v+1.2), (u+x, v+2.2)]]))
    return joined(items)


def symbols():
    items = [fan(-66, 0), windscreen(73, 3.4)]
    items += [word(t, u, -5.6) for t, u in STOPS]
    for u in (66.6, 73, 79.4):
        items += [disc((u, -4.9), 2.5)-disc((u, -4.9), 2.05), CrossSection([[(u-.95, -6), (u+.95, -6), (u, -3.4)]])]
    return joined(items)


# --- banda ventilatorului și comutatorul --------------------------------------------------------------------
SWITCH = (-WIDE, -71.5)                        # lăcașul comutatorului, în capătul din stânga al benzii


def clips(*us):
    """Clemele cu care insertul stă în spatele marginii ferestrei (EPC 68/300:74)."""
    return union(up(oblong(u-5, u+5, *q, .5), -5.4, -3.12) for u in us for q in ((-HIGH-2.4, -HIGH+1.4), (HIGH-1.4, HIGH+2.4)))


def skirt(a, b):
    """Marginea din spatele ferestrei: prin rosturi și prin colțurile rotunjite se vede negru, nu suportul alb 438."""
    return up(oblong(a, b, -HIGH-2.2, HIGH+2.2, .6), -5.2, -3.7)


def strip():
    """O singură placă, cu fantă, simboluri și cursor; capătul din stânga rămâne liber pentru comutator."""
    ms = strip_frame()
    plate = oblong(SWITCH[1]+.12, WIDE, -HIGH, HIGH, 1.4)
    slot = oblong(SLOT[0], SLOT[1], -SLOT[2], SLOT[2], .5)
    s = up(plate, -3.8, -1.25)+up(plate.offset(-.35, JoinType.Round, 2, 24), -1.4, -.9)
    s += skirt(SWITCH[1]+.12, WIDE+2.2)
    s -= up(slot, -9, 2)
    s += up(oblong(SLOT[0]-3, SLOT[1]+3, -4.4, 4.4, 1)-slot, -7, -3)
    s += clips(-50, 20, 95)
    dark = up(oblong(SLOT[0]-2, SLOT[1]+2, -3.6, 3.6, 1), -7.6, -6.8)
    u = STOPS[1][1]
    lever = Manifold.batch_hull([up(oblong(u-4.4, u+4.4, -7.6, 7.6, 2.2), .1, 7), up(oblong(u-4.1, u+4.1, -7.3, 7.3, 2), 7, 10.6), up(oblong(u-3.2, u+3.2, -6.4, 6.4, 1.6), 11, 11.9)])
    lever += up(oblong(u-1.8, u+1.8, -1.4, 1.4, .3), -6.6, 1)
    mark = up(oblong(u-.55, u+.55, -4.4, 4.4, .1), 11.7, 12.02)
    put_ = lambda q: place(q, ms)
    return {MATT: [put_(s)], BLACKP: [put_(lever)], GLASS: [put_(dark)], INK: [put_(up(symbols(), -1., -.84)), put_(mark)]}


def switch():
    """Recircularea: ramă cu doi obraji, clapetă cu coamă la mijloc, martor roșu și cele trei săgeți în cerc."""
    ms = strip_frame()
    a, b = SWITCH
    mid = (a+b)/2
    whole = oblong(a, b, -HIGH, HIGH, 1.6)
    s = up(whole, -7.4, -1.25)+up(whole.offset(-.35, JoinType.Round, 2, 24), -1.4, -.9)
    s += skirt(a-2.2, b)
    s -= up(oblong(a+3, b-2.4, -6.7, 6.7, 1.4), -6.7, 2)
    s += up(oblong(b-1.4, b+4, -HIGH-2.2, HIGH+2.2, .5), -7.4, -5.35)      # acoperă rostul dintre comutator și bandă
    s += union(up(oblong(*q, -6.45, 6.45, 1.2), -5, -.7) for q in ((a+3.25, a+8.2), (b-7.6, b-2.65)))
    s += clips(a+8, b-7)
    lo, hi = a+9.4, b-8.8
    c = (lo+hi)/2
    rocker = [hull([(u, v*k, w) for u, k, w in ((p, 1., -8), (p, 1., 0.), (p+(.7 if p < c else -.7), .93, 1.), (c, 1., -8), (c, 1., 1.6), (c, .93, 2.6)) for v in (-6.2, 6.2)]) for p in (lo, hi)]
    body = up(oblong(lo-2, hi+2, -5, 7, .6), -9, -7.45)+up(oblong(lo, hi-2, -1.5, 6, .6), -19, -8.8)
    s -= up(oblong(lo-1.2, hi+1.2, -4.2, 6.2, .6), -9, 0)
    put_ = lambda q: place(q, ms)
    # Săgețile urmează panta feței din dreapta; martorul, pe cea din stânga.
    k = 1.6/(hi-.7-c)
    slope = lambda q: q.warp_batch(lambda p: np.c_[p[:, :2], p[:, 2]+2.6-k*(p[:, 0]-c)])
    at_ = np.array([(c+hi)/2-.2, 0.])
    arrows = []
    for t in (0, 120, 240):
        arrows.append(trail(arc(at_, 3.3, t+38, t+122), .27))
        q, d = at_+3.3*np.array([np.cos(np.radians(t+30)), np.sin(np.radians(t+30))]), np.array([np.sin(np.radians(t+30)), -np.cos(np.radians(t+30))])
        n = np.array([-d[1], d[0]])
        tri = np.array([q-d*1.1+n*1.05, q-d*1.1-n*1.05, q+d*1.1])
        arrows.append(CrossSection([tri[::-1].tolist() if np.cross(tri[1]-tri[0], tri[2]-tri[0]) < 0 else tri.tolist()]))
    sign = slope(up(joined(arrows), -.1, .06).refine_to_length(1.))
    lamp = pin((c-3, 0), -.6, .1, 1.3, 28).warp_batch(lambda p: np.c_[p[:, :2], p[:, 2]+2.6+k*(p[:, 0]-c)])
    return {MATT: [put_(s)], BLACKP: [put_(union(rocker)), put_(body)], RED: [put_(lamp)], INK: [put_(sign)]}


def parts():
    s, box_ = frame()
    return {480: {SKIN: [s], BLACKP: [box_]}, 441: strip(), 499: switch()}


def smooth_face(atlas):
    """Normalele feței și ale pâlniilor vin din profilul lor; altfel triunghiurile lungi dintre inele ar arăta dungi."""
    k = next(j for j, p in enumerate(atlas.parts(480)) if p['material'] == SKIN)
    v, n, f, c, t = atlas.data_of(atlas.parts(480)[k])
    lo, hi = np.maximum(v[:, 1]-14, 500), np.minimum(v[:, 1]+14, 811.8)
    m = np.c_[hi-lo, FACE(lo)-FACE(hi), 0*lo]
    m /= np.linalg.norm(m, axis=1)[:, None]
    mk = tilted(758)
    q = (v-mk[:, 3])@mk[:, :3]                             # z, în sus pe față, în afara ei
    q[:, 0] -= PITCH*np.clip(np.round(q[:, 0]/PITCH), -1, 1)
    r = np.hypot(q[:, 0], q[:, 1])
    a = np.arcsin(np.clip((BOWL-r)/(BOWL-HOLE), 0, 1))
    slope = DEEP*np.sin(a)/((BOWL-HOLE)*np.maximum(np.cos(a), .02))
    want = m-(slope/np.maximum(r, 1))[:, None]*(q[:, :1]*mk[:, 0]+q[:, 1:2]*mk[:, 1])
    want /= np.linalg.norm(want, axis=1)[:, None]
    depth = np.abs(q[:, 2]-bow(q[:, 1])+DEEP*(1-np.cos(a)))
    on = (depth < .15) & (r > HOLE+.02) & (np.abs(v[:, 2]) < console.SPAN(v[:, 1])-11.8) & ((n*want).sum(1) > .5) & (v[:, 1] > 660)
    assert on.sum() > 1000
    n[on] = want[on]
    atlas.parts(480)[k] = atlas.primitive(SKIN, v, n, f, c, t)


def patch(atlas):
    smooth_face(atlas)
    mk = tilted(758)
    front = lambda v: ((v-mk[:, 3])@mk[:, 2] > -7)[:, None]      # fundul rămâne pe loc, în fața regulatoarelor
    for i in (439, 440, 442):
        post.shifted(atlas, i, lambda v: v-mk[:, 2]*BACK*front(v))
    for p in atlas.parts(442):                     # inelele sunt din plastic neted, nu din vinil
        if p['material'] == 217:
            p['material'] = MATT
    # Radioul coboară odată cu rama lui; mufele îl urmează, iar cea de recirculare ajunge în spatele comutatorului.
    a, b = tilted(692), tilted(RADIO)
    turn = b[:, :3]@np.linalg.inv(a[:, :3])
    carry(atlas, 978, lambda v: (v-a[:, 3])@turn.T+b[:, 3], turn)
    p, = atlas.parts(500)
    v, nn, f, c, t = atlas.data_of(p)
    old = tilted(758)[:, 3]+[-46, 4, 0]
    recirc = np.linalg.norm(v-old, axis=1) < 26
    radio = (v[:, 1] > 600) & (v[:, 1] < 720) & ~recirc
    assert recirc.any() and radio.any()
    ms = strip_frame()
    rear = ms[:, :3]@np.array([(SWITCH[0]+SWITCH[1])/2+.3, 2., -26.])+ms[:, 3]
    v = v+recirc[:, None]*(rear-(v[recirc].min(0)+v[recirc].max(0))/2)+radio[:, None]*(b[:, 3]-a[:, 3]-[2., 0, 0])
    atlas.parts(500)[:] = [atlas.primitive(p['material'], v, nn, f, c, t)]
