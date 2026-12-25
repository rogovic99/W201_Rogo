"""Bandoul ușii din spate se oprește la rostul ușii; între rost și pasaj stă o bucată fixă, cu capătul baghetei cromate (item 19 din GRESELI.md).

În model bandoul ușii (143, 144) trecea cu circa 50 mm peste aripă. În fotografiile de profil ale unui 190 D din 1992 (Anglia Car Auctions,
vederile 0004 și 0015) rostul coboară până la prag, iar bucata dintre el și pasaj are circa 65 mm la nivelul liniei cromate.
Bagheta de pe bucata fixă vine din fotografia proprietarului, descrisă în V42.
"""
import numpy as np
from kit import *
from forms import mesh
from manifold3d import CrossSection
from vecini import solid

GAP = 4.5
EDGE = np.array([(858, 560), (856, 543), (845, 500), (834, 450), (826, 400), (820, 350), (817, 300)], float)     # rostul, dinspre ușă


def side(s, x0, d):
    """Partea din spate a rostului (d > 0: mutat spre spate cu d)."""
    # contur în sens trigonometric
    pts = [(x0, 560), *[(x+d, y) for x, y in EDGE], (x0, 300)]
    return s ^ CrossSection([pts[::-1] if x0 < 500 else pts]).extrude(300).translate([0, 0, 700])


def patch(atlas):
    for door, wing, flip_ in ((144, 140, 1), (143, 139, -1)):
        m = np.diag([1., 1., flip_]).tolist()
        m = [r+[0.] for r in m]
        parts, small = atlas.parts(door), atlas.parts(wing)
        bodies = [solid(atlas, p).transform(m) for p in parts]
        pieces = []
        for p in small:
            for q in solid(atlas, p).transform(m).decompose():
                if q.bounding_box()[3] < 1000:
                    pieces.append(q)
        assert len(pieces) == 1 and len(bodies) == 3, (len(pieces), len(bodies))
        panel = min(bodies, key=lambda q: q.bounding_box()[1])
        fixed = side(panel+panel.translate([3, 0, 0])+panel.translate([7, 0, 0]), 1000, GAP)+pieces[0]
        for q, p in enumerate(list(parts)):
            s = side(bodies[q], 0, 0 if bodies[q] is panel else -3)
            parts[q] = atlas.primitive(p['material'], *mesh(s.transform(m), 34))
        for q, p in enumerate(list(small)):                  # bucata veche iese din corpul ei, cea nouă o înlocuiește
            s = solid(atlas, p).transform(m)
            if any(k.bounding_box()[3] < 1000 for k in s.decompose()):
                rest = [k for k in s.decompose() if k.bounding_box()[3] >= 1000]
                small[q] = atlas.primitive(p['material'], *mesh(union([*rest, fixed]).transform(m), 34))
        for b, p in zip(bodies, parts):
            if b is not panel:
                s = side(b.translate([14, 0, 0]), 1000, GAP+3)
                small.append(atlas.primitive(p['material'], *mesh(s.transform(m), 34)))


def parts():
    return {}
