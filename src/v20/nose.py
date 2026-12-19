"""Panoul frontal, în mm glTF. Secțiuni măsurate în V19 și profile estimate după fotografii."""
import numpy as np
from solid import loft, mesh, rounded, cylinder, box, merge


def panel():
    # |Z|, muchia din față, nivelul superior, lățimea poliței în X.
    # Polița se retrage în spatele grilei și coboară pe lângă colțul farului.
    stations = np.array([
        (0, -2030, 781, 32), (100, -2030, 781, 32), (225, -2029, 781, 32),
        (270, -2025, 781, 36), (303, -2016, 780, 33), (318, -2013, 779, 32),
        (327, -2013, 778, 11), (336, -2013, 765, 16), (345, -2013, 752, 23),
        (352, -2010, 746, 28), (360, -2012, 745, 32), (375, -2012, 745, 32),
        (412, -2005, 745, 34), (491, -1991, 745, 38), (578, -1974, 745, 40),
        (639, -1961, 745, 40), (670, -1954, 745, 38), (681, -1951, 745, 32),
        (684, -1948, 745, 26)])
    rings = []
    for z, x, y, width in np.vstack([stations[:0:-1]*[-1, 1, 1, 1], stations]):
        r = rounded(width, 1.6, .7, 5)
        rings.append(np.c_[x+width/2+r[:, 0], y-.8+r[:, 1], np.full(len(r), z)])
    part = loft(rings)
    # Păstrăm fereastra zăvorului și găurile de montaj ale panoului.
    part -= box([-2018, 775, -34], [-1990, 790, 34])
    for side in (-1, 1):
        for x, z, radius in [(-2017, 128, 4), (-2017, 226, 4), (-2010, 267, 5),
                             (-1987, 430, 4), (-1939, 653, 6)]:
            part -= cylinder([x, 740, side*z], [x, 785, side*z], radius, n=32)
        # Retururi verticale scurte spre radiator, în spatele conturului cromat.
        rings = []
        for y in [570, 573, 670, 731, 745.2]:
            r = rounded(13 if y > 570 else 10, 2.4, 1, 5)
            rings.append(np.c_[-2004+r[:, 0], np.full(len(r), y), side*(351+r[:, 1])])
        part += loft(rings)
    return part


def seal(side):
    # Prelungire a garniturii 620/636, după marginea de sus a dispersorului.
    rings = []
    for z, x in [(361, -2031), (364, -2030), (375, -2029), (412, -2023),
                 (491, -2010), (578, -1993), (639, -1980), (670, -1973), (682, -1970)]:
        h = np.interp(z, [361, 375, 640, 682], [3.3, 4.3, 5.2, 4])
        r = rounded(6, h, 1.2, 6)
        rings.append(np.c_[x+4+r[:, 0], 742.55+h/2+r[:, 1], np.full(len(r), side*z)])
    return loft(rings)


def update(a):
    a.parts(1101)[0] = a.primitive(15, *mesh(panel()))
    for i, side in [(620, -1), (636, 1)]:
        a.parts(i).append(a.primitive(14, *mesh(seal(side))))
    for k, p in enumerate(a.parts(348)):
        v, n, f, c, t = a.data_of(p)
        if k < 2:
            v += [0, 12, -6]
        else:
            # Ridicăm progresiv buza, fără a muta spatele capotei sau prinderea grilei.
            x, y, z = v.T
            w = np.clip((abs(z)-320)/42, 0, 1)*np.clip((800-y)/52, 0, 1)
            y += w*np.interp(abs(z), [360, 410, 680], [7, 6.5, 5.8])
            z += 1.5*np.clip((x+920)/25, 0, 1)*np.clip((-z-685)/10, 0, 1)
        a.parts(348)[k] = dict(p, attributes=dict(p['attributes'], POSITION=a.append(v/1000)))
    p = a.parts(1171)[0]
    v, n, f, c, t = a.data_of(p)
    x, y, z = v.T
    outer = abs(z) > 630
    inner = (x < -1980) & (abs(z) > 300)
    # Prinderile inferioare rămân la cota V19. Îndoire spre spatele semnalizării.
    posts = []
    for side in (-1, 1):
        rings = []
        for xx, yy in [(-1880, 435), (-1880, 492), (-1878, 500), (-1826, 565),
                       (-1822, 574), (-1822, 707), (-1823, 714), (-1857, 730), (-1862, 736), (-1862, 741)]:
            r = rounded(16, 30, 5)
            rings.append(np.c_[xx+r[:, 0], np.full(len(r), yy), side*(670+r[:, 1])])
        posts.append(mesh(loft(rings)))
    f = f[~outer[f].any(1)]
    y[inner & (y > 710)] -= 11
    rail = ~(outer | inner)
    z[rail] += np.sign(z[rail])*np.clip((405-abs(z[rail]))/65, 0, 1)*3
    x[rail] -= 6*np.clip((abs(z[rail])-480)/45, 0, 1)*np.clip((x[rail]+1860)/18, 0, 1)
    a.parts(1171)[0] = a.primitive(15, *merge((v, n, f), *posts),
        np.vstack([c]+[np.ones((len(m[0]), 4)) for m in posts]))
    p = a.parts(1173)[1]
    a.parts(1173)[1] = a.move(p, np.eye(3), [-7, 0, 0], a.data_of(p)[0][:, 1] > 700)
    # Păstrăm capătul din zăvor. Clemele urmează aceeași curbă ca teaca.
    for k, p in enumerate(a.parts(95)):
        v = a.data_of(p)[0]
        v[:, 1] += np.interp(v[:, 2], [30, 60, 260, 340, 380, 425, 515], [0, 4, 4, 6, 12, 12, 0])*np.clip((-v[:, 0]-1710)/70, 0, 1)
        a.parts(95)[k] = dict(p, attributes=dict(p['attributes'], POSITION=a.append(v/1000)))
    return {95: 'Cablu și cleme deasupra întăriturii, cu capătul în zăvor',
            348: 'Margine inferioară degajată deasupra farurilor',
            620: 'Garnitură superioară profilată deasupra farului drept',
            636: 'Garnitură superioară profilată deasupra farului stâng',
            1101: 'Panou profilat cu locaș pentru zăvor și aripi deasupra farurilor',
            1171: 'Întărituri laterale în spatele carcaselor farurilor',
            1173: 'Fixare superioară retrasă de la întăritura traversei'}
