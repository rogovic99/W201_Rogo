"""Mânerele comenzilor rotative, rola de aer, manșon și rama instrumentelor."""
import numpy as np
from solid import sweep, cylinder, rounded, loft
from shapes import add, panel


def controls(a):
    for i,centers in [(439,[-75,75]),(440,[0])]:
        # Rămân corpurile cilindrice cu striațiile lor, înlocuim reperele oblice.
        a.parts(i).pop(1)
        for z in centers:
            vertical = bool(z)
            h,w = (33,11) if vertical else (11,33)
            add(a,i,30,panel(-596,711,z,9,h,w,4))
            add(a,i,38 if vertical else 46,
                panel(-587.5,719 if vertical else 711,z if vertical else 8,1,
                      12 if vertical else 2,2 if vertical else 12,.8))
            ribs = []
            for t in range(-12,1,2):
                ribs.append(panel(-587.5,711+t if vertical else 711,z if vertical else t,
                                  .9,.65 if vertical else 6,6 if vertical else .65,.25))
            add(a,i,215,*ribs)
    # Mutăm scala 0–3 de pe marginea de jos la glisor, păstrând grafica originală.
    p = a.parts(438)[1]
    v,n,f,c,t = a.data_of(p)
    t[:,1] = np.minimum(t[:,1],.052)
    a.parts(438)[1] = a.primitive(65,v,n,f,c,t)
    add(a,438,30,panel(-619,672,0,4,9,221,2))
    digits = []
    for z,segments in zip([60,20,-20,-60],['abcdef','bc','abged','abgcd']):
        for key,(dy,dz,h,w) in zip('abcdefg',[(2,0,.5,2.7),(1,-1.3,2,.5),(-1,-1.3,2,.5),
                                             (-2,0,.5,2.7),(-1,1.3,2,.5),(1,1.3,2,.5),(0,0,.5,2.7)]):
            if key in segments:
                digits.append(panel(-616,743+dy,z+dz,1,h,w,.2))
    add(a,441,216,*digits)
    # Cursor cu nervuri și repere în trepte.
    add(a,441,215,*(panel(-603.5,y,30,1.3,1,16,.4) for y in range(745,757,2)))
    add(a,441,216,*(panel(-616.4,750,83+3*j,1.8,2+1.4*j,1.5,.4) for j in range(5)))
    # Trei muchii ale simbolului roșu de avarie.
    a.parts(494)[:] = a.parts(494)[:1]
    triangle = [(-494,565,39),(-479,565,30),(-479,565,48)]
    add(a,494,46,*(cylinder(p,q,.82,n=12) for p,q in zip(triangle,triangle[1:]+triangle[:1])))
    # Mufa comenzii urmărește butonul relocat în placă.
    p = a.parts(500)[0]
    v = a.data_of(p)[0]
    R = np.array([[0,-1,0],[1,0,0],[0,0,1]])
    a.parts(500)[0] = a.move(p,R,np.array([-486,547,39])-R@[-651,805,0],v[:,1]>780)
    return {438:'Panou mat cu margine inferioară, scală mutată la glisor',439:'Mânere verticale striate cu indice roșu',440:'Manetă transversală cu reper deschis',
            500:'Mufa avariilor sub placa tunelului, celelalte mufe păstrate'}


def vents(a):
    # Rama comună și cursorul moletat din spațiul dintre cele două duze.
    add(a,493,30,panel(-643,808,0,14,62,43,4))
    add(a,493,29,panel(-630,808,0,3,51,17,3))
    add(a,493,215,cylinder((-636,808,-6),(-636,808,6),13))
    add(a,493,46,panel(-624,809,0,2,1.5,9,.6))
    add(a,493,30,*(cylinder((-636+13*np.cos(t),808+13*np.sin(t),-6),
                            (-636+13*np.cos(t),808+13*np.sin(t),6),.58,n=10)
                     for t in np.linspace(-1.05,1.05,15)))
    for i in (493,211):
        for side in (-1,1):
            z = side*(99 if i==493 else 662)
            y = 808+(18 if side==1 and i==211 else 0)
            add(a,i,30,panel(-645,y,z,16,6,24,2))
            add(a,i,215,*(panel(-630,y,z+dz,1.6,4,.9,.35) for dz in range(-8,9,2)))
    # Profilul rotunjit sub torpedou, rost inferior și striațiile mânerului.
    add(a,203,43,panel(-644,768,-434,22,18,555,7),panel(-644,768,0,22,18,310,7))
    add(a,203,45,*(panel(-622,y,-213,1.4,.8,53,.35) for y in (816,818,820)))
    add(a,203,30,panel(-630,760,-432,5,2,539,.8))
    # Cozoroc interior urmărit de buza neagră de umbrire a instrumentelor.
    path = []
    for z in np.linspace(145,595,57):
        h = 919+16*(1-((z-370)/225)**2)
        path.append([-653,h,z])
    add(a,185,30,sweep(path,rounded(14,7,3),up=(1,0,0)))
    add(a,185,29,loft([np.c_[x+u,y+v,np.full(len(u),z)]
                       for x,y,z in path for u,v in [rounded(28,6,2).T]]))
    return {185:'Buză arcuită de umbrire deasupra instrumentelor'}


def seams(a,rings):
    # Duble cusături pe cele două muchii spre frâna de mână.
    stitches = []
    for index in (0,-1):
        path = np.array([r[index] for r in rings[1:]])
        for p,q in zip(path,path[1:]):
            length = np.linalg.norm(q-p)
            for t in np.arange(0,length-1,4):
                stitches.append(cylinder(p+(q-p)*t/length,p+(q-p)*min(1,(t+2.6)/length),.52,n=8))
    add(a,481,218,*stitches)
