"""Consola superioară, tava și comenzile plăcii schimbătorului."""
import numpy as np
from solid import cylinder, loft, mesh, rounded, circle, sweep
from shapes import panel, add
import details
import wood


def slab(x,z,length,width,y,h,r):
    return panel(y,z,x,h,width,length,r).transform([[0,0,1,0],[1,0,0,0],[0,1,0,0]])


def move(a,i,offset,rotation=np.eye(3)):
    a.parts(i)[:] = [a.move(p,rotation,offset) for p in a.parts(i)]


def trim(a):
    # Deschideri pentru rama burdufului, taste și joystick.
    plate = slab(-416,0,192,196,557,5,8)
    plate -= slab(-404,0,128,124,551,20,10)
    for side in (-1,1):
        for x in (-437,-389):
            plate -= slab(x,side*80,42,23,551,20,3)
    plate -= slab(-486,39,30,27,551,20,3)
    plate -= slab(-486,-40,26,26,551,20,3)
    plate -= slab(-345,-76,33,30,551,20,4)
    v,n,f = mesh(plate,24)
    uv = np.c_[.5-v[:,2]/200,(v[:,0]+514)/196]
    a.parts(481).append(a.primitive(wood.install(a),v,n,f,uv=uv))
    # Comanda oglinzii este integrată pe panou, fără atribuire EPC nouă.
    add(a,481,30,slab(-345,-76,35,32,557,7,4),
        cylinder((-345,563,-76),(-345,570,-76),12,8),
        cylinder((-345,569,-76),(-345,585,-76),5,6),
        slab(-345,-76,14,14,581,7,3))
    add(a,481,216,slab(-349,-76,3,7,587.8,.6,1))
    # Aceleași patru taste din V22, două pe fiecare parte.
    parts = a.parts(497)
    for k in range(1,len(parts)):
        p = parts[k]
        v,n,f,c,t = a.data_of(p)
        key = np.argmin(abs(v[:,2,None]-[-45,-15,15,45]),axis=1)
        assert np.all(np.ptp(key[f],axis=1)==0)
        v[:,0] += np.array([-7,41,41,-7])[key]
        v[:,2] += np.array([-35,-65,65,35])[key]
        v[:,1] += 3
        parts[k] = a.primitive(p['material'],v,n,f,c,t)
    parts.pop(0)
    add(a,497,30,*(slab(x,z,45,26,557,8,3) for x in (-437,-389) for z in (-80,80)))
    # Suprafața avariilor se întoarce din plan vertical în plan orizontal.
    R = np.array([[0,-1,0],[1,0,0],[0,0,1]])
    move(a,494,np.array([-486,565,39])-R@[-628,812,0],R)
    move(a,979,[109,1,55])
    add(a,481,30,slab(-486,39,32,29,557,6,3),slab(-486,-40,28,28,557,6,3))


def shifter(a):
    # Profil conic cu cute oblice, fără treptele concentrice ale vechiului burduf.
    rings = []
    for y,x,l,w,r in [(558,-404,119,112,11),(565,-404,117,110,12),(569,-404,109,102,12),
                      (575,-404,98,93,15),(585,-405,85,79,18),(604,-405,68,64,21),
                      (623,-404,55,51,21),(640,-401,45,43,19),(650,-399,37,35,16),
                      (654,-398,35,34,16)]:
        u,v = rounded(l,w,r,12).T
        angle = np.arctan2(v,u)
        fold = np.sin(np.pi*np.clip((y-565)/89,0,1))*(.08*np.sin(5*angle+.04*y)+.045*np.sin(9*angle))
        rings.append(np.c_[x+u*(1+fold),np.full(len(u),y),v*(1+fold)])
    add(a,481,68,loft(rings))
    details.seams(a,rings)
    add(a,481,30,slab(-404,0,132,129,557,10,11)-slab(-404,0,117,110,550,25,10))
    add(a,481,215,slab(-404,0,130,127,566,2,11)-slab(-404,0,126,123,562,10,10))
    # Păstrăm punctul de la suportul 1041. Traseul ascuns este o aproximație.
    a.parts(1043).clear()
    add(a,1043,3,sweep([(-566,458,0),(-554,481,0),(-530,495,0),(-443,516,0),
                        (-419,533,0),(-411,555,0),(-404,607,0)],circle(8)))
    add(a,1043,4,cylinder((-404,605,0),(-394,664,0),9))
    move(a,1044,[110,-44,0])


