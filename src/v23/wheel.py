"""Volan în reperul axului superior. Butucul și steaua rămân din V22."""
import numpy as np
from solid import cylinder, loft, rounded, mesh, merge

# Axă, verticală în planul volanului, transversală.
angle = np.arctan2(.525,.851)
c,s = np.cos(angle),np.sin(angle)
B = np.array([[c,-s,0],[s,c,0],[0,0,1]])
O = B @ [0,994,370]


def local(v):
    return (v-O) @ B


def world(solid):
    return solid.transform(np.c_[B,O].tolist())


def spoke(side, lower):
    # Centrele secțiunilor merg de la butuc spre interiorul coroanei.
    profile = ([(42,-27,-21,58,27),(65,-56,3,53,30),(74,-83,15,41,26),
                (87,-107,21,34,23),(104,-134,24,36,23),(118,-149,25,46,24)]
               if lower else
               [(44,4,-21,66,29),(76,16,3,59,32),(107,22,18,47,29),
                (134,24,22,41,24),(165,23,24,39,23),(189,24,25,49,26)])
    rings = []
    for z,y,x,h,d in profile:
        u,v = rounded(d,h,9,8).T
        rings.append(np.c_[x+u,y+v*(.6 if lower else 1),side*(z+(.8*v if lower else 0*v))])
    return world(loft(rings))


def pad():
    rings = []
    # Bordul inferior urcă în centru, deasupra deschiderii dintre spițe.
    for y,width,rear,front in [(-95,125,5,21),(-91,143,-4,30),(-82,152,-12,35),
                                (-62,155,-17,38),(-38,172,-18,39),(-8,200,-18,39),
                                (19,225,-17,39),(40,228,-15,38),(53,221,-10,35),
                                (60,200,0,29),(63,164,9,22)]:
        edge = rounded(front-rear,width,min(15,(front-rear)*.45),10)
        # Eșantioane intermediare pe laturile drepte pentru bombarea pernei.
        u,v = np.vstack([np.linspace(p,q,16 if j in (19,39) else 1,endpoint=False)
                         for j,(p,q) in enumerate(zip(edge,np.roll(edge,-1,axis=0)))]).T
        rings.append(np.c_[u+(rear+front)/2-5*(2*v/width)**2,
                           y+18*(1-(2*v/width)**2)*np.clip((-y-52)/43,0,1),v])
    return world(loft(rings))


def rim(atlas):
    """Coroană ovală, amprente pe spate și perforații superficiale pe prize."""
    i,j = np.indices((640,64))
    theta,phi = i*np.pi/320,j*np.pi/32
    # Două câmpuri de prindere. Pas alternat la fiecare rând de perforații.
    grip = np.clip((abs(np.cos(theta))-.45)*5,0,1)
    dots = ((i+2*((j//4)%2))%4==0)&(j%4==0)
    depth = .68*grip*dots
    scallop = np.maximum(0,-np.cos(phi))**4*(1.1+.95*np.cos(40*theta))
    radius = 190+(15.7+.35*grip-depth)*np.sin(phi)
    xyz = np.stack([26+(16.1+.5*grip-depth-scallop)*np.cos(phi),
                    radius*np.sin(theta),radius*np.cos(theta)],axis=2)
    v = xyz.reshape(-1,3)@B.T+O
    a = np.arange(len(v)).reshape(i.shape)
    b,d = np.roll(a,-1,0),np.roll(a,-1,1)
    c = np.roll(b,-1,1)
    f = np.stack([a,b,c,a,c,d],axis=2).reshape(-1,3)
    p,q,r = v[f].transpose(1,0,2)
    normals = np.cross(q-p,r-p)
    if np.sum(p*normals)<0:
        f = f[:,::-1]
        normals *= -1
    n = np.zeros_like(v)
    for col in f.T:
        np.add.at(n,col,normals)
    n /= np.linalg.norm(n,axis=1)[:,None]
    shade = 1-.73*depth.ravel()
    return atlas.primitive(168,v,n,f,np.c_[shade,shade,shade,np.ones(len(v))])




def update(atlas):
    parts = atlas.parts(1209)
    v,n,f,_,_ = atlas.data_of(parts[0])
    # Componente conexe după sudarea duplicatelor muchiilor dure.
    w,ix = np.unique(v.round(2),axis=0,return_inverse=True)
    links = ix.ravel()[f]
    root = np.arange(len(w))
    while True:
        prev = root.copy()
        np.minimum.at(root,links,root[links].min(1)[:,None])
        root = root[root]
        if np.array_equal(prev,root):
            break
    radii = np.linalg.norm(local(w)[:,1:],axis=1)
    keep = [k for k in set(root) if radii[root==k].max()<70]
    assert len(keep)==1
    parts[0] = atlas.keep(parts[0],np.isin(root[links[:,0]],keep))
    parts.append(rim(atlas))
    arms = [mesh(spoke(side,lower),55) for lower in (True,False) for side in (-1,1)]
    collar = cylinder((-54,0,0),(-50,0,0),34)-cylinder((-55,0,0),(-49,0,0),16)
    parts.append(atlas.primitive(168,*merge(*arms,mesh(world(collar)))))
    atlas.parts(1213)[0] = atlas.primitive(169,*mesh(pad(),52))
    # Nervura circulară de sprijin pentru emblemă și locașul ei.
    boss = cylinder((33,-4,0),(39.2,-4,0),25,23,n=80)
    atlas.parts(1213).append(atlas.primitive(169,*mesh(world(boss))))
    return {1209:'Coroană cu relief, prize punctate, patru spițe și racorduri evazate',
            1213:'Pernă de claxon cu umeri lați, bază arcuită și muchii rotunjite'}
