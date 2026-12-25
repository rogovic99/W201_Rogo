"""Semnalizatoarele din față: 646–648 (stânga), 630–632 (dreapta). Planșa EPC 82/180.

Fotografii: classicmercedesparts.co.uk 33678 (Bosch 1 305 232 034, din toate părțile) și 25223 (de pe un 190 D),
190 E Evolution I (The MB Market) pentru lampa montată. Mărimea vine din locașul aripii; restul cotelor sunt estimate.
"""
from materials import *
from glass import *
import mouth
from manifold3d import Mesh

SEAM = 693.4                                                # rostul față de far
FOOT = 570.                                                 # muchia de jos
ORANGE, PRISM, MIRROR, RUBBER, CREAM, WHITE = 94, 208, 153, 14, 250, 146
BANDS = 7


def plan(y, t):
    """Curba în plan la înălțimea y: t=0 la far, t=1 la muchia din spate a aripii. Întoarce (X, z)."""
    y, t = np.broadcast_arrays(np.asarray(y, float), np.asarray(t, float))
    b = np.array([mouth.rear(y)+8, mouth.skin(mouth.rear(y)+8, y)-1.2])
    a = np.array([lens(SEAM, y)+1.5, np.full(y.shape, SEAM)])
    drop = 776-b[1]
    p1 = a+np.array([np.full(y.shape, 7.), 29-.35*drop])
    p2 = b-np.array([np.full(y.shape, 62.), 7+0*y])
    return (1-t)**3*a+3*t*(1-t)**2*p1+3*t*t*(1-t)*p2+t**3*b


def at(x, y, d=0.):
    """Punctul de pe dispersor cu X dat, retras cu d de-a lungul normalei."""
    x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float))
    lo, hi = np.zeros(x.shape), np.ones(x.shape)
    for _ in range(24):
        m = (lo+hi)/2
        less = plan(y, m)[0] < x
        lo, hi = np.where(less, m, lo), np.where(less, hi, m)
    t = (lo+hi)/2
    e = 1e-3
    s = lambda a, b: np.moveaxis(np.array([plan(a, b)[0], a, plan(a, b)[1]]), 0, -1)
    g = np.cross(s(y+e*50, t)-s(y-e*50, t), s(y, t+e)-s(y, t-e))
    g /= np.linalg.norm(g, axis=-1)[..., None]
    g *= np.sign(g[..., 2:])
    return s(y, t)-g*np.asarray(d, float)[..., None], g


def contour(shrink=0.):
    """Conturul dispersorului în planul X, Y, cu colțurile din spate rotunjite. Jos urmează buza aripii, care urcă ușor spre spate."""
    k = shrink
    top = lambda x: float(mouth.edge(x))-3.6-k
    foot = lambda x: float(np.interp(x, (-2014, -1935, -1888), (565.6, 568.2, 573)))+k
    front = lambda y: float(lens(SEAM, y))+1.5+k*1.03
    back = lambda y: float(mouth.rear(y))-3.6-k
    y0, y1 = foot(-1888), top(-1857-k)
    pts = [(front(foot(-2010)), foot(-2010)), (-1960, foot(-1960)), (-1925, foot(-1925)), (back(y0), y0), (back(y1), y1), (-1885, top(-1885)), (-1920, top(-1920)), (front(top(-1960)), top(-1960))]
    r = max(k, 0)
    return CrossSection([ring(pts, [.6, 60, 40, max(17-r, 5), max(10-r, 3), 60, 60, .6], 7).tolist()])


def shingle(y):
    """Cele șapte trepte: fiecare fâșie iese spre mijloc și intră spre rostul dintre ele."""
    span = (742.-FOOT)/BANDS
    f = ((np.asarray(y, float)-FOOT)/span) % 1
    return 2.6*(1-abs(2*f-.86)**3*np.where(f > .43, .72, 1.45)).clip(0, 1)


def sheet_(x0, x1, y0, y1, nx, ny, d, ribs=False):
    x, y = np.meshgrid(np.linspace(x0, x1, nx), np.linspace(y0, y1, ny))
    return at(x, y, np.full(x.shape, float(d))-(shingle(y) if ribs else 0))[0]


