"""Sticla farului turnată dintr-o bucată: 635 (stânga) și 619 (dreapta). Planșa EPC 82/180, pozițiile 5 și 11.

Până la V54 striațiile erau foi separate, puse în spatele unui geam plan. Pe farul real ele sunt chiar fața din spate a geamului.
Fotografiile Bosch 0 301 067 721 (classicmercedesparts.co.uk 53875, imaginile 2–4) arată scobituri largi, despărțite de creste înguste
și rotunjite: în fiecare scobitură marginea reflectorului se vede dreaptă, nu răsturnată, și comprimată de circa patru ori.
De aici vine raza de 3–4 mm. Pe flancurile crestelor se văd linii subțiri, deci acolo sticla este mult mai înclinată.
Raza, pantele și grosimea sticlei sunt estimate. Conturul, pasul, câmpurile și inscripțiile sunt cele din V47.
"""
import numpy as np
from manifold3d import Mesh

from base import module
from shop import *
from solid import shade

G = module('glass', 'v47', 'glass_v47')
GLASS, FLUTE, GROOVE = 87, 252, 256
FLOOR, ROOT = 3.8, 3.                         # fundul neted al feței din spate; adâncimea de la care pornesc prismele
STEP = 24.                                     # pasul pe lungime la care sticla urmează curbura farului

line = lambda k, m: lambda u: np.interp(u, k, m)
flat_ = lambda y: line((0, 1), (y, y))
TOP = flat_(.965)
UPPER = line((.41, .64, .6401, .748, .7481, .87, .985), (.56, .53, .32, .32, .535, .54, .57))
# u0, u1, jos(u), sus(u), pasul, panta scobiturii la marginea flancului, jumătate de creastă și flancul (din pas), adâncimea crestei, rânduri, înclinarea
FIELDS = [
    (.018, .4, flat_(.03), TOP, 3., .36, .07, .08, 4.5, 6, 0.),                                       # ceață
    (.412, .64, UPPER, TOP, 3.6, .36, .07, .08, 4.5, 3, 0.),
    (.64, .748, UPPER, TOP, 2.5, .4, .12, .1, 4.5, 3, 0.),                                            # mijlocul, cu creste mai late
    (.748, .985, UPPER, TOP, 3.9, .36, .07, .08, 4.5, 3, 0.),
    (.415, .655, flat_(.455), line((.41, .64), (.557, .527)), 5.2, .22, .04, .05, 4.5, 2, 0.),
    (.405, .625, line((.40, .655), (.19, .325)), flat_(.45), 6.4, .08, .025, .03, 4.3, 3, .03),        # câmpul asimetric: fețe aproape plane
    (.75, .985, line((0, 1), (.315, .3)), line((.748, .87, .985), (.53, .535, .565)), 7.6, .14, .025, .03, 4.4, 2, 0.),
    (.50, .97, line((.48, .56, 1), (.15, .145, .14)), line((.42, .655, .75, 1), (.2, .315, .31, .29)), 4.2, .34, .06, .07, 4.5, 3, 0.),
    (.45, .975, flat_(.115), flat_(.14), 3.6, .36, .07, .08, 4.5, 2, 0.),
]
STEEP = .9                                     # panta cea mai mare, pe flancul crestei: acolo lumina se întoarce în sticlă și apar liniile subțiri


def profile(t, slope, crest, flank):
    """Înălțimea scobiturii sub creastă, în pași; `t` este distanța până la vârful crestei (0–0,5).
    Panta crește liniar până la STEEP pe creastă, scade pe flanc până la `slope`, apoi la zero în mijlocul scobiturii."""
    k = np.array([0, crest, crest+flank, .5])
    s = np.array([0, STEEP, slope, 0])
    h = np.r_[0, np.cumsum(np.diff(k)*(s[1:]+s[:-1])/2)]
    t = np.clip(np.asarray(t, float), 0, .5)
    j = np.clip(np.searchsorted(k, t, 'right')-1, 0, 2)
    x = t-k[j]
    return h[j]+s[j]*x+(s[j+1]-s[j])/(k[j+1]-k[j])*x**2/2


def count(field):
    u0, u1, pitch = field[0], field[1], field[4]
    return max(1, round((u1-u0)*(G.OUTER[0]-G.INNER[0])/pitch))


