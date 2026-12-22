"""Banda decorativă neagră, din două linii, lipită sub muchia de centură a caroseriei.

Forma: fotografia mașinii proprietarului (partea stângă, ușile). Linia subțire este sus, cea groasă jos, iar capetele
urmează rosturile ușilor. Pe aripi continuă aceeași muchie (estimat). Lățimile sunt estimate față de mânerul ușii.
"""
import numpy as np
from skin import surface
from solid import loft

ENAMEL = 180
SETS = ((76, -1), (77, 1), (78, -1), (79, 1), (1200, -1), (1201, 1), (1202, -1), (1203, 1))
SPAN = {76: (-1848, None), 77: (-1848, None), 78: (None, 2057), 79: (None, 2057)}      # capetele de la faruri, ca în V41
REAR = 874
# Căutarea muchiei pornește de la aceste înălțimi, citite din secțiuni prin panouri.
GUIDE = ((-1700, 721), (-1450, 729), (-1200, 738), (-900, 749), (-500, 757), (-130, 765), (160, 769), (500, 777), (900, 785),
         (1250, 791), (1600, 792), (2080, 791))
LINES = ((-6.6, -9.0), (-14.6, -20.6))                         # sus și jos față de vârful muchiei
INSET = 5.                                                     # până la marginea panoului


def outside(atlas, i, side):
    """Suprafața vopsită exterioară a nodului: z(x, y)."""
    p, m = [], []
    for part in atlas.parts(i):
        if atlas.g['materials'][part['material']]['name'] == 'Vopsea 355':
            v, _, f, *_ = atlas.data_of(part)
            t = v[f]
            n = np.cross(t[:, 1]-t[:, 0], t[:, 2]-t[:, 0])
            near = (t[:, :, 1].max(1) > 680) & (t[:, :, 1].min(1) < 830) & (abs(t[:, :, 2]).max(1) > 660)
            p.append(t[near]); m.append((n/np.linalg.norm(n, axis=1)[:, None])[near])
    p, m = np.concatenate(p), np.concatenate(m)
    return lambda x, y: surface(p, m, np.atleast_1d(x), np.atleast_1d(y), side=side)


def crease(faces):
    """Înălțimea muchiei, o singură curbă lină peste aripi și uși, pe ambele părți."""
    xs, ys = [], []
    for (i, side), z in faces.items():
        for x in np.arange(-1700, 2060, 20.):
            y = np.interp(x, *np.array(GUIDE, float).T)+np.arange(-16, 17, 1.)
            s = side*(z(np.full(len(y), x), y-3)-z(np.full(len(y), x), y+3))
            if np.isfinite(s).all() and s.max() > 1.3*s.min():
                w = np.clip(s-s.min()-.5*np.ptp(s), 0, None)
                xs.append(x); ys.append((w*y).sum()/w.sum())
    xs, ys = np.array(xs), np.array(ys)
    keep = abs(ys-np.interp(xs, *np.array(GUIDE, float).T)) < 8
    for _ in range(4):                                         # punctele de lângă clapetă și cupe ies din medie
        fit = np.polynomial.Chebyshev.fit(xs[keep], ys[keep], 8, domain=(-1850, 2060))
        keep = abs(ys-fit(xs)) < 3
    lo = fit(-1690.)                                           # spre far curba continuă cu panta ei
    slope = fit.deriv()(-1690.)
    return lambda x: np.where(np.asarray(x) < -1690, lo+slope*(np.asarray(x)+1690), fit(np.maximum(x, -1690.)))


def ends(z, y, lo, hi):
    """Primul și ultimul x cu tablă la înălțimea y(x)."""
    x = np.arange(lo, hi, 2.)
    d = np.gradient(z(x, y(x)), 2.)
    x = x[np.isfinite(d) & (abs(d) < .3)]                      # fără buza răsfrântă în rost
    return x.min(), x.max()


def ribbon(z, line, side, top, low, a, b):
    """Folie de 0,4 mm între două curbe, mulată pe panou; capetele au înclinarea marginii."""
    t = np.linspace(0, 1, max(8, int((b[0]-a[0])/8)))
    q = np.linspace(0, 1, 4)
    x = np.stack([a[0]+(a[1]-a[0])*k+t*((b[0]+(b[1]-b[0])*k)-(a[0]+(a[1]-a[0])*k)) for k in q], 1)
    y = line(x)+top+(low-top)*q
    d = z(x.ravel(), y.ravel()).reshape(x.shape)
    for c in d.T:                                              # raze care cad exact pe o margine de triunghi
        bad = ~np.isfinite(c)
        assert bad.mean() < .1, (bad.mean(), a, b)
        c[bad] = np.interp(np.where(bad)[0], np.where(~bad)[0], c[~bad])
    rings = [np.r_[np.c_[xx, yy, dd+side*.35], np.c_[xx, yy, dd-side*.35][::-1]] for xx, yy, dd in zip(x, y, d)]
    return loft(rings)