def slab(c, d0, d1, step=5., ribs=False):
    """Volum între adâncimile d0 și d1 sub dispersor, decupat de un contur în X, Y."""
    x0, y0, x1, y1 = c.bounds()
    nx, ny = int((x1-x0+8)/step)+2, (BANDS*8+1 if ribs else int((y1-y0+8)/step/1.6)+2)
    if ribs:
        y0, y1 = FOOT+4, 742-4
    a, b = (sheet_(max(x0-4, -2014), min(x1+4, -1842), y0-4, y1+4, nx, ny, d, r) for d, r in ((d0, ribs), (d1, False)))
    m, k = a.shape[:2]
    i = np.arange(m*k).reshape(m, k)
    p, q, r, s = i[:-1, :-1].ravel(), i[1:, :-1].ravel(), i[1:, 1:].ravel(), i[:-1, 1:].ravel()
    top = np.vstack([np.c_[p, q, r], np.c_[p, r, s]])
    loop = np.r_[i[:-1, 0], i[-1, :-1], i[:0:-1, -1], i[0, :0:-1]]
    u, w = loop, np.roll(loop, -1)
    f = np.vstack([top, top[:, ::-1]+m*k, np.c_[w, u, u+m*k], np.c_[w, u+m*k, w+m*k]])
    v = np.vstack([a.reshape(-1, 3), b.reshape(-1, 3)])
    solid = Manifold(Mesh(v.astype('f4'), f.astype('u4')))
    if solid.volume() < 0:
        solid = Manifold(Mesh(v.astype('f4'), f[:, ::-1].astype('u4')))
    assert solid.status().name == 'NoError' and solid.volume() > 0, solid.status()
    return solid^up(c, 640, 830)


DRUM = np.array([-1956., 653.])                             # centrul cupei reflectorului, văzut din lateral


def within(poly_, p):
    """Punctele p aflate în poligon (regula par–impar)."""
    a, b = poly_, np.roll(poly_, -1, 0)
    x, y = p[:, :1], p[:, 1:2]
    cross = (a[:, 1] > y) != (b[:, 1] > y)
    with np.errstate(divide='ignore', invalid='ignore'):
        hit = x < a[:, 0]+(y-a[:, 1])*(b[:, 0]-a[:, 0])/(b[:, 1]-a[:, 1])
    return (cross & hit).sum(1) % 2 == 1


def prisms():
    """Rețeaua de prisme din spatele dispersorului, mai închisă în dreptul cupei reflectorului."""
    c = contour(5.6)
    x0, y0, x1, y1 = c.bounds()
    nx, ny = int((x1-x0)/4.6), BANDS*6
    y = np.linspace(FOOT, 742, ny*2+1)
    x = np.linspace(-2010, x1+1, nx*2+1)
    xx, yy = np.meshgrid(x, y)
    bump = np.where((np.arange(len(x)) % 2)[None]*(np.arange(len(y)) % 2)[:, None], 0., 1.25)
    poly_ = [np.array(q) for q in c.to_polygons()][0]
    # x pornește de la muchia raclată dinspre far
    lead = lens(SEAM, yy)+1.5+6.2
    xx = lead+(xx-x[0])/(x[-1]-x[0])*(np.maximum(mouth.rear(np.minimum(yy, 709))-9.4, lead+20)-lead)
    p, _ = at(xx, yy, .9+bump-shingle(yy))
    v, n, f = surface(p, 24)
    mid = v[f].mean(1)
    inside = within(poly_, mid[:, :2])
    dark = np.hypot(mid[:, 0]-DRUM[0], mid[:, 1]-DRUM[1]) < 63
    return (v, n, f[inside & ~dark]), (v, n, f[inside & dark])


