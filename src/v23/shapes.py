"""Profile pentru elementele de habitaclu. Coordonate glTF în mm."""
import numpy as np
from solid import loft, rounded, mesh, merge


def panel(x, y, z, depth, height, width, radius=3):
    """Panou cu racord de contur și muchii îndulcite, extrudat pe X."""
    bevel = min(radius*.6, depth*.38)
    rings = []
    for dx, inset in ((0,bevel),(.3*bevel,.25*bevel),(bevel,0),
                      (depth-bevel,0),(depth-.3*bevel,.25*bevel),(depth,bevel)):
        yz = rounded(height-2*inset,width-2*inset,radius-inset)
        rings.append(np.c_[np.full(len(yz),x+dx),yz+[y,z]])
    return loft(rings)


def add(atlas, i, mat, *solids):
    atlas.parts(i).append(atlas.primitive(mat,*merge(*(mesh(s,52) for s in solids))))
