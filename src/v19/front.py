"""Aripa dreaptă, racordul grilei și traversa. Milimetri în axele glTF."""
import numpy as np
from solid import loft, mesh, rounded


def wing(a):
    # Limitele dintre pielea V16 și fusta adăugată de trim.fender în V17.
    v, n, f, c, _ = a.data_of(a.parts(76)[0])
    l, normal, faces, color, _ = a.data_of(a.parts(77)[0])
    nv, nf, nl, fl = 1291, 2032, 1231, 1968
    assert f[:nf].max() < nv and faces[:fl].max() < nl
    right = np.unique(f[nf:])
    right = right[right < nv]
    left = np.unique(faces[fl:])
    left = left[left < nl]
    # Doar prelungirea se reflectă. Cele 12 suduri folosesc indicii originali din dreapta.
    flip = [1, 1, -1]
    d = np.linalg.norm(l[left, None]*flip-v[right], axis=2)
    assert len(left) == len(right) == len(set(d.argmin(1))) == 12 and d.min(1).max() < .1
    idx = np.arange(len(l)) + nv-nl
    idx[left] = right[d.argmin(1)]
    a.parts(76)[0] = a.primitive(15, np.vstack([v[:nv], l[nl:]*flip]),
        np.vstack([n[:nv], normal[nl:]*flip]), np.vstack([f[:nf], idx[faces[fl:, ::-1]]]),
        np.vstack([c[:nv], color[nl:]]))


def update(a):
    wing(a)
    for k, p in enumerate(a.parts(1101)):
        v, n, f, c, t = a.data_of(p)
        # Retragere sub capotă, cu tranziție spre capetele fixe ale traversei.
        weight = np.clip((345-abs(v[:, 2]))/105, 0, 1)*np.clip((v[:, 1]-713)/68, 0, 1)
        if k:
            assert np.all(weight == 1)
        a.parts(1101)[k] = a.primitive(p['material'], v+weight[:, None]*[10, -22, 0], n, f, c, t)
    # Secțiuni pe muchia din spate a ramei 709 și pe bordul capotei 348.
    chrome, seal = [], []
    for z in np.linspace(-308, 308, 81):
        u = abs(z)
        x = -2054 + .000353*u*u
        y = 806 - .00015*u*u
        end = np.interp(u, [0, 125, 225, 270, 308], [-2035, -2029, -2023, -2020, -2017])
        height = np.interp(u, [0, 125, 225, 270, 308], [815, 812, 805, 801, 796])
        r = rounded(end-x-1.6, 3.2, 1.25)
        t = r[:, 0]/(end-x-1.6)+.5
        chrome.append(np.c_[x-1+t*(end-x-1.6), y-1.6+r[:, 1]+t*(height-y-2), np.full(len(t), z)])
        r = rounded(8, 6, 1.8)
        seal.append(np.c_[end-1+r[:, 0], height-4.8+r[:, 1], np.full(len(r), z)])
    a.parts(709).append(a.primitive(52, *mesh(loft(chrome))))
    a.parts(715)[:] = [a.primitive(14, *mesh(loft(seal)))]
    return {76: 'Prelungire continuă sub semnalizarea dreaptă, sudată la aripă',
            709: 'Retur cromat curbat spre capotă', 715: 'Cordon profilat între ramă și capotă',
            1101: 'Traversă cu patru prinderi retrase sub capota închisă'}
