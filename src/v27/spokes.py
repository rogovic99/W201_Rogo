"""Coroană și spițe în reperul axului V23. Umflături de priză și racorduri."""
import numpy as np
from solid import loft, rounded, cylinder
from wheel import world, B, O, local
from shapes import add



def rim(a):
    i,j=np.indices((720,80))
    theta,phi=i*np.pi/360,j*np.pi/40
    # Priza ovală se îngroașă local la rădăcina fiecărei spițe.
    grip=np.clip((abs(np.cos(theta))-.5)*3,0,1)
    junction=sum(np.exp(-((np.cos(theta)*s-np.cos(t))**2+
                 (np.sin(theta)-np.sin(t))**2)/.022) for s in (-1,1) for t in (.228,-.82))
    inside=np.maximum(0,-np.sin(phi))
    scallop=np.maximum(0,-np.cos(phi))**4*(1.15+1.05*np.cos(40*theta))
    groove=.58*np.exp(-((np.sin(phi)+1)/.025)**2)
    dimple=.46*grip*((j%4==0)&((i+2*((j//4)%2))%4==0))
    radius=190+(14.8+.65*grip+7*inside**3*junction-dimple-groove)*np.sin(phi)
    xyz=np.stack([26+(16.2+grip+1.4*junction-scallop-dimple)*np.cos(phi)+4*inside**2*junction,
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


# Semicontur frontal în milimetri (distanța de la axă, înălțime).
EDGE = [(0,67),(34,66),(74,63),(108,59),(124,57),(128,55),
        (131,48),(134,36),(135,25),(134,20),(129,16),(124,10),
        (118,0),(110,-17),(102,-36),(97,-52),(95,-65),(96,-76),
        (99,-84),(97,-88),(86,-97),(76,-105),(71,-106),
        (59,-101),(45,-96),(28,-93),(0,-92)]


def pad(a):
    # Două curbe simetrice, cu o fâșie întoarsă la îmbinarea cu spițele.
    edge=np.array(EDGE+[(-z,y) for z,y in EDGE[-2:0:-1]],float)
    for _ in range(2):
        delta=np.roll(edge,-1,axis=0)-edge
        edge=np.stack([edge+.22*delta,edge+.78*delta],axis=1).reshape(-1,2)
    rings=[]
    for x,inset in [(-18,10),(-16,6),(-11,3),(-4,1),(14,0),(30,0),(36,.8),
                    (39,2.4),(41,5),(42,8),(42.5,12)]:
        z,y=(edge*[1-inset/130,1-inset/99]).T
        rings.append(np.c_[np.full(len(z),x),y,z])
    # Inele concentrice, cu rost de montaj în spatele discului emblemei.
    # Proiecția radială păstrează ordinea vârfurilor și elimină diagonalele lungi.
    centre=np.array([-4,0])
    direction=rings[-1][:,1:]-centre
    angle=np.unwrap(np.arctan2(direction[:,1],direction[:,0]))
    assert np.all(np.diff(angle)>0)
    unit=np.c_[np.cos(angle),np.sin(angle)]
    for x,r in [(42.5,35),(42.3,34),(41.8,33.6),(36,31.5),(29,29),
                (29,23),(26,23),(-18,23)]:
        rings.append(np.c_[np.full(len(unit),x),centre+r*unit])
    body=loft(rings,closed=True)
    old=a.parts(1213)
    old.pop(0)
    add(a,1213,169,world(body))
    # Normale uniforme pe câmpul neted din jurul emblemei.
    v,n,f,*_=a.data_of(old.pop())
    n[local(v)[:,0]>42.49]=B[:,0]
    old.insert(0,a.primitive(169,v,n,f))


# Distanță transversală, înălțime, adâncime, lățime și grosime.
UPPER=[(46,8,-20,61,29),(87,26,-2,49,32),(111,33,12,43,33),
       (126,35,20,40,31),(135,36,23,39,29),(143,37,24,37,28),
       (152,38,25,36,27),(158,39,25,37,27),(163,40,25,40,28),
       (167,41,25,45,26),(171,43,25,52,22),(176,45,25,58,16)]
LOWER=[(39,-38,-20,59,26),(59,-63,-3,53,29),(75,-83,12,46,30),
       (85,-94,20,42,30),(92,-100,23,39,29),(98,-106,24,37,29),
       (103,-111,25,36,28),(108,-116,25,36,28),(112,-120,25,38,28),
       (116,-124,25,42,26),(120,-128,25,49,22),(125,-134,25,56,16)]


def spoke(rows,side,lower):
    rings=[]
    for z,y,x,h,d in rows:
        u,v=rounded(d,h,min(d*.43,9),12).T
        if lower:
            # La baza pernei, linia de separație urmează diagonala de jos.
            dy,dz=.66*v,.7513*v
        else:
            dy,dz=.9848*v,-.17365*v
        rings.append(np.c_[x+u,y+dy,side*(z+dz)])
    return world(loft(rings))


def update(a):
    pad(a)
    parts=a.parts(1209)
    parts[:]=[parts[0],rim(a)]
    for side in (-1,1):
        for lower,rows in [(False,UPPER),(True,LOWER)]:
            add(a,1209,168,spoke(rows,side,lower))
    add(a,1209,168,world(cylinder((-54,0,0),(-50,0,0),34)-cylinder((-55,0,0),(-49,0,0),16)))
    return {1209:'Spițe superioare oblice și inferioare scurte cu racorduri late',
            1213:'Pernă cu laterale concave și colțuri tăiate pe diagonala spițelor'}
