"""Planșă continuă. Profilul superior eșantionat din fotografia frontală, în mm."""
import numpy as np
from solid import loft, rounded, cylinder, mesh, shade
from shapes import panel, add
from console import slab

# Z transversal, înălțime la buza dinspre scaune.
RIDGE = [(-720,850),(-711,858),(-695,862),(-590,863),(-400,864),(-200,865),
         (-155,866),(-123,872),(-55,885),(15,899),(88,914),(148,927),
         (192,937),(230,944),(277,950),(325,954),(370,955),(420,953),
         (480,947),(539,934),(592,917),(650,894),(695,874),(713,866),(720,855)]


def roof():
    rings = []
    for z,h in RIDGE:
        rise = h-865
        end = max(0,abs(z)-695)*.45
        x = -621+max(0,rise)*.11-end
        xy = [(-966+end,847),(-966+end,858),(-957+end,864),(-913,869),(-874,871),
              (-840,872+.12*rise),(-803,872+.33*rise),(-760,870+.62*rise),
              (-715,868+.85*rise),(-675,h+2),(-644,h+1),(x-7,h),(x-2,h-2),(x,h-5),
              (x,h-10),(x-3,h-14),(x-9,h-16),(-654,h-16),(-718,851+.82*rise),
              (-805,852+.32*rise),(-879,851),(-942+end,845)]
        rings.append([[u,v,z] for u,v in xy])
    return loft(rings)


def front(a):
    keep = a.parts(203)[5:11]+[a.parts(203)[12]]
    a.parts(203)[:] = keep
    add(a,203,43,roof())
    # Fața trapezoidală este continuă de la duza exterioară până la torpedou.
    rings = []
    for z,h in RIDGE:
        top = h-12
        xy = [(-704,760),(-704,top-5),(-637,top),(-634,top-2),(-634,771),(-638,760)]
        rings.append([[x,y,z] for x,y in xy])
    mask = loft(rings)
    for y,z,h,w,r in [(856,370,158,459,30),(808,0,62,310,4),
                      (808,-655,64,108,5),(808,655,64,108,5),
                      (810,-379,66,417,5),(867,119,21,42,3)]:
        mask -= panel(-728,y,z,140,h,w,r)
    add(a,203,44,mask)
    # Rebord interior la instrumente.
    # La extremități carcasa coboară împreună cu panta cozorocului.
    for k,p in enumerate(a.parts(185)):
        v,n,f,c,t = a.data_of(p)
        x,y,z = v.T
        over = np.maximum(0,(abs(z-370)-138)/91)
        y -= np.clip((y-873)/42,0,1)*over**2*20
        a.parts(185)[k] = a.primitive(p['material'],v,n,f,c,t)
    add(a,203,29,panel(-675,835,370,20,120,463,24)-panel(-684,845,370,40,125,443,21))
    # Reazemul inferior închide spațiul dintre cadrane și baghetă.
    add(a,203,44,panel(-689,782,370,47,24,459,10))
    for z in (64,10):
        add(a,203,30,panel(-635,867,z,2.4,19,41,2))
    # Baghetă inferioară și torpedou în două planuri.
    for z,w in [(-436,563),(0,304),(433,560)]:
        add(a,203,43,panel(-667,767,z,46,19,w,7))
    lower = []
    for y,x,width in [(636,-690,1350),(640,-677,1370),(649,-667,1396),
                      (690,-647,1425),(744,-638,1436),(761,-636,1438)]:
        u,v = rounded(x+912,width,15).T
        lower.append(np.c_[(x-912)/2+u,np.full(len(u),y),v])
    shell = loft(lower)-panel(-955,695,0,250,109,1315,12)
    shell -= panel(-742,742,370,154,111,112,25)
    add(a,203,44,panel(-714,727,370,15,113,139,23))
    add(a,203,43,shell)
    add(a,203,30,panel(-677,703,-378,12,111,428,6))
    rings = []
    for y,x in [(650,-659),(654,-655),(687,-639),(745,-628),(756,-628)]:
        u,v = rounded(x+679,421,5).T
        rings.append(np.c_[(x-679)/2+u,np.full(len(u),y),v-378])
    add(a,203,43,loft(rings))
    # Închiderea celor două laterale sub parbriz.
    for sign in (-1,1):
        rings = []
        for x,y,lo,w in [(-958,858,651,693),(-914,868,642,705),(-840,869,648,713),
                         (-760,864,660,718),(-695,850,671,720)]:
            rings.append([[x,lo,sign*(w-20)],[x,y,sign*(w-20)],[x,y,sign*w],[x,lo,sign*w]])
        add(a,203,43,loft(rings))
    # Racordurile scurte acoperă capetele dintre masca frontală și capac.
    for side in (-1,1):
        add(a,203,43,panel(-916,739,side*704,230,190,20,8))
    # Rama difuzoarelor urmează cota locală a planșei.
    a.parts(205).clear()
    for side in (-1,1):
        add(a,205,35,slab(-805,side*660,89,85,866,7,5))
        add(a,205,29,*(slab(x,side*660,1.8,73,872,2,.75) for x in np.linspace(-843,-767,20)))
    for k,p in enumerate(a.parts(205)):
        v,n,f,c,t = a.data_of(p)
        z,h = np.array(RIDGE).T
        slope = (np.interp(v[:,2],z,h)-865)
        v[:,1] += slope*np.interp(v[:,0],[-850,-840,-803,-760],[.08,.12,.33,.62])
        v[:,1] -= np.clip((v[:,0]+803)/43,0,1)*2
        a.parts(205)[k] = a.primitive(p['material'],v,n,f,c,t)


    # Două fante lungi cu nervuri la baza parbrizului.
    a.parts(204).clear()
    for side in (-1,1):
        add(a,204,29,slab(-922,side*366,29,601,863,6,6))
        add(a,204,35,*(slab(x,side*366,2,594,867,4,.9) for x in (-933,-925,-917,-911)))
        add(a,204,35,*(slab(-922,side*z,25,2,867,3,.8) for z in range(79,662,47)))
    for k,p in enumerate(a.parts(204)):
        v,n,f,c,t = a.data_of(p)
        v[:,1] += (v[:,0]+922)*.11
        a.parts(204)[k] = a.primitive(p['material'],v,n,f,c,t)