def stripes(atlas):
    faces = {(i, s): outside(atlas, i, s) for i, s in SETS}
    line = crease(faces)
    out = {}
    for (i, side), z in faces.items():
        lo, hi = SPAN.get(i, (None, None))
        out[i] = []
        for top, low in LINES:
            e = [ends(z, lambda x, o=o: line(x)+o, -1900, 2100) for o in (top, low)]
            a = [lo+3 if lo else k[0]+INSET for k in e]
            b = [hi-3 if hi else k[1]-INSET for k in e]
            out[i].append(ribbon(z, line, side, top, low, a, b))
    return out, line


def cast(p, origin, d):
    """Cea mai depărtată lovitură a unei raze orizontale în pânza de triunghiuri."""
    a, e1, e2 = p[:, 0], p[:, 1]-p[:, 0], p[:, 2]-p[:, 0]
    h = np.cross(d, e2)
    det = (e1*h).sum(1)
    det = np.where(abs(det) < 1e-9, np.nan, det)
    s = origin-a
    u = (s*h).sum(1)/det
    q = np.cross(s, e1)
    v, t = q@d/det, (e2*q).sum(1)/det
    with np.errstate(invalid='ignore'):
        ok = (u >= -1e-6) & (v >= -1e-6) & (u+v <= 1+1e-6) & (t > 0)
    return t[ok].max() if ok.any() else np.nan


def tris(atlas, i):
    p = np.concatenate([(lambda d: d[0][d[2]])(atlas.data_of(q)) for q in atlas.parts(i)
                        if atlas.g['materials'][q['material']]['name'] == 'Vopsea 355'])
    return p[(p[:, :, 1].max(1) > 700) & (p[:, :, 1].min(1) < 850) & (p[:, :, 0].max(1) > 1900)]


def wrap(p, rays, top, low, height):
    """Folia pe colț sau pe spate: `rays` dă originea și direcția pentru fiecare stație."""
    rings = []
    for o, d in rays:
        ys = height+top+(low-top)*np.linspace(0, 1, 4)
        r = np.array([cast(p, np.array([o[0], y, o[1]]), np.array([d[0], 0, d[1]])) for y in ys])
        if np.isfinite(r).all():
            q = np.array([[o[0]+d[0]*k, y, o[1]+d[1]*k] for k, y in zip(r, ys)])
            e = np.array([d[0], 0, d[1]])*.35
            rings.append(np.r_[q+e, (q-e)[::-1]])
    return loft(rings), np.array(rings)


def corner(atlas, i, side, line):
    """De la capătul liniei laterale, în jurul colțului, până la rostul portbagajului."""
    p, out, h = tris(atlas, i), [], float(line(2054.))
    rays = [((2054., side*560.), (np.cos(a), side*np.sin(a))) for a in np.radians(np.arange(90, 7.5, -2.))]
    for top, low in LINES:
        out.append(wrap(p, rays, top, low, h))
    return out


def update(atlas):
    from solid import merge, mesh
    changed = {}
    found, line = stripes(atlas)
    for i, side in ((78, -1), (79, 1)):
        found[i] += [s for s, _ in corner(atlas, i, side, line)]
    p, h = tris(atlas, REAR), float(line(2054.))
    zs = np.linspace(-572, 572, 90)
    found[REAR] = [wrap(p, [((2000., z), (1., 0.)) for z in zs], top, low, h)[0] for top, low in LINES]
    for i, solids in found.items():
        parts = atlas.parts(i)
        old = [k for k, p in enumerate(parts) if p['material'] == ENAMEL]
        if i == REAR:                                          # aici emailul negru ține și literele numărului
            parts.append(atlas.primitive(ENAMEL, *merge(*[mesh(s, 34) for s in solids])))
            continue
        assert len(old) == 1, (i, old)
        parts[old[0]] = atlas.primitive(ENAMEL, *merge(*[mesh(s, 34) for s in solids]))
        changed[i] = 'Banda neagră din două linii este lipită sub muchia curbată a caroseriei, ca pe mașina proprietarului.'
    return changed