def update(a):
    # Păstrăm carcasa tunelului. Profilăm lateralele de la tavă până la planșă.
    a.parts(481)[:] = a.parts(481)[:1]
    # Secțiuni orizontale continue. Se păstrează înălțimile radioului și scrumierei.
    a.parts(480).clear()
    wall = []
    for y,front,rear,width,r in [(550,-621,-715,223,12),(555,-617,-723,235,14),
                                 (568,-617,-736,252,16),(608,-619,-740,269,17),
                                 (659,-621,-740,272,17),(704,-622,-740,272,17),
                                 (746,-624,-740,272,17),(762,-625,-731,270,16),
                                 (770,-633,-715,255,12)]:
        u,v = rounded(front-rear,width,r,10).T
        wall.append(np.c_[(front+rear)/2+u,np.full(len(u),y),v])
    # Gol posterior pentru mufe și corpul de încălzire.
    shell = loft(wall)-panel(-760,658,0,124,191,225,12)
    for y,z,h,w in [(702,0,70,230),(637,0,49,179),(583,0,43,188),
                    (637,-113,41,28),(637,113,41,28)]:
        shell -= panel(-630,y,z,45,h,w,3)
    add(a,480,43,shell)
    # Reazeme pentru capacele 492, în pozițiile măsurate din V22.
    for sign in (-1,1):
        socket = panel(-688,585,sign*130,56,48,15,5)
        add(a,480,43,socket)
    add(a,480,43,*(loft([np.c_[x+u,np.full(len(u),y),side*z+v]
                         for y,x,z,d,w in [(548,-645,106,65,16),(562,-637,108,81,18),
                                           (607,-654,120,88,17),(665,-660,127,91,16),
                                           (731,-661,131,99,15),(765,-660,134,103,15)]
                         for u,v in [rounded(d,w,6).T]]) for side in (-1,1)))
    add(a,480,30,panel(-626,750,0,10,19,208,3))
    # Cifrele noi înlocuiesc reperele vechi de sub cursor.
    a.parts(441).pop(2)
    move(a,441,[0,70,0])
    # Tavă deschisă între scrumieră și placă, cu o bordură ridicată.
    # Fund continuu între panta tunelului și tava mânerului.
    add(a,481,35,loft([np.c_[np.full(len(u),x),y+u,v]
                       for x,y,h in [(-319,553,11),(-280,553,11),(-235,542,33),(-195,537,43)]
                       for u,v in [rounded(h,154,5).T]]))
    a.parts(484).clear()
    carpet = slab(-257,0,113,143,558,3,5)
    v,n,f = mesh(carpet)
    uv = np.c_[.025+v[:,2]/23000,.02+(v[:,0]+257)/23000]
    a.parts(484).append(a.primitive(69,v,n,f,uv=uv))
    a.parts(483).clear()
    add(a,483,47,slab(-563,0,99,191,557,5,7))
    add(a,483,215,*(slab(-563,z,87,1.6,561,1.7,.7) for z in range(-87,88,5)))
    add(a,481,35,slab(-257,0,125,155,553,13,9)-slab(-257,0,116,146,550,25,6))
    add(a,481,35,*(loft([np.c_[np.full(len(u),x),y+u,side*z+v]
                    for x,y,z,h in [(-634,566,111,63),(-609,574,110,65),(-567,565,107,39),
                                    (-508,561,105,24),(-483,556,104,17),(-330,554,100,14)]
                    for u,v in [rounded(h,11,4).T]]) for side in (-1,1)))
    # Bordură rabătută peste canturile laterale ale plăcii.
    for side in (-1,1):
        add(a,481,35,slab(-417,side*98,198,7,549,12,3))
    trim(a)
    shifter(a)
    return {480:'Montanți profilați și canal superior pentru ventilator',
            481:'Tavă deschisă, placă de lemn, comandă oglindă și burduf conic',
            483:'Covoraș sub scrumieră',484:'Căptușeală în tava de sub mânerul frânei',
            441:'Glisor deasupra celor trei comenzi rotative',
            494:'Avarii în fața burdufului',497:'Două perechi de comutatoare laterale',
            979:'Fader lângă comanda avariilor',1043:'Pârghie aliniată cu burduful și suportul',
            1044:'Nucă de schimbător deasupra gulerului burdufului'}
