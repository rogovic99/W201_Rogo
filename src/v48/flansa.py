"""Planul de îmbinare motor–cutie: conturul flanșei, găurile, axele și reperele comune.

Conturul și găurile vin din desenele de service P01-0160 și P01-2207 (manual 602, 01-130 și 01-140), în reperul blocului: Z spre stânga
mașinii, Y în sus, față de axul cotit. Verificate cu fotografia clopotului 717.412 (classicmercedesparts.co.uk 43032): zece din douăsprezece
găuri cad la cel mult 4 mm. EPC 25/015: șase șuruburi în bloc și două M10×45 în baie. Scara vine din distanța ax cotit–fața chiulasei, 235 mm."""
from kit import *

AXIS = 384.                                                # axul cotit, V45
DROP = 14.6                                                # în V47 cutia stătea cu 14,6 mm peste axul cotit și cobora cu 2,8° spre spate
CRANK_FACE = -1202.                                        # fața flanșei arborelui cotit
SHAFT = A(0, AXIS, 0)
MOUTH = A(CRANK_FACE, AXIS, 0)
TILT = 0.                                                  # arborele primar stă în rulmentul din arborele cotit: cutia este coaxială cu motorul
TURN = np.array([[np.cos(TILT), np.sin(TILT), 0], [-np.sin(TILT), np.cos(TILT), 0], [0, 0, 1]])
PLANE = -1157.                                             # planul bloc–clopot: 45 mm în spatele flanșei arborelui, din fotografia 43032_04
JOINT = -94.                                               # linia bloc–baie, în reperul blocului
SLANT = np.radians(15)

HOLES = dict(H1=(-61.3, 185), H2=(62, 185), H3=(121.6, 125), H4=(165, 59.6), H5=(170, -43), H6=(88.5, -148.5), H7=(-83, -150), H8=(-166.4, -52), H9=(-170.2, 33.1),
             H10=(-125.8, 116.3))
DOWELS = dict(D1=(147.8, 99.6), D2=(-173.5, -7.6))
OUTLINE = [(-71, 192), (-67, 196), (-54, 196), (48, 198), (63, 197), (71, 190), (106, 153), (118, 145), (130, 132), (130, 120), (136, 111), (151, 110), (156, 99), (153, 89),
           (162, 74), (171, 67), (199, 48), (212, 28), (216, 2), (209, -23), (189, -41), (180, -50), (166, -59), (154, -81), (147, -97), (145, -113), (132, -127), (100, -143),
           (93, -157), (77, -160), (-23, -166), (-77, -160), (-93, -152), (-98, -138), (-126, -112), (-147, -76), (-151, -64), (-174, -61), (-177, -43), (-184, -13), (-183, 0), (-173, 21),
           (-182, 30), (-180, 40), (-169, 47), (-163, 65), (-140, 110), (-137, 123), (-128, 130), (-118, 128), (-103, 149), (-82, 183)]
STARTER = (163.4, 8.1)                                     # la mijlocul urechilor H4 și H5, la distanța de angrenare de 163,6 mm


def car(q):
    """(Z, Y) din reperul blocului în cel al mașinii, tot față de axul cotit."""
    q = np.asarray(q, float)
    c, s = np.cos(SLANT), np.sin(SLANT)
    return np.stack([q[..., 0]*c-q[..., 1]*s, q[..., 1]*c+q[..., 0]*s], -1)


def lean(q):
    """Trece un corp, o suprafață sau un punct din reperul cutiei în cel al mașinii."""
    if isinstance(q, Manifold):
        return q.transform(np.c_[TURN, MOUTH-TURN@MOUTH])
    if isinstance(q, tuple) and len(q) == 3 and np.ndim(q[0]) == 2:
        return ((q[0]-MOUTH)@TURN.T+MOUTH, q[1]@TURN.T, q[2])
    return TURN@(np.asarray(q, float)-MOUTH)+MOUTH


def across(cs, x0, x1, c=(0, 0, 0)):
    """Contur (Z, Y) extrudat de-a lungul axei X."""
    return cs.extrude(x1-x0).transform([[0, 0, 1, x0], [0, 1, 0, c[1]], [1, 0, 0, c[2]]])


def rod(x0, x1, r, c=SHAFT, r1=None, n=48):
    return cylinder([x0, c[1], c[2]], [x1, c[1], c[2]], r, r if r1 is None else r1, n)


def round_(profile, c=SHAFT, n=96):
    if profile[0][1] == 0 or profile[-1][1] == 0:
        return turned(profile, [0, c[1], c[2]], [1, 0, 0], n)
    t = np.linspace(0, 2*np.pi, n, endpoint=False)         # inel: profilul se închide pe el însuși
    rings = [np.array([(x, c[1]+r*np.cos(q), c[2]+r*np.sin(q)) for x, r in profile]) for q in t]
    s = loft(rings, closed=True)
    return s if s.volume() > 0 else loft(rings[::-1], closed=True)


def polar(r, q):
    return r*np.sin(q), r*np.cos(q)                         # Z, Y


def flat(points, r=1.5):
    return shape(car(np.array(points)), r)


SPOT = {k: car(v) for k, v in {**HOLES, **DOWELS}.items()}
CONTOUR = joined([flat(OUTLINE), *[disc(q, 11.6, 40) for q in SPOT.values()]])
STUD = {k: A(0, AXIS+v[1], v[0]) for k, v in SPOT.items()}  # găurile ca centre (0, y, z)
C = A(0, AXIS+car(STARTER)[1], car(STARTER)[0])            # axa electromotorului


def scallop(cs, r, names=HOLES):
    return cs-joined([disc(SPOT[k], r, 32) for k in names])


def reach(cs, n=360):
    """Raza conturului în jurul axului, pe n direcții."""
    rings = [np.asarray(p) for p in cs.to_polygons()]
    t = np.arange(n)*2*np.pi/n
    out = np.zeros(n)
    for p in rings:
        a, b = p, np.roll(p, -1, 0)
        for k, q in enumerate(t):
            d = np.array([np.sin(q), np.cos(q)])
            e = b-a
            det = d[0]*e[:, 1]-d[1]*e[:, 0]
            with np.errstate(divide='ignore', invalid='ignore'):
                s, u = (a[:, 0]*e[:, 1]-a[:, 1]*e[:, 0])/det, (a[:, 0]*d[1]-a[:, 1]*d[0])/det
            hit = s[(np.abs(det) > 1e-9) & (u >= 0) & (u <= 1) & (s > 0)]
            if len(hit):
                out[k] = max(out[k], hit.max())
    return out


def skin(sections):
    """Volum prin secțiuni (x, raze pe direcții)."""
    rings = []
    for x, r in sections:
        q = np.arange(len(r))*2*np.pi/len(r)
        rings.append(np.c_[np.full(len(r), x), AXIS+r*np.cos(q), r*np.sin(q)])
    s = loft(rings)
    return s if s.volume() > 0 else loft(rings[::-1])


def slab(y0, y1):
    """Fâșie infinită în reperul blocului, între două înălțimi."""
    return across(shape(car(np.array([(-400, y0), (400, y0), (400, y1), (-400, y1)]))), -1400, -1000, SHAFT)
