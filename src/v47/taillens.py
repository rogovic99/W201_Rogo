"""Dispersoarele stopurilor, 1091 (stânga) și 1084 (dreapta). Planșa EPC 82/225.

Fotografiile 53876 (imaginile 0–4, 8, 9 și 11) arată fața exterioară netedă și prismele pe interior: câte o pernă de celule
în fiecare câmp, cu margine lisă, muchii de sus striate fin, trei trepte ieșite care se sting spre aripă și un capăt lis lângă aripă.
Inscripțiile sunt cele citite din fotografii. Curba în plan și decupajul din aripă rămân cele din V42 (src/v42/lamps.py, de unde sunt preluate `section` și `Lens`).
Pasul celulelor este măsurat pe fotografii după lățimea câmpurilor; adâncimile sunt estimate.
"""
from pathlib import Path

from atlas import Atlas
from materials import *
from glass import *

FULL = 470.                                                # lungimea de referință a curbei
LOW, BAND, RECESS = 629., (733.-629.)/5, -.5
FRAME = 88                                                 # materialul ramei negre, păstrată din V42
MOUTH = (616, 2010.5), (637, 2011), (676, 2024.5), (716, 2041), (737, 2051), (746, 2060)   # marginea aripii: (Y, X)
RIM = 9.                                                   # lățimea ramei negre la capăt
PROUD = 13.                                                # cât ies treptele față de câmpurile retrase
DEPTH = 1.5                                                # grosimea stratului neted din fața prismelor
CORNER = 9.                                                # raza colțului dinspre numărul mașinii
# (z0, z1, culoarea celulei, șanțul, stratul neted, pasul pe trepte (s, y), pasul în câmpurile retrase (s, y))
FIELDS = [(299.6, 375, RED, REDDARK, REDSKIN, (3.9, 3.0), (3.9, 3.0)),
          (375, 445, PEARL, PEARLDARK, CLEARSKIN, (5.4, 3.7), (5.4, 3.7)),
          (445, 520, REFLEX, REDDARK, REDSKIN, (2.6, 2.6), (1.75, 1.75)),
          (520, 592, RED, REDDARK, REDSKIN, (3.4, 2.8), (3.4, 2.8)),
          (592, None, AMBER, AMBERDARK, AMBERSKIN, (4.2, 3.4), (4.2, 3.4))]


def circled(text, r, square=False):
    c = (CrossSection.square([2.5*r, 1.9*r], True)-CrossSection.square([2.5*r-.7, 1.9*r-.7], True)) if square else CrossSection.circle(r, 40)-CrossSection.circle(r-.35, 40)
    return c.extrude(.3)+words(text, r*.95).translate([0, -r*.47, 0])


def marks():
    """Inscripțiile de pe treapta de sus și treapta de jos: (câmp, treaptă, relief centrat pe câmp). Citite din 53876/1, 2 și 3."""
    at = lambda s, u, v: s.translate([u, v, 0])
    line = lambda v, *items: [at(s, u, v) for u, s in items]
    out = [(0, 4, [*line(2.2, (-14, words('F', 3.2)), (9, words('P21W', 3.2))), *line(3.8, (-6.5, circled('E3', 3))),
                   *line(-5.6, (-14, words('F', 3.2)), (9, words('0044466', 3.2))), *line(-4, (-6.5, circled('e3', 2.3, True)))]),
           (1, 4, [*line(3.4, (0, words('P21W', 3.2))), *line(2.4, (-12.5, words('AR', 2.4)), (12.5, words('AR', 2.4))),
                   *line(-5, (0, words('44465', 3))), *line(-3.4, (-12.5, circled('E3', 3)), (12.5, circled('e3', 2.3, True)))]),
           (2, 4, [*line(1.4, (3, words('FIFFT', 4, step=1.05))), *line(-5.8, (3, words('F13 041821-S', 3.1)))]),
           (3, 4, [*line(4, (-12, words('RS1', 2.7)), (0, words('P21W', 2.7)), (11, words('R-S', 2.7))), *line(-.4, (0, words('7R01', 2.7))),
                   *line(-6.4, (0, words('44463', 2.7)), (-11.5, words('<', 2.4)), (11.5, words('<', 2.4))),
                   *line(-.2, (-11.5, circled('E3', 2.7)), (11.5, circled('e3', 2.1, True)))]),
           (4, 4, [*line(4, (-11.5, words('2a', 2.5)), (0, words('P21W', 2.7)), (11.5, words('2', 2.5))), *line(-.4, (0, words('6R01', 2.7))),
                   *line(-6.4, (0, words('44464', 2.7)), (-11.5, words('<', 2.4)), (11.5, words('<', 2.4))),
                   *line(-.2, (-11.5, circled('E3', 2.7)), (11.5, circled('e3', 2.1, True)))]),
           (2, 0, [*line(-1.4, (0, words('I', 2.7))), *line(0, (5, circled('E3', 2.7)), (18, circled('e3', 2.1, True)))])]
    ring_ = (CrossSection.circle(1.3, 24)-CrossSection.circle(.95, 24)).extrude(.3)
    arms = [box((a, -.17, 0), (b, .17, .3)) for a, b in ((-4, -1.2), (1.2, 4))]
    cross = union([ring_, *arms, *[s.rotate([0, 0, 90]) for s in arms]])
    return out+[(k, 2, [cross]) for k in range(5)]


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

    def end(self, y, rim=RIM):
        """Capătul dispersorului la înălțimea y, măsurat pe curbă."""
        k = (y-621)/110
        x = (self.a*(1-k)+self.b*k)[:, 0]
        return float(np.interp(-np.interp(y, *np.array(MOUTH).T)-rim, -x[300:], self.s[300:]))

    def fit(self, s, y):
        """Stațiile dincolo de colț se strâng sau se întind până la capătul de la înălțimea y."""
        s, bend = np.asarray(s, float), self.at(660)
        return np.where(s > bend, bend+(s-bend)*(self.end(y)-bend)/(FULL-bend), s)


