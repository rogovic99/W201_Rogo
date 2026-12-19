"""Coroană și spițe în reperul axului V23. Umflături de priză și racorduri."""
import numpy as np
from solid import loft, rounded, cylinder
from wheel import world, B, O
from shapes import add


def rim(a):
    i,j=np.indices((720,80))
    theta,phi=i*np.pi/360,j*np.pi/40
    # Priza ovală se îngroașă local la rădăcina fiecărei spițe.
    grip=np.clip((abs(np.cos(theta))-.5)*3,0,1)
    junction=sum(np.exp(-((np.cos(theta)*s-np.cos(t))**2+
                 (np.sin(theta)-np.sin(t))**2)/.022) for s in (-1,1) for t in (.13,-.91))
    inside=np.maximum(0,-np.sin(phi))
    scallop=np.maximum(0,-np.cos(phi))**4*(1.15+1.05*np.cos(40*theta))
    groove=.58*np.exp(-((np.sin(phi)+1)/.025)**2)
    dimple=.46*grip*((j%4==0)&((i+2*((j//4)%2))%4==0))
    radius=190+(14.8+.65*grip+4*inside**3*junction-dimple-groove)*np.sin(phi)
    xyz=np.stack([26+(16.2+grip+1.4*junction-scallop-dimple)*np.cos(phi),
                  radius*np.sin(theta),radius*np.cos(theta)],axis=2)
    v=xyz.reshape(-1,3)@B.T+O
    p=np.arange(len(v)).reshape(i.shape)
    q,r=np.roll(p,-1,0),np.roll(p,-1,1)
    t=np.roll(q,-1,1)
    f=np.stack([p,q,t,p,t,r],axis=2).reshape(-1,3)
    u,w,k=v[f].transpose(1,0,2)
    normals=np.cross(w-u,k-u)
    if np.sum(u*normals)<0:
        f=f[:,::-1]
        normals*=-1
    n=np.zeros_like(v)
    for col in f.T:
        np.add.at(n,col,normals)
    n/=np.linalg.norm(n,axis=1)[:,None]
    shade=1-.74*dimple.ravel()-.6*groove.ravel()
    return a.primitive(168,v,n,f,np.c_[shade,shade,shade,np.ones(len(v))])


def update(a):
    parts=a.parts(1209)
    parts[:]=[parts[0],rim(a)]
    for side in (-1,1):
        for lower in (False,True):
            rows=([(47,-46,-22,58,25),(60,-66,-2,54,30),(72,-86,12,48,30),
                   (80,-99,18,42,28),(91,-113,23,37,25),(105,-131,25,36,25),
                   (111,-140,25,40,26),(117,-147,25,49,26)] if lower else
                  [(44,6,-21,68,31),(80,16,2,53,32),(103,23,15,44,31),
                   (120,25,19,37,28),(136,26,22,34,26),(154,26,24,33,25),
                   (167,26,24,37,26),(178,26,25,46,26),(186,26,25,52,25)])
            rings=[]
            for z,y,x,h,d in rows:
                u,v=rounded(d,h,min(d*.46,11),12).T
                rings.append(np.c_[x+u,y+v*(.62 if lower else 1),side*(z+(.79*v if lower else 0*v))])
            add(a,1209,168,world(loft(rings)))
    add(a,1209,168,world(cylinder((-54,0,0),(-50,0,0),34)-cylinder((-55,0,0),(-49,0,0),16)))
    return {1209:'Coroană ovală cu amprente, canal interior și racorduri evazate'}
