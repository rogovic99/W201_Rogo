"""1116 și 1117: tampoanele rotunde ale motorului, brațele turnate și scutul termic din dreapta.

Surse: planșa EPC 24/015 (5 tampon, 8 scut, 11 și 14 șuruburi), brațul 601 094 13 41 (piesa 25376) și scutul 25327, ambele de la
un 190 D (Classic Mercedes Parts). Cotele și poziția brațelor sunt estimate; brațul din dreapta este oglindit.
"""
from bay import *
from engine import body, tilted

CX, CZ = -1476., 258.


def ring(y, r, z, n=40):
    t = np.arange(n)*2*np.pi/n
    return [(CX+r*np.cos(a), y, z+r*np.sin(a)) for a in t]


def cushion(z):
    can = turned([(234, .5), (234, 24), (238, 31), (244, 36), (262, 38.5), (263, 41), (268, 41), (269, 38), (269, .5)], (CX, 0, z), (0, 1, 0), 64)
    rubber = turned([(268.5, .5), (268.5, 37), (273, 39.5), (280, 39), (287, 34), (291, 30), (291, .5)], (CX, 0, z), (0, 1, 0), 64)
    cap = turned([(288, .5), (288, 31.5), (291, 32), (296, 28), (299, 20), (300.6, 13), (300.6, .5)], (CX, 0, z), (0, 1, 0), 64)
    for k in range(10):                                                    # canelurile capacului
        a = k*np.pi/5
        c, s = np.cos(a), np.sin(a)
        cap -= hull([(CX+r*c-d*s, y, z+r*s+d*c) for r, y in ((17, 299.5), (30, 293)) for d in (-1.6, 1.6)]+[(CX+r*c-d*s, 306, z+r*s+d*c) for r in (17, 30) for d in (-2.4, 2.4)])
    return can, rubber, cap


def arm(s):
    """Braț în formă de jgheab: talpă, doi pereți și două nervuri, cu trei prinderi în bloc."""
    b = -1432 if s > 0 else -1453                                          # în dreapta trece cablul de masă 290
    q = lambda x0, x1, y0, y1, z: [(x, y, s*z) for x in (x0, x1) for y in (y0, y1)]
    near = lambda *a: [tuple(body(p)) for p in q(*a)]                      # prinderile din bloc se înclină odată cu motorul
    outer = hull(ring(300.8, 17, s*CZ)+ring(322, 17, s*CZ)+q(-1504, -1448, 302, 324, 212))
    outer += hull(q(-1504, -1448, 302, 324, 212)+near(-1520, b, 304, 386, 136))
    outer += hull(near(-1520, b, 314, 386, 118)+near(-1520, b, 310, 386, 141))                # talpa, până la peretele blocului
    inner = hull(q(-1499, -1453, 309, 330, 212)+near(-1514, b-6, 311, 400, 147))+hull(q(-1499, -1453, 309, 330, 212.5)+q(-1486, -1466, 309, 330, 234))
    for x in (-1489, (b-1476)/2+4):
        inner -= hull([(x+d, y, s*z) for d in (-2.2, 2.2) for y, z in ((300, 140), (300, 226), (318, 226), (366, 146))])
    inner -= box((-1520, 300, min(s*186, s*190)), (-1430, 326, max(s*186, s*190)))
    cast = outer-inner
    bolts = Manifold()
    for x, y in ((-1504, 322), (b-16, 322), ((b-1520)/2, 372)):
        cast += tilted(cylinder((x, y, s*140), (x, y, s*156), 11, n=32))
        bolts += tilted(cylinder((x, y, s*155.5), (x, y, s*158), 10.5, n=28)+cylinder((x, y, s*157.5), (x, y, s*165), 8, n=6))
    return cast, bolts


def shield():
    def shell(d):
        t = np.linspace(0, np.pi, 24)
        plan = lambda r, y: [(CX+r*np.cos(a), y, -CZ-r*np.sin(a)) for a in t]+[(CX+r*k, y, -218) for k in (-1, 1)]
        return hull(plan(49-d, 306)+plan(47-d, 318)+plan(35-d, 326.4-d)) if d else hull(plan(49, 306)+plan(47, 318)+plan(35, 326.4))
    out = shell(0)-shell(1.6).translate([0, -.01, 0])-hull([(CX+k*(47.4), y, z) for k in (-1, 1) for y in (300, 315) for z in (-214, -228)])
    out -= hull([(CX+k*w, y, z) for k in (-1, 1) for w, y in ((47.4, 300), (45.4, 317.6), (33.4, 324.6)) for z in (-210, -222)])
    out += turned([(324.6, 15), (326.6, 15), (329, 11), (329, .5), (324.6, .5)], (CX, 0, -CZ), (0, 1, 0), 40)
    return out-box((CX-2, 320, -290), (CX+2, 330, -279))


def update(atlas):
    cast, rubber, steel = [], [], []
    for s in (-1, 1):
        can, soft, cap = cushion(s*CZ)
        body, bolts = arm(s)
        y = 329 if s < 0 else 322
        bolts += cylinder((CX, y-.3, s*CZ), (CX, y+2, s*CZ), 11.5, n=32)+cylinder((CX, y+1.8, s*CZ), (CX, y+10, s*CZ), 9, n=6)
        cast += [body, cap]
        rubber.append(soft)
        steel += [can, bolts]
    put(atlas, 1116, {ALU: cast, RUBBER: rubber, STEEL: steel})
    put(atlas, 1117, {ALU: [shield()]})
    return {
        1116: 'Tampoane rotunde cu carcasă, burduf și capac canelat, pe brațe turnate în formă de jgheab',
        1117: 'Scut ambutisat, așezat peste tamponul din dreapta, sub șurubul lui, în locul plăcii verticale',
    }
