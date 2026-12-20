"""Profile și repere locale pentru centurile spate, în mm glTF."""
import numpy as np
from solid import loft, rounded, mesh, merge, cylinder, box


def shell(rows):
    """Secțiuni de-a lungul axei Z locale, cu racordări pe ambele fețe."""
    return loft([np.c_[rounded(w,h,r),np.full(24,z)] for z,w,h,r in rows])


def rim(w,h,r,depth):
    return shell([(-depth/2,w-1,h-1,r-.5),(-depth/2+.6,w,h,r),
                  (depth/2-.6,w,h,r),(depth/2,w-1,h-1,r-.5)])


def pose(body,center,across,up):
    x = np.asarray(across,float)
    x /= np.linalg.norm(x)
    z = np.asarray(up,float)
    z -= x*(x@z)
    z /= np.linalg.norm(z)
    return body.transform(np.c_[x,np.cross(z,x),z,center])


def ribbon(path,width=46,depth=1.65):
    """Secțiuni cu margini rotunjite, orientate transversal la traseu."""
    p = np.array(path,float)
    # Subdiviziune locală pentru întoarceri line, păstrând capetele fixate.
    if len(path)>10:
        for _ in range(2):
            lo,hi = p[:-1],p[1:]
            p = np.vstack([p[0],np.stack([.75*lo+.25*hi,.25*lo+.75*hi],axis=1).reshape(-1,3),p[-1]])
    tangent = np.gradient(p,axis=0)
    tangent /= np.linalg.norm(tangent,axis=1)[:,None]
    profile = rounded(width,depth,.43,4)
    rings = []
    for q,t in zip(p,tangent):
        x = np.array([0,0,1.])-t*t[2]
        x /= np.linalg.norm(x)
        rings.append(q+profile[:,:1]*x+profile[:,1:]*np.cross(t,x))
    return loft(rings)


def eye():
    """Limbă metalică ștanțată cu două goluri reale."""
    neck = rim(21,46,5,3).translate([0,-23,0])
    shoulder = rim(60,25,5,3)
    body = (neck+shoulder)-rim(48,9,2,7)
    return body-rim(11,19,2,7).translate([0,-32,0])


def packed(solids):
    return {m:merge(*(mesh(piece,44) for piece in pieces)) for m,pieces in solids.items()}