def parts():
    c = contour()
    lens_ = slab(c, 0, 2.6, 5, True)                       # corpul portocaliu cu trepte
    rim = slab(c-contour(6), -1.2, 12, 4)
    light, dark = prisms()
    groove = slab(contour(-2.9)-contour(-.2), .6, 15, 4)
    lip = slab(contour(-3.3)-contour(1), 12, 15, 5)
    tray = slab(contour(3), 13, 15, 8)+slab(contour(3)-contour(5), 12, 24, 8)
    q, g = at(DRUM[0], DRUM[1], 14.)
    ax = np.array([.2, 0, -.98])                          # fața cupei privește spre mijlocul mașinii și puțin spre spate
    ax /= np.linalg.norm(ax)
    top = 19.                                               # cât iese cupa în spatele tăvii; farul vecin nu lasă mai mult
    drum = turned([(-20, 50), (3, 49.5), (12, 48), (17, 46.6), (top, 44.4), (top, .5)], q, ax, 56)
    hollow = turned([(-30, 48), (3, 47.6), (11, 46.2), (15.5, 44.8), (top-2, 43), (top-2, .5)], q, ax, 56)
    back = np.array([1., 0, .05])                          # tubul becului iese de sub marginea cupei, pe lângă tavă
    back /= np.linalg.norm(back)
    centre = q-ax*4+back*4
    neck = cylinder(centre+back*30, centre+back*64, 15.6, 16.6, 40)
    behind = slab(contour(4), 13, 52, 8)                    # nimic nu iese în fața tăvii
    tray = tray-turned([(-30, 48.6), (30, 48.6)], q, ax, 56)+((drum-hollow)^behind)+(neck-cylinder(centre-back*5, centre+back*68, 14, n=36)-hollow)
    # cupa se continuă drept spre far, cu fața la nivelul capacului; lângă rost stau două plăcuțe drepte (33678, imaginea 6)
    w = np.cross([0, 1., 0], ax)
    w /= np.linalg.norm(w)
    spot_ = lambda i, y, k: q+w*i+ax*k+[0, y-q[1], 0]
    block = lambda i, y0, y1, k0, k1, cut: hull([spot_(a, y, k) for a in i for y, k in ((y0, k0[0]), (y1, k0[1]), (y0+cut, k1), (y1-cut, k1))])
    inside = block((0, 112), q[1]-47, q[1]+47, (-34, -28), top-2, 4.6)^box((-2060, 540, 696.6), (-1800, 800, 800))
    shut = hollow^box((-2060, 540, 696.6), (-1800, 800, 800))     # peretele dinspre far rămâne întreg și în dreptul cupei
    tray = tray-(inside^slab(contour(5), 0, 52, 8))+((block((0, 108), q[1]-49, q[1]+49, (-34, -28), top, 4.6)-inside-shut)^slab(contour(1), 13, 52, 8))
    tray += (block((-7, 60), 575, 602, (-32, -30), 8, .5))^behind
    tray += slab(contour(3), 13, 15, 8)-inside-hollow   # rama plată din jurul cupei
    pad = contour(5)^CrossSection([[(-2020, 704), (-1912, 704), (-1917, 731), (-2020, 731)]])
    tray += slab(pad, 13, 21, 6)                           # plăcuța de sus, paralelă cu tava
    glue = slab(contour(.8)-contour(2.9), 12.2, 15, 6)       # cordonul bej dintre dispersor și tavă
    away = box((-2060, 540, 600), (-1800, 800, 694.5))     # nu trece de farul vecin
    tray -= away
    # peretele dinspre far închide tava până la dispersor, cu cordonul bej lângă el
    wall = lambda d0, d1: slab(contour(1.2), d0, d1, 5)^box((-2060, 540, 694.5), (-1800, 800, 696.2))
    tray += wall(5.4, 15)
    glue += wall(2.8, 5.4)
    tray += slab(contour(1.2), 12.6, 15.2, 5)^box((-2060, q[1]-49, 694.5), (-1800, q[1]+49, 705))  # treapta dintre fața cupei și perete
    end = centre+back*60
    holder = cylinder(end, end+back*9, 18.5, n=40)
    for t in np.radians((20, 110, 200, 290)):
        r = np.array([0, np.sin(t), np.cos(t)])
        s = np.array([0, np.cos(t), -np.sin(t)])
        holder += hull([end+r*a+s*b+back*c_ for a in (12, 19) for b in (-5, 5) for c_ in (7, 15)])
    pins = [cylinder(end+[8, k*5.5, 0], end+[21, k*5.5, 0], 1.8, n=16) for k in (-1, 1)]
    bulb = cylinder(centre+back*28, centre+back*45, 7.6, n=28), Manifold.sphere(10, 32).translate((centre+back*18).tolist())+cylinder(centre+back*20, centre+back*30, 8.5, 6.5, 28)
    # brațul spre spate, cu tija și cele două piulițe de plastic
    a0, a1 = np.array([-1945., 604, 736]), np.array([-1826., 612, 738])
    arm = Manifold.batch_hull([box(a0-[0, 15, 1.2], a0+[1, 15, 1.2]), box(a1-[1, 7, 1.2], a1+[0, 7, 1.2])])
    for sg in (-1, 1):
        arm += Manifold.batch_hull([box(a0+[0, sg*14-1, -9], a0+[1, sg*14+1, 9]), box(a1+[-1, sg*6-1, -6], a1+[0, sg*6+1, 5])])
    arm += cylinder(a1-[0, 0, 6], a1+[0, 0, 5], 7, n=24)
    arm -= box((-2060, 540, 600), (-1800, 800, 694.5))
    inward = np.array([0, 0, -1.])
    stud = cylinder(a1, a1+inward*36, 2.6, n=16)
    wheel = turned([(8, 17), (8.8, 18), (13.2, 18), (14, 17), (14, 5)], a1, inward, 48)-union([cylinder(a1+inward*7+[11*np.cos(t), 11*np.sin(t), 0], a1+inward*15+[11*np.cos(t), 11*np.sin(t), 0], 2.4, n=12) for t in np.radians((30, 150, 270))])
    wheel += union([cylinder(a1+inward*8.6+[18*np.cos(t), 18*np.sin(t), 0], a1+inward*13.4+[18*np.cos(t), 18*np.sin(t), 0], .7, n=6) for t in np.linspace(0, 2*np.pi, 40, endpoint=False)])
    button = turned([(15, 9), (17, 13.5), (29, 14.5), (31, 13), (31, 4)], a1, inward, 48)
    face = q+ax*(top+.4)-w*16
    e = np.cross(ax, w)
    # eticheta galbenă de 33 × 41 mm, cu textul din fotografia 7; din spate, w este spre dreapta
    label = hull([face+w*(i+2.5*np.cos(t))+e*(j+2.5*np.sin(t))+ax*k for i in (-14, 14) for j in (-18, 18) for k in (-.6, .1) for t in np.linspace(0, 2*np.pi, 24, endpoint=False)])
    turn = HAND[0]
    ink, pale = [], []
    for text, u, v, size, width, where in (('BOSCH', 0, 16, 3.4, .24, ink), ('1 305 232 034' if turn > 0 else '', 0, 12.6, 2.4, .12, pale), ('L' if turn > 0 else 'R', 5.5, -1.5, 10.5, .26, pale),
                                           ('081', -11, .5, 2.4, .12, pale), ('752', -11, -3, 2.4, .12, pale), ('W 201', 6.5, -6, 2.4, .12, pale), ('P25-1', 6.5, -10, 2.4, .12, pale),
                                           ('000 820 5521' if turn > 0 else '000 820 5621', 0, -15, 2.4, .12, pale), ('Made in Germany', 0, -18.6, 2.2, .16, ink)):
        if text:
            size_ = size*min(1, 30/(size*.86*len(text)))
            where.append(words(text, size, width, .86*size_/size).transform(np.c_[w*turn, e, ax, face+w*u*turn+e*v+ax*.05]))
    ink, pale = union(ink), union(pale)
    # colțul de sus dinspre far face loc garniturii 636
    corner = bent(body([(-4, outline(3.1, 12)), (34, outline(3.1, 12))]), 4)^box((-2060, 727, 685), (-1900, 760, 705))
    tray, glue = tray-corner, glue-corner
    return {646: {ORANGE: [rim-corner, dark], PRISM: [light], TINT: [lens_-corner]},
            647: {RUBBER: [groove+lip-corner]},
            648: {MIRROR: [tray], WHITE: [arm], CREAM: [holder, wheel, glue], 155: [button], 21: [union(pins), stud], 91: [bulb[0]], 92: [bulb[1]], LABELY: [label], INK: [ink], OCHRE: [pale]}}


LABELY = 226


def warp(atlas):
    mouth.update(atlas)
