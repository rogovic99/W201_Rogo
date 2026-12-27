"""Tablă îndoită, table presate și prinderi mici, comune modulelor V58. Milimetri, axe glTF."""
import numpy as np
from croi import turned                                     # noqa: F401  (inelele rămân goale la mijloc)
from kit import A, at, circle, cylinder, frame, nut, sheet, trail, unit     # noqa: F401
from manifold3d import CrossSection, Manifold


def rounded_path(points, r, n=5):
    """Linia frântă din plan cu colțurile rotunjite la raza r."""
    p = np.asarray(points, float)
    out = [p[0]]
    for a, b, c in zip(p, p[1:], p[2:]):
        u, w = unit(a-b), unit(c-b)
        half = np.arccos(np.clip(u@w, -1, 1))/2
        if half > 1.55:
            out.append(b)
            continue
        d = min(r/np.tan(half), np.linalg.norm(a-b)*.48, np.linalg.norm(c-b)*.48)
        q0, q1 = b+u*d, b+w*d
        for t in np.linspace(0, 1, n):
            out.append((1-t)**2*q0+2*t*(1-t)*b+t*t*q1)
    return np.array(out+[p[-1]])


def ribbon(points, t, r=0):
    """Secțiunea unei benzi de grosime t în jurul liniei frânte din plan."""
    p = rounded_path(points, r) if r else np.asarray(points, float)
    d = np.gradient(p, axis=0) if len(p) > 2 else np.array([p[1]-p[0]]*2)
    seg = np.diff(p, axis=0)
    seg /= np.linalg.norm(seg, axis=1)[:, None]
    n0 = np.c_[-seg[:, 1], seg[:, 0]]
    n = np.vstack([n0[:1], n0[:-1]+n0[1:], n0[-1:]])
    n /= np.linalg.norm(n, axis=1)[:, None]
    k = np.r_[1, 1/np.maximum((n[1:-1]*n0[1:]).sum(1), .35), 1][:, None]*t/2
    ring = np.vstack([p+n*k, (p-n*k)[::-1]])
    c = CrossSection([ring])
    return c if c.area() > 0 else CrossSection([ring[::-1]])


def fold(points, t, w, origin, a, b, r=0):
    """Tablă îndoită: profilul în planul (a, b), lățimea w centrată pe normala lui."""
    return ribbon(points, t, r).extrude(w).translate([0, 0, -w/2]).transform(frame(origin, a, b))


def plate(contour, t, origin, a, b):
    """Placă plană de grosime t, centrată pe planul (a, b)."""
    return contour.extrude(t).translate([0, 0, -t/2]).transform(frame(origin, a, b))


def poly(points, r=0.):
    """Contur din plan cu colțurile rotunjite; ordinea punctelor nu contează."""
    c = CrossSection([points])
    c = c if c.area() > 0 else CrossSection([points[::-1]])
    if r:
        from manifold3d import JoinType
        c = c.offset(-r, JoinType.Round, 2, 32).offset(2*r, JoinType.Round, 2, 32).offset(-r, JoinType.Round, 2, 32)
    return c


def hole(c, d, r, half=20., n=24):
    """Cilindru de scos, centrat în c, pe direcția d."""
    c, d = np.asarray(c, float), unit(d)
    return cylinder(c-d*half, c+d*half, r, n=n)


def flange_bolt(p, d, flat, length, thread, h=6.5, washer=None):
    """Șurub cu cap hexagonal și guler. `p` pe suprafața de strângere, `d` spre cap."""
    p, d = np.asarray(p, float), unit(d)
    w = washer or flat*.82
    return cylinder(p, p+d*1.8, w, n=36)+nut(p+d*1.6, p+d*(1.8+h), flat)+cylinder(p+d*(1.8+h), p+d*(2.4+h), flat*.48, flat*.42, 24)+cylinder(p-d*length, p+d*.5, thread, n=20)


def flange_nut(p, d, flat, bore, h=8., washer=None):
    """Piuliță cu guler; `p` pe suprafața de strângere, `d` în afară."""
    p, d = np.asarray(p, float), unit(d)
    w = washer or flat*.82
    s = cylinder(p, p+d*1.8, w, n=36)+nut(p+d*1.6, p+d*(1.8+h), flat)
    return s-cylinder(p-d*3, p+d*(h+6), bore, n=24)


def stud(p, d, length, r, back=0.):
    p, d = np.asarray(p, float), unit(d)
    return cylinder(p-d*back, p+d*(length-1), r, n=20)+cylinder(p+d*(length-1.01), p+d*length, r, r*.75, 20)


def pad(c, z0, z1, r=.8):
    """Placă din contur, cu muchiile teșite la ambele fețe."""
    from manifold3d import JoinType
    inner = c.offset(-r, JoinType.Round, 2, 24)
    return inner.extrude(z1-z0).translate([0, 0, z0])+c.extrude(z1-z0-2*r).translate([0, 0, z0+r])+c.offset(-r*.3, JoinType.Round, 2, 24).extrude(z1-z0-r*.8).translate([0, 0, z0+r*.4])
