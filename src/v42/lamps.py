"""Dispersoarele stopurilor: trei nervuri ieșite și două retrase, câmpuri cu prisme și catadioptru roșu aprins.

Curba în plan și marginile câmpurilor sunt citite din dispersorul V41. Adâncimea treptelor, pasul prismelor
și teșiturile sunt estimate din fotografiile mașinii proprietarului.
"""
import numpy as np
from bumpers import sheet
from skin import write

RED, WHITE, AMBER = (156, 156), (207, 157), (208, 158)         # (câmpul cu prisme, muchia netedă)
REFLEX = (None, 156)                                           # materialul propriu, adăugat în update
BRIGHT = dict(name='Plastic catadioptru (roșu)', doubleSided=True,
              pbrMetallicRoughness=dict(baseColorFactor=[.78, .018, .012, 1], metallicFactor=0, roughnessFactor=.3))
FRAME = 88
FIELDS = [(299, 375, RED), (375, 445, WHITE), (445, 520, REFLEX), (520, 592, RED), (592, None, AMBER)]
LOW, HIGH = 629., 733.                                         # dedesubt rămâne rama neagră
BAND = (HIGH-LOW)/5
PROUD, DEEP = 12.5, -.5                                        # față de linia retrasă din V41
# Marginea din față a decupajului din aripă, citită din 78 și 79: (Y, X). Este înclinată, ca în fotografie.
MOUTH = (616, 2010.5), (637, 2011), (676, 2024.5), (716, 2041), (737, 2051), (746, 2060)
RIM = 9.                                                       # lățimea ramei negre la capăt
COARSE = 2.4                                                   # jumătate de prismă


def section(atlas, y, n=400):
    """Curba în plan a dispersorului V41 la înălțimea y, de la număr spre aripă. Întoarce (X, |Z|)."""
    out = []
    for p in atlas.parts(1084):
        if p['material'] not in (156, 157, 158):
            continue
        v, _, f, *_ = atlas.data_of(p)
        t = v[f]
        d = t[:, :, 1]-y
        for j in range(3):
            k = (j+1) % 3
            m = d[:, j]*d[:, k] < 0
            s = (d[m, j]/(d[m, j]-d[m, k]))[:, None]
            out.append(t[m, j]+s*(t[m, k]-t[m, j]))
    q = np.vstack(out)[:, [0, 2]]*[1, -1]
    q = q[np.argsort(-np.arctan2(q[:, 0]-1950, q[:, 1]-500))]
    q = q[np.r_[True, np.linalg.norm(np.diff(q, axis=0), axis=1) > .05]]
    q = q[::-1] if q[0, 1] > q[-1, 1] else q
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]
    r = np.linspace(0, s[-1], n)
    q = np.c_[np.interp(r, s, q[:, 0]), np.interp(r, s, q[:, 1])]
    for _ in range(12):                                        # fațetele V41 devin o curbă
        q[1:-1] = (q[:-2]+2*q[1:-1]+q[2:])/4
    return q


FULL = 470.                                                    # lungimea de referință a curbei


class Lens:
    def __init__(self, atlas):
        self.a, self.b = section(atlas, 621.), section(atlas, 731.)
        q = (self.a+self.b)/2
        self.s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]
        # spre aripă, curba se prelungește drept, ca să ajungă la decupajul înclinat
        more = np.arange(1, 41)[:, None]
        self.a, self.b = (np.vstack([c, c[-1]+(c[-1]-c[-6])/np.linalg.norm(c[-1]-c[-6])*more]) for c in (self.a, self.b))
        self.s = np.r_[self.s, self.s[-1]+more[:, 0]]
        q = (self.a+self.b)/2
        self.z = q[:, 1]
        t = np.gradient(q, axis=0)
        self.n = np.c_[t[:, 1], -t[:, 0]]/np.linalg.norm(t, axis=1)[:, None]

    def at(self, z):
        return None if z is None else float(np.interp(z, self.z[:300], self.s[:300]))

    def point(self, s, y, d):
        k = (y-621)/110
        q = self.a*(1-k)+self.b*k
        f = lambda c: np.interp(s, self.s, c)
        return np.c_[f(q[:, 0])+f(self.n[:, 0])*d, np.full(len(s), y), -(f(q[:, 1])+f(self.n[:, 1])*d)]

    def grid(self, s, rows):
        """Rânduri (y, retragere); nervurile se sting spre aripă, ca în fotografie."""
        g = []
        for y, d in rows:
            r = self.fit(s, y)
            fade = np.clip((self.end(y)-r)/30, .12, 1)*np.clip((r-s[0]+1.5)/7 if s[0] < 1 else 1, .2, 1)
            g.append(self.point(r, y, np.where(np.asarray(d) > 0, d*fade, d)))
        return np.array(g).transpose(1, 0, 2)

    def end(self, y, rim=RIM):
        """Capătul dispersorului la înălțimea y, măsurat pe curbă."""
        k = (y-621)/110
        x = (self.a*(1-k)+self.b*k)[:, 0]
        return float(np.interp(-np.interp(y, *np.array(MOUTH).T)-rim, -x[300:], self.s[300:]))

    def fit(self, s, y):
        """Stațiile dincolo de colț se strâng sau se întind până la capătul de la înălțimea y."""
        s, bend = np.asarray(s, float), self.at(660)
        return np.where(s > bend, bend+(s-bend)*(self.end(y)-bend)/(FULL-bend), s)