class Shell(Lens):
    """Forma exterioară: d(s) pentru trepte și câmpuri, cu colț rotunjit la capătul dinspre număr și stingere spre aripă."""
    def height(self, s, y, proud):
        """Cât iese treapta la stația s; se stinge pe 70 mm, până la muchia capătului lis."""
        t = np.clip((self.flush()-s)/70, 0, 1)
        return RECESS+proud*PROUD*ease3(t)

    def flush(self):
        return FULL-15

    def wrap(self, s, d, r=CORNER):
        t = np.clip(s-self.first, 0, r)
        return d-r+np.sqrt(np.maximum(r*r-(r-t)**2, 0))

    first = .2

    def patch(self, s, y, d):
        """s: stații (k), y: înălțimi (m), d: m×k adâncimi."""
        return np.array([self.point(self.fit(s, q), q, e) for q, e in zip(y, d)])


def cells(a, b, pitch):
    n = max(1, round((b-a)/pitch))
    u = ((np.arange(n)[:, None]+[0, .1, .5, .9])/n).ravel()
    return a+(b-a)*np.append(u, 1), np.append(np.tile([1, .55, 0, .55], n), 1), np.append(np.tile([True, False, False, True], n), True)


def split(grid, dark, angle=25):
    """Foaie din rețea, împărțită în fețe normale și fețe de șanț."""
    v, n, f = surface(grid, angle)
    assert len(f) == 2*dark.size
    q = np.tile(dark.ravel(), 2)
    return (v, n, f[~q]), (v, n, f[q])