def prism(field):
    """Corp închis între ROOT și fața striată, în reperul drept al farului (d, y, z)."""
    u0, u1, low, high, pitch, slope, crest, flank, at, rows, lean = field
    root = crest+flank
    n, side = count(field), np.array([0, crest/2, crest, crest+flank/2, *(root+(.5-root)*np.array([0, 1, 2, 3])/3)])
    phase = np.r_[side, 1-side[-2:0:-1]]
    phase = np.append((np.arange(n)[:, None]+phase).ravel(), n)
    u = u0+(u1-u0)*phase/n
    near = np.abs(phase-np.round(phase))
    d = at-pitch*profile(near, slope, crest, flank)
    grid = []
    for t in np.linspace(0, 1, rows):
        z, y = G.spot(u+lean*(1-t), low(u)*(1-t)+high(u)*t)
        grid.append(np.c_[d, y, z])
    top = np.array(grid)
    m, k = top.shape[:2]
    base = top.copy()
    base[..., 0] = ROOT
    v = np.vstack([top.reshape(-1, 3), base.reshape(-1, 3)])
    i = np.arange(m*k).reshape(m, k)
    a, b, c, e = i[:-1, :-1].ravel(), i[1:, :-1].ravel(), i[1:, 1:].ravel(), i[:-1, 1:].ravel()
    skin = np.vstack([np.c_[a, b, c], np.c_[a, c, e]])
    loop = np.r_[i[0], i[1:, -1], i[-1, -2::-1], i[-2:0:-1, 0]]
    p, q = loop, np.roll(loop, -1)
    wall = np.vstack([np.c_[p, q, q+m*k], np.c_[p, q+m*k, p+m*k]])
    f = np.vstack([skin, skin[:, ::-1]+m*k, wall])
    for g in (f, f[:, ::-1]):
        s = Manifold(Mesh(v.astype('f4'), g.astype('u4')))
        if s.volume() > 0:
            return s
    raise AssertionError('prismă deschisă')


def marks():
    """Inscripțiile turnate pe fața din față, aceleași ca în V47."""
    out = []

    def write(text, u, v, size, width=.13):
        z, y = G.spot(u, v)
        out.append(G.letters(text, [[0, 0, -1, 0], [0, 1, 0, float(y)], [1, 0, 0, float(z)]], size, .35, width))
    write('BOSCH', .665, .045, 7.5, .17)
    write('HCR', .80, .285, 4)
    write('20', .845, .235, 4)
    write('34442 R20', .757, .165, 4)
    write('34442 R19', .408, .035, 4)
    write('1 305 620 536', .865, .05, 3)
    for u, v, r in ((.815, .25, 5.2), (.445, .095, 6), (.925, .235, 4)):
        z, y = G.spot(u, v)
        ring = CrossSection.circle(r, 32)-CrossSection.circle(r-.7, 32)
        out.append(G.flat(ring.translate([float(z), float(y)]), -.35, .3))
        out.append(G.letters('E1', [[0, 0, -1, 0], [0, 1, 0, float(y)-r*.4], [1, 0, 0, float(z)-r*.6]], r*.85, .35))
    return union(out)


def solid():
    """Sticla întreagă, în reperul drept: ramă întoarsă, față netedă, spate striat."""
    o = G.outline
    out = G.body([(0, o(-6, 9)), (.7, o(-2.6, 10)), (3.2, o(-.6, 11)), (6, o(0, 11)), (21, o(0, 11))])
    hollow = G.body([(FLOOR, o(-8, 6)), (6.5, o(-3.8, 8)), (22, o(-3.4, 8))])
    return union([out-hollow, *map(prism, FIELDS), marks()])


def fields_at(z, y):
    """Pentru fiecare punct: este pe un câmp striat și este pe o creastă?"""
    v = (y-G.LOW)/(G.HIGH-G.LOW)
    u = (z-G.inner(y))/(G.outer(y)-G.inner(y))
    inside, ridge = np.zeros(len(z), bool), np.zeros(len(z), bool)
    for u0, u1, low, high, pitch, slope, crest, flank, at, rows, lean in FIELDS:
        w = u
        for _ in range(4):                     # înclinarea depinde de înălțimea din câmp, deci u se află din aproape în aproape
            w = u-lean*(1-np.clip((v-low(w))/(high(w)-low(w)), 0, 1))
        here = (w > u0) & (w < u1) & (v > low(w)-1e-3) & (v < high(w)+1e-3)
        t = (w-u0)/(u1-u0)*count((u0, u1, low, high, pitch))
        inside |= here
        ridge = np.where(here, np.abs(t-np.round(t)) < crest+flank, ridge)
    return inside, ridge


def pane():
    m = solid().refine_to_length(STEP).to_mesh()
    p, f = np.asarray(m.vert_properties)[:, :3].astype(float), np.asarray(m.tri_verts).astype(int)
    q = p[f]
    normal = np.cross(q[:, 1]-q[:, 0], q[:, 2]-q[:, 0])
    normal /= np.maximum(np.linalg.norm(normal, axis=1), 1e-12)[:, None]
    d, y, z = q.mean(1).T
    inside, ridge = fields_at(z, y)
    back = (normal[:, 0] > .5) & (d > FLOOR+.01) & (q[..., 0].max(1) < 4.6) & inside
    kind = np.where(back & ridge, GROOVE, np.where(back | (d < -.01), FLUTE, GLASS))
    p[:, 0] += G.lens(p[:, 2], p[:, 1])
    v, n, f = shade(p, f, 34)
    return {k: [pick(v, n, f[kind == k])] for k in (GLASS, FLUTE, GROOVE)}


def pick(v, n, f):
    used, f = np.unique(f, return_inverse=True)
    return v[used], n[used], f.reshape(-1, 3)


def parts():
    """Ambele faruri; în dreapta, inscripțiile rămân citibile."""
    out = {}
    for hand, i in ((1, 635), (-1, 619)):
        G.HAND[0] = hand
        groups = pane()
        out[i] = groups if hand > 0 else {m: [(s[0]*[1, 1, -1], s[1]*[1, 1, -1], s[2][:, ::-1]) for s in q] for m, q in groups.items()}
    G.HAND[0] = 1
    return out
