"""Rostul dintre panoul de aripă și bara W201 facelift. Cote estimate în mm."""
import numpy as np


def joint(y):
    # Fotografii laterale 0004 și 0008. Capătul superior rămâne sub bordura 1110.
    return 1974 + .35*(np.minimum(y, 533)-533)


def fit_corner(points):
    """Prelungește numai capetele barei spre roată. Păstrează traversa și spatele."""
    x,y,z = points.T*1000
    side = np.abs(z)
    weight = np.clip((2110-x)/112,0,1)*np.clip((side-595)/72,0,1)
    # Ridicăm returul ascuns sub colț spre linia de jos a panoului.
    h = y + weight*np.interp(y,[268,290,304,324,378],[21,10,5,2,0])
    # Returul central nu trebuie să atârne sub muchia vizibilă în profil.
    h += (1-weight)*np.interp(y,[268,290,304,324,378],[33,22,17,10,0])
    old = np.interp(y,[268,290,304,324,378,393,431,460,480,500,520,532],
                    [1974,1976,1975,1973,1972,1971,1970,1971,1973,1975,1976,1978])
    dx = (joint(h)+2.5-old)*weight
    # Urmărim bombarea aripii spre roată, fără a lărgi centrul barei.
    dz = weight*np.interp(y,[268,290,304,324,378,393,430,480,520,532],
                          [24,45,36,29,18,14,11,7,3,0])
    return np.column_stack((x+dx,h,z+np.sign(z)*dz))/1000


def reshape(vertices, normals):
    # Normale transportate prin inversa transpusă a derivatei deformării.
    v = vertices.astype(float)
    eps = 1e-6
    jt = np.stack([(fit_corner(v+d)-fit_corner(v-d))/(2*eps)
                   for d in np.eye(3)*eps], axis=1)
    assert np.linalg.det(jt).min() > 0
    n = np.linalg.solve(jt, normals[...,None])[...,0]
    return fit_corner(v), n/np.linalg.norm(n,axis=1)[:,None]
