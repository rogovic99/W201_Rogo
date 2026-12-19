"""Comenzi în jurul coloanei, în mm. Secțiuni estimate după fotografiile din docs/V25.md."""
import numpy as np
from manifold3d import Mesh, Manifold
from solid import circle, loft, cylinder, rounded, hull
from shapes import add, panel
from wheel import world


def turn(profile, y=0, z=0):
    """Profil închis (axă, rază), strunjit în jurul axei X."""
    return loft([np.c_[np.full(96,x),circle(r,96)+[y,z]] for x,r in profile], closed=True)


def cushion(rings):
    """Închide marginile arcuite între puncte simetrice, fără evantai peste concavitate."""
    m,k,_=np.shape(rings)
    v=np.vstack(rings)
    f=[]
    for i in range(m-1):
        for j in range(k):
            a,b=i*k+j,i*k+(j+1)%k
            f.extend([(a,b,a+k),(b,b+k,a+k)])
    # Extremitățile celor două laturi subdivizate au aceleași cote transversale.
    pivot=12
    for j in range(pivot,pivot+k//2-1):
        a,b=j%k,(j+1)%k
        c,d=(2*pivot-j-1)%k,(2*pivot-j-2)%k
        assert np.allclose(v[a,2],v[c,2])
        for tri in [(b,a,c),(d,b,c)]:
            if len(set(tri))==3:
                f.extend([tri,tuple((m-1)*k+t for t in reversed(tri))])
    f=np.array(f)
    a,b,c=v[f].transpose(1,0,2)
    if np.sum(a*np.cross(b,c))<0:
        f=f[:,::-1]
    result=Manifold(Mesh(v.astype('f4'),f.astype('u4')))
    assert result.status().name=='NoError'
    return result


def horn(a):
    # Umeri curbați între spițele de sus, talie concavă, bază ridicată la mijloc.
    sections = [(-106,140,8,18),(-104,149,2,25),(-100,152,-6,32),(-95,150,-11,35),
                (-86,149,-15,37),(-74,146,-17,38),(-64,145,-18,39),(-50,149,-18,39),
                (-33,161,-18,39),(-14,181,-18,39),(3,206,-17,42),(14,232,-16,44),
                (20,247,-15,45),(31,252,-14,45),(43,253,-13,42),(50,250,-10,40),
                (55,242,-6,31),(58,227,1,25),(59,209,9,19)]
    rings=[]
    for y,w,back,front in sections:
        edge=rounded(front-back,w,min(13,(front-back)*.44),12)
        u,v=np.vstack([np.linspace(p,q,36 if j in (23,47) else 1,endpoint=False)
                       for j,(p,q) in enumerate(zip(edge,np.roll(edge,-1,axis=0)))]).T
        arch=1-(2*v/w)**2
        rings.append(np.c_[u+(back+front)/2-5*(1-arch),
                           y+arch*(26*np.clip((-y-55)/51,0,1)+6*np.clip(y/60,0,1)),v])
    pad=cushion(rings)
    recess=cylinder((29,-4,0),(48,-4,0),29,36,n=128)
    a.parts(1213).clear()
    add(a,1213,169,world(pad-recess))
    for y in (-35,35):
        for z in (-35,35):
            foot=cylinder((-38,y,z),(-9,y,z),6.5,9)-cylinder((-39,y,z),(-14,y,z),3.7)
            add(a,1213,169,world(foot))
    add(a,1213,218,world(turn([(29,26),(29,30),(32,31.2),(35,32.7),(38,34.4),
                               (38.3,34),(36.2,31),(34,29.3),(33,26)],-4)))
    a.parts(1214).clear()
    add(a,1214,171,world(cylinder((28,-4,0),(34,-4,0),28,27,n=128)))
    rim=turn([(32,25.9),(32,28),(34.5,27.8),(35.2,27.3),(35.4,26.8),
              (35,26.2),(34.2,25.9)],-4)
    blades=[]
    for t in np.arange(3)*2*np.pi/3:
        def point(x,r,d):
            return [x,-4+r*np.cos(t)-d*np.sin(t),r*np.sin(t)+d*np.cos(t)]
        blades.append(hull([point(33.8,-1.7,-3.3),point(33.8,-1.7,3.3),
                            point(33.8,27,-.55),point(33.8,27,.55),
                            point(37.8,0,0),point(35.3,27,0)]))
    add(a,1214,170,world(rim),*(world(b) for b in blades))


def ignition(a):
    a.parts(1218).clear()
    def ring(profile):
        return turn(profile,745,250)
    add(a,1218,30,ring([(-657,14),(-657,17),(-640,17),(-637,19),(-636,23),
                        (-634,23.5),(-633,22.7),(-632,19),(-628,18.3),
                        (-627,17.4),(-627,14.4),(-628,13.8)]))
    add(a,1218,170,ring([(-633,12),(-633,14),(-627,14.2),(-626.5,13.6),
                         (-626.5,12.5),(-627,12)]))
    slot=panel(-636,745,250,13,16,3.3,.5)
    core=cylinder((-654,745,250),(-626.9,745,250),12.4,n=96)
    add(a,1218,3,core-slot)
    add(a,1218,172,panel(-636,745,250,6,16,3.3,.5))
    add(a,1218,3,*(panel(-632,745+dy,250+dz,3.6,1.3,1.2,.25)
                   for dy,dz in [(-5,1.2),(-2,-1.2),(1,1.2),(5,-1.2)]))


def stalk(a):
    # Păstrăm flanșa și punctul de plecare al tijei originale.
    p=a.parts(1215)[0]
    v,n,f,*_=a.data_of(p)
    a.parts(1215)[:]=[a.keep(p,(v[f,2].max(1)<411))]
    o=np.array([-571.,782.,520.])
    # Secțiune locală cu X spre șofer, Z în lungul mânerului.
    def place(s):
        return s.rotate([0,0,26]).translate(o.tolist())
    def profile(rows):
        return place(loft([np.c_[circle(r,64),np.full(64,z)] for z,r in rows]))
    add(a,1215,4,cylinder((-596,801,401),o,4.2,4.7),
        profile([(-14,4.7),(-12,6),(-3,7.2),(-2,8.5),(0,9),(1,9)]),
        profile([(0,8.5),(.7,9.3),(10,10.4),(11,10.2)]),
        profile([(11.6,10.2),(12,10.7),(16,11.3),(34,12),(50,12.1),(51,11.7)]),
        profile([(51.5,11.7),(52,12),(57,11.8),(59,11),(60.5,9.5),(61,7)]))
    add(a,1215,215,profile([(10.8,9.8),(11.8,9.8)]),profile([(50.7,11),(52,11)]))
    # Pictograme pe suprafața conică. Unghiul urmărește curbura mânerului.
    ink=[]
    def line(path,r=.29):
        def xyz(z,y):
            radius=np.interp(z,[0,10,12,16,34,50,52,57,59],[9.3,10.4,10.7,11.3,12,12.1,12,11.8,11])
            return [radius*np.cos(y/radius),radius*np.sin(y/radius),z]
        pts=[xyz(*path[0])]
        for start,end in zip(path,path[1:]):
            count=int(np.ceil(np.linalg.norm(np.subtract(start,end))/.85))
            pts.extend(xyz(*p) for p in np.linspace(start,end,count+1)[1:])
        ink.extend(place(cylinder(p,q,r,n=10)) for p,q in zip(pts,pts[1:]))
    for z in [21,36]:
        line([(z-5,2),(z-3,3),(z,3.4),(z+3,3),(z+5,2),(z+2,-3),(z-2,-3),(z-5,2)])
        line([(z,-4),(z+2.7,1.8)])
    for sign in (-1,1):
        for j in range(3):
            line([(36+sign*(.5+j),4.4+j*.65),(36+sign*(1+j),4.8+j*.65)],.33)
        line([(54,sign*1.1),(54,sign*5),(53,sign*5),(55.5,sign*8),
              (58,sign*5),(57,sign*5),(57,sign*1.1),(54,sign*1.1)])
    line([(49,-1.5),(46,-1.5),(46,-3),(42,0),(46,3),(46,1.5),(49,1.5),(49,-1.5)])
    line([(15,0),(13,1),(13,-1),(15,0)])
    for j in range(4):
        for k in range(max(j,1)):
            y=(j-1)*5+k*1.3
            line([(5,y),(8.2,y)])
    add(a,1215,216,*ink)


def update(a):
    horn(a)
    ignition(a)
    stalk(a)
    return {1213:'Pernă cu profil arcuit și locaș conic',1214:'Stea cu trei muchii ridicate pe fond negru',
            1215:'Manetă cu inele, capac și simboluri pe suprafață',1218:'Ramă profilată, cilindru și fantă adâncită'}