def build(atlas, bright):
    lens, out = Lens(atlas), {}
    add = lambda m, g, t: out.setdefault(m, []).append(sheet(g, t))
    for z0, z1, (face, edge) in FIELDS:
        a, b = lens.at(z0)+(.4 if z0 > 299 else .5), lens.at(z1)-.4 if z1 else FULL
        reflex, face = face is None, bright if face is None else face
        cells = max(2, round((b-a)/COARSE/2))
        s = np.linspace(a, b, 2*cells+1)
        wave = np.where(np.arange(len(s)) % 2, 0., -1.4)
        plain = np.linspace(a, b, max(4, round((b-a)/6)))
        if reflex:                                             # catadioptru: bare verticale, despărțite de șanțuri înguste
            bars = round((b-a)/4.4)
            s = np.unique(np.concatenate([a+(b-a)*(np.arange(bars)+k)/bars for k in (.0, .14, .86)]+[[b]]))
            wave = np.where(np.isin(np.arange(len(s)) % 3, (1, 2)), 0., -1.3)
        for k in range(5):
            y0, y1 = LOW+k*BAND, LOW+(k+1)*BAND
            proud = k % 2 == 0
            d = PROUD if proud else DEEP
            top = y1-5.5 if proud else y1
            low = y0+1.2 if proud else y0
            if reflex:
                rows = [(low, d+wave), (top, d+wave)]
            else:
                ys = np.linspace(low, top, 9)
                rows = [(y, d+wave+(0. if j % 2 else -.75)) for j, y in enumerate(ys)]
            add(face, lens.grid(s, rows), 2.)
            if proud:                                          # muchia teșită de sus și talpa nervurii
                flat = np.zeros(len(plain))
                add(edge, lens.grid(plain, [(top, flat+d), (top+2.5, flat+d-1.6), (y1, flat+d-5), (y1+.6, flat+DEEP)]), 1.6)
                add(edge, lens.grid(plain, [(y0-.6, flat+DEEP), (low, flat+d)]), 1.2)
    # rama neagră: sus, jos și la capătul înclinat
    s = np.linspace(.3, FULL+.5, 90)
    lip = lambda rows: sheet(lens.grid(s, [(y, np.full(90, d)) for y, d in rows]), 2.)
    side = []
    for y in np.linspace(624, 742, 17):
        a, b = lens.end(y)-.5, lens.end(y, .8)
        side.append(lens.point(np.linspace(a, b, 6), y, np.array([-3., 1.5, 3, 3, 1.5, -3])-3.5*max(0, y-725)/17))
    out[FRAME] = [lip([(621., 0.), (622., 4.), (627.5, 4.), (629, 0.)]), lip([(733., 0.), (735, 4.), (743, 3.), (744.8, -1.), (745.3, -22.)]),
                  sheet(np.array(side).transpose(1, 0, 2), 2.)]
    return out


def update(atlas):
    atlas.g['materials'].append(BRIGHT)
    right = build(atlas, len(atlas.g['materials'])-1)
    for i, flip in ((1084, 1), (1091, -1)):
        solids = {m: [s if flip > 0 else s.mirror([0, 0, 1]) for s in q] for m, q in right.items()}
        write(atlas, i, solids)
    return {i: 'Dispersor cu cinci trepte, câmpuri cu prisme și catadioptru roșu aprins, după fotografiile mașinii proprietarului.'
            for i in (1084, 1091)}