def build(lens):
    """Straturile pentru partea cu |Z|; punctele ies cu Z negativ, ca în V42."""
    out = {}
    add = lambda m, s: out.setdefault(m, []).append(s)
    corner = lens.at(655)
    for k, (z0, z1, face, groove, skin, step1, step0) in enumerate(FIELDS):
        a, b = (lens.first if k == 0 else lens.at(z0)+.15), (lens.at(z1)-.15 if z1 else FULL)
        round_ = lens.first+CORNER*(1-np.cos(np.linspace(0, np.pi/2, 9)))
        plain = np.unique(np.r_[round_ if k == 0 else a, np.arange(a+(CORNER if k == 0 else 0), b, 5)[1:], b])
        for j in range(5):
            y0, y1, proud = LOW+j*BAND, LOW+(j+1)*BAND, j % 2 == 0
            h = lambda s, e=0.: (lens.wrap(s, lens.height(s, y0, proud)-e) if k == 0 else lens.height(s, y0, proud)-e)
            floor = lambda s, e=0.: (lens.wrap(s, np.full(len(s), RECESS-e)) if k == 0 else np.full(len(s), RECESS-e))
            mix = lambda s, q, e=0.: floor(s, e)*(1-q)+h(s, e)*q
            # stratul neted din față; treapta are muchiile rotunjite și fața de sus aproape orizontală
            if proud:
                rows = [(y0, 0), (y0+.2, .9), (y0+.6, .98), (y0+1.2, 1), (y1-3.4, 1), (y1-2.9, .985), (y1-2.5, .93), (y1, 0)]
            else:
                rows = [(y0, 0), (y1, 0)]
            add(skin, surface(lens.patch(plain, [y for y, _ in rows], [mix(plain, q) for _, q in rows]), 34))
            if k == 0:                                     # capătul întors al treptei, până la carcasă
                wall = [lens.point(np.full(2, lens.first), y, np.array([mix(np.array([lens.first]), q)[0], RECESS-6.])) for y, q in rows]
                add(skin, surface(np.array(wall), 34))
            # marginea lisă și perna de prisme de pe interior
            p, q = (y0+2.4, y1-4.6) if proud else (y0+.1, y1-.1)
            s0, s1 = a+(CORNER if k == 0 else 3.2), (b-3.2 if z1 else lens.flush()-1)
            step = step1 if proud else step0
            s, hs, gs = cells(s0, s1 if z1 else corner+14, step[0])
            y, hy, gy = cells(p, q, step[1])
            if not z1:                                     # spre aripă rămân numai nervuri verticale mai late
                t, ht, gt = cells(corner+14, s1, 5.2)
                s, hs, gs = np.r_[s, t[1:]], np.r_[hs, ht[1:]], np.r_[gs[:-1], gt]
            weight = np.where(s > corner+14.01, 0, 1) if not z1 else np.ones(len(s))
            relief = -.55*min(1, step[0]/4)*(hs[None]**2+(hy**2)[:, None]*weight[None])
            grid = lens.patch(s, y, h(s, DEPTH)[None]+relief)
            dark = gs[:-1][None] | (gy[:-1][:, None] & (weight[:-1] > 0)[None])
            tile, line = split(grid, dark)
            add(face, tile)
            add(groove, line)
            edge = lambda s_, y_: add(groove, surface(lens.patch(s_, y_, [h(s_, DEPTH+.3)]*len(y_)), 34))
            inside = np.unique(np.r_[s0, plain[(plain > s0) & (plain < s1)], s1])
            if proud:
                edge(inside, [y0+1., p])
                edge(inside, [q, y1-3.6])
            edge(np.unique(np.r_[round_, s0] if k == 0 else np.linspace(a, s0, 3)), [y0+(1. if proud else .1), y1-(3.6 if proud else .1)])
            edge(np.linspace(s1, b, 5), [y0+(1. if proud else .1), y1-(3.6 if proud else .1)])
            if proud:                                      # fața de sus, cu striuri fine pe interior
                n = 2*round((b-a)/1.3)
                t = np.unique(np.r_[round_ if k == 0 else a, np.linspace(a+(CORNER if k == 0 else 0), b, n+1)])
                wave = np.where(np.arange(len(t)) % 2, .45, 0.)
                g = lens.patch(t, [y1-3.6, y1+.1], [h(t, DEPTH+.2), floor(t, DEPTH)])
                g[1, :, 1] -= wave
                g[0, :, 1] -= wave
                add(face if k != 2 else RED, surface(g, 20))
                add(groove, surface(lens.patch(plain, [y0-.1, y0+1.], [floor(plain, DEPTH), h(plain, DEPTH+.2)]), 34))
    return out


def moulded(lens, hand):
    """Inscripțiile în relief pe stratul neted. `hand` = 1: citite corect pe partea dreaptă (Z negativ); -1: pentru lampa oglindită."""
    out = {}
    for k, j, items in marks():
        z0, z1, *_ = FIELDS[k]
        s0 = lens.at((z0+z1)/2) if z1 else lens.at(592)+34
        y0 = LOW+(j+.5)*BAND-1.1

        def place(v):
            v = np.array(v, float)
            s = s0+hand*v[:, 0]
            base = np.array([lens.height(np.array([q]), 0, True)[0] for q in s])
            return np.vstack([lens.point(np.array([q]), y, np.array([d])) for q, y, d in zip(lens.fit(s, y0), y0+v[:, 1], base+v[:, 2]-.05)])
        s = union(items).refine_to_length(3).warp_batch(place)
        out.setdefault({RED: REDMARK, REFLEX: REDMARK, PEARL: PEARLDARK, AMBER: AMBERMARK}[FIELDS[k][2]], []).append(s if s.volume() > 0 else s)
    return out


def update(atlas):
    lens = Shell(Atlas(Path(__file__).resolve().parents[1]/'v41/generated/W201_V41.html'))
    turn = lambda q: q.mirror([0, 0, 1]) if isinstance(q, Manifold) else (q[0]*[1, 1, -1], q[1]*[1, 1, -1], q[2][:, ::-1])
    glass_ = build(lens)
    for i, side in ((1084, 1), (1091, -1)):
        frame_ = [p for p in atlas.parts(i) if p['material'] == FRAME]
        groups = {m: list(s) for m, s in glass_.items()}
        for m, s in moulded(lens, side).items():
            groups.setdefault(m, []).extend(s)
        put(atlas, i, {m: [q if side > 0 else turn(q) for q in s] for m, s in groups.items()}, frame_)
