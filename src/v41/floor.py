"""Covorașele 774–777, așezate pe mocheta 771/772.

Fața dreapta urmează conturul 31562 (201 680 69 62), oglindit; spatele urmează 54048 și 54049.
"""
import numpy as np
from doors import round_poly
from forms import *

THICK = 5.
# Contururi în plan: X, Z, rază. Partea stângă a mașinii are Z pozitiv.
DRIVER = [(-416, 648, 28), (-640, 648, 60), (-706, 596, 60), (-846, 580, 34), (-846, 366, 30), (-782, 361, 60), (-662, 360, 30), (-632, 330, 50),
          (-566, 324, 60), (-492, 277, 60), (-416, 240, 14)]
GUEST = [(-416, 648, 26), (-560, 654, 200), (-770, 650, 60), (-808, 636, 22), (-822, 604, 26), (-846, 590, 16), (-846, 332, 52), (-620, 328, 80),
         (-560, 322, 60), (-488, 273, 60), (-416, 240, 14)]
REAR = [(548, 638, 20), (400, 566, 40), (345, 544, 26), (334, 506, 14), (208, 512, 18), (208, 308, 18), (334, 314, 14), (345, 284, 26), (400, 268, 40), (548, 214, 20)]


def ground(x, z):
    """Mocheta: panta de sub pedale, câmpul înălțat din față și podeaua. Racordată la frângeri."""
    toe = 211.6+np.logaddexp(0, (-757-x)/9)*9*1.35
    low = 211.6-6.2*np.clip((x+570)/80, 0, 1)
    rise = 1.02*np.logaddexp(0, (np.interp(x, [-600, -500, -416], [312, 267, 224])-z)/4)*4*np.clip((-404-x)/20, 0, 1)
    return np.where(x > 0, 205.5, np.maximum(toe, low)+rise)


def mat(outline, side, button=None):
    c = np.asarray(round_poly(outline, 5))
    area = CrossSection([c]) if CrossSection([c]).area() > 0 else CrossSection([c[::-1]])
    # Placa plană se îndoaie după podea, cu o margine ușor teșită.
    body = area.offset(-2.2).extrude(THICK-1)+area.offset(-3.4).extrude(THICK)
    body = body.refine_to_length(24)
    def drape(v):
        x, z, h = v.T
        return np.c_[x, ground(x, z)+h, z*side]
    body = body.warp_batch(drape)
    q = np.vstack([c, c[:1]])
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]
    k = np.linspace(0, s[-1], int(s[-1]/6), endpoint=False)
    p = np.c_[np.interp(k, s, q[:, 0]), np.interp(k, s, q[:, 1])]
    t = np.roll(p, -1, 0)-np.roll(p, 1, 0)
    t /= np.hypot(*t.T)[:, None]
    m = np.c_[-t[:, 1], t[:, 0]]
    # Bordura cusută: bandă rotunjită, cu mici valuri de la surfilare.
    section = [(-3.4, .4), (-2.2, 4.6), (0, 5.9), (2.2, 4.6), (3.2, 2.6), (2.4, .2)]
    rings = []
    for i, (a, b) in enumerate(zip(p, m)):
        w = 1+.05*(-1)**i
        rings.append([(a[0]+u*b[0]*w, float(ground(a[0]+u*b[0]*w, a[1]+u*b[1]*w))+h*w, (a[1]+u*b[1]*w)*side) for u, h in section])
    edge = loft(rings, closed=True)
    # Umbrirea urmează panta calculată, ca triunghiurile lungi să nu lase cute.
    v, n, f = mesh(body, 34)
    x, z = v[:, 0], v[:, 2]*side
    up = np.c_[ground(x-1, z)-ground(x+1, z), np.full(len(v), 2.), (ground(x, z-1)-ground(x, z+1))*side]
    up /= np.linalg.norm(up, axis=1)[:, None]
    top = (v[:, 1]-ground(x, z) > THICK-.4) & ((n*up).sum(1) > .3)
    n[top] = up[top]
    out = {VELOUR: [(v, n, f)], BINDING: [edge]}
    if button:
        x, z = button
        y = float(ground(np.array(float(x)), np.array(float(z))))+THICK
        head = Manifold.sphere(1, 28).scale([10, 2.6, 10]).translate([x, y, z*side]) ^ box((x-12, y-.4, z*side-12), (x+12, y+4, z*side+12))
        out[RUBBER] = [head]
    return out


def update(atlas):
    put(atlas, 774, mat(DRIVER, 1, (-438, 470)))
    put(atlas, 776, mat(GUEST, -1, (-438, 470)))
    put(atlas, 775, mat(REAR, 1))
    put(atlas, 777, mat(REAR, -1))
    return {
        774: 'Covoraș cu degajări pentru suportul piciorului și accelerație, bordură surfilată și nasture',
        776: 'Covoraș cu colț decupat și lățire spre tunel, urcat pe panta din față, cu bordură și nasture',
        775: 'Covoraș trapezoidal cu limbă sub scaun și bordură surfilată',
        777: 'Covoraș trapezoidal cu limbă sub scaun și bordură surfilată',
    }