def vents(a,i):
    a.parts(i).clear()
    center = i==493
    for side in (-1,1):
        z,w = (side*80,140) if center else (side*646,82)
        frame = panel(-669,808,z,37,62,w+8,3)-panel(-680,808,z,60,55,w,2)
        add(a,i,30,frame,panel(-670,808,z,4,56,w,2))
        vanes = [panel(-658,y,z,27,1.8,w+1,.7) for y in np.linspace(788,828,6)]
        vanes += [panel(-665,808,z+u,29,55,1.6,.6) for u in np.linspace(-w/2+10,w/2-10,7 if center else 4)]
        add(a,i,215,*vanes)
        add(a,i,30,panel(-643,808,z,16,6,21,2))
        add(a,i,215,*(panel(-628,808,z+u,1.7,4,.9,.35) for u in range(-8,9,2)))
    for z in ([0] if center else [-698,698]):
        add(a,i,30,panel(-669,808,z,36,61,21,3),panel(-634,809,z,3,44,11,2))
        add(a,i,215,panel(-632,805,z,8,7,14,2))
        add(a,i,46,panel(-625,805,z,1.6,1.4,11,.5),panel(-632,832,z,1.4,2,6,.6))
        add(a,i,46,cylinder((-634,784,z),(-631,784,z),1.9,n=16))


def buttons(a):
    # Deplasăm comenzile împreună cu mufele, păstrând simbolurile de recirculare.
    p = a.parts(500)[0]
    for sign,center in [(1,[-659,867,119]),(-1,[-649,750,111])]:
        v = a.data_of(p)[0]
        select = (v[:,1]>640)&(sign*v[:,2]>95)
        p = a.move(p,np.eye(3),center-v[select].mean(0),select)
    v = a.data_of(p)[0]
    under = v[:,1]<560
    a.parts(500)[0] = a.move(p,np.eye(3),[-7,0,0],under)
    a.parts(498).clear()
    add(a,498,30,panel(-655,867,119,23,22,44,3),panel(-633,867,119,7,18,39,2))
    add(a,498,215,panel(-629,867,129,4,16,17,2))
    add(a,498,39,panel(-627,867,134,2.5,9,2,.8))
    # Simbolul lunetei și cele trei linii de dezaburire.
    p = [(-625.8,y,z) for y,z in [(863,103),(871,102),(871,116),(863,115),(863,103)]]
    strokes = [cylinder(u,v,.43,n=10) for u,v in zip(p,p[1:])]
    for z in [105,109,113]:
        q = [(-625.8,y,z+d) for y,d in [(864,0),(866,.5),(868,-.5),(870,0)]]
        strokes.extend(cylinder(u,v,.35,n=8) for u,v in zip(q,q[1:]))
    add(a,498,46,*strokes)
    for k,p in enumerate(a.parts(499)):
        v,n,f,c,t = a.data_of(p)
        v = (v-[-611,637,-113])*[1,.43,.75]+[-607,750,115]
        a.parts(499)[k] = a.primitive(p['material'],v,n,f,c,t)
    add(a,499,30,panel(-645,750,115,31,20,23,2))
    # Flancuri fără locașurile vechi din stânga și dreapta radioului.
    for sign in (-1,1):
        add(a,480,43,panel(-641,637,sign*112,25,54,34,4))


def update(a):
    front(a)
    for i in [211,493]:
        vents(a,i)
    buttons(a)
    return {185:'Colțuri coborâte sub cozoroc',204:'Fante continue la baza parbrizului',
            203:'Planșă cu creastă continuă, pantă peste duze și torpedou în două planuri',
            205:'Capace urmăresc curba planșei',211:'Rotițe spre uși și grile cu șase lamele',
            493:'Duze alăturate cu rolă îngustă la mijloc',498:'Basculă orizontală deasupra duzei centrale stângi',
            499:'Recirculare pe banda ventilatorului',500:'Mufe realiniate cu tastele',
            480:'Laterale închise în jurul radioului'}
