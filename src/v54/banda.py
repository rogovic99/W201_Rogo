"""Panoul fără recirculare: mașina proprietarului nu are comutatorul 499, deci banda 441 merge până la capătul din stânga.

Fotografiile unei rame demontate (201 680 05 50) și ale unui 190 D 1992 arată aceeași bandă: loc gol la stânga ventilatorului, restul la fel.
Forma, semnele și cotele vin din comenzile V52 (docs/V52.md).
"""
import numpy as np
from base import module
from dash import oblong, place
from manifold3d import JoinType
from shop import *

V52 = module('comenzi', 'v52', 'comenzi_v52')
MATT, WIDE, HIGH = V52.MATT, V52.WIDE, V52.HIGH
PLUG = 26.                                     # raza în care stă mufa comutatorului


def strip():
    """Banda V52 plus capătul din stânga, aceleași trepte de grosime; cele două se topesc într-o singură placă."""
    groups = V52.strip()
    joint = V52.SWITCH[1]+6
    end = oblong(-WIDE, joint, -HIGH, HIGH, 1.4)
    s = up(end, -3.8, -1.25)+up(end.offset(-.35, JoinType.Round, 2, 24), -1.4, -.9)
    s += V52.skirt(-WIDE-2.2, joint)+V52.clips(-100)
    groups[MATT] = [union([*groups[MATT], place(s, V52.strip_frame())])]
    return groups


def parts():
    return {441: strip()}


def plug():
    """Mijlocul mufei de recirculare, în locul în care a pus-o V52."""
    m = V52.strip_frame()
    return m[:, :3]@np.array([sum(V52.SWITCH)/2+.3, 2., -26.])+m[:, 3]


def patch(atlas):
    """Mufa comutatorului iese din mufele consolei 500; celelalte rămân neatinse."""
    p, = atlas.parts(500)
    v, n, f, c, t = atlas.data_of(p)
    near = np.linalg.norm(v-plug(), axis=1) < PLUG
    gone = near[f].any(1)
    assert gone.any() and (near[f].all(1) == gone).all(), 'mufa nu este o bucată separată'
    f = f[~gone]
    used, f = np.unique(f, return_inverse=True)
    pick = lambda a: None if a is None else a[used]
    atlas.parts(500)[:] = [atlas.primitive(p['material'], v[used], n[used], f.reshape(-1, 3), pick(c), pick(t))]
