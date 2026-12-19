"""Difuzoare, mecanisme de reglaj și panoul încălzirii manuale."""
import numpy as np
from solid import cylinder, loft, hull
from shapes import panel, add
from marks import turn, Ink


def vent(a,i):
    a.parts(i).clear()
    center=i==493
    for side in (-1,1):
        z,w=(side*80,140) if center else (side*646,82)
        def frame(x,d,h,b,r,t):
            return panel(x,808,z,d,h,b,r)-panel(x-2,808,z,d+4,h-2*t,b-2*t,r*.62)
        add(a,i,30,frame(-669,36,62,w+8,3,4),frame(-636,4,60,w+6,3,2))
        add(a,i,29,panel(-670,808,z,4,56,w,2),frame(-647,13,55,w,2,1.3))
        blades=[]
        for y in np.linspace(788,828,6):
            # Secțiune asimetrică, bord anterior rotunjit.
            profile=np.array([[-650,-1.7],[-649,-2.1],[-633,-.87],[-631.4,-.54],
                              [-631,0],[-631.4,.54],[-633,.94],[-649,-.9]])
            blades.append(loft([np.c_[profile+[0,y],np.full(len(profile),u)]
                                for u in [z-w/2,z+w/2]]))
        for u in np.linspace(-w/2+10,w/2-10,7 if center else 4):
            blades.append(panel(-664,808,z+u,16.4,54,1.5,.65))
            blades.append(cylinder((-658,780,z+u),(-658,836,z+u),1.25,n=16))
        add(a,i,215,*blades)
        y=812
        add(a,i,30,panel(-643,y,z,16,6.6,22,2.4),panel(-632,y,z,4,7,23,2.1))
        add(a,i,215,*(panel(-628,y,z+u,1.55,5,.82,.34) for u in np.arange(-8.4,8.5,1.4)))
    for z in ([0] if center else [-698,698]):
        recess=panel(-645,808,z,20,42,13,2)
        add(a,i,30,panel(-669,808,z,36,61,21,3)-recess)
        add(a,i,29,panel(-646,808,z,2,42,13,2))
        add(a,i,215,cylinder((-651,808,z-5.8),(-651,808,z+5.8),21,n=80))
        ribs=[]
        for t in np.linspace(-1.2,1.2,35):
            x,y=-651+21*np.cos(t),808+21*np.sin(t)
            ribs.append(cylinder((x,y,z-5.5),(x,y,z+5.5),.44,n=10))
        add(a,i,30,*ribs,panel(-632,808,z,7,6,14,1.5))
        ink=Ink()
        ink.line(-624.9,808,z,[(-5,0),(5,0)],1.35)
        ink.label(-632.85,783,z,'0',3.3)
        for u in (-3,0,3):
            ink.line(-632.85,833,z,[(u-1,-1.4),(u+1,1.4)],1)
        ink.apply(a,i)


def heat(a):
    for i in range(438,442):
        a.parts(i).clear()
    add(a,438,29,panel(-628.5,702,0,12,72,232,3),
        panel(-617,702,0,1.5,68,227,2))
    symbols=Ink()
    for z in [-75,0,75]:
        i=439 if z else 440
        add(a,438,30,turn(703,z,[(-617,20),(-617,30),(-614,30),(-612,29),
                                  (-611,27),(-611,22),(-612,21)]))
        add(a,438,217,turn(703,z,[(-615,18),(-615,22),(-610,22),(-610,20)]))
        add(a,i,30,cylinder((-618,703,z),(-606,703,z),19.6,19.1,n=80),
            cylinder((-606,703,z),(-603,703,z),19.1,17.4,n=80))
        knurls=[]
        for t in np.arange(64)*np.pi/32:
            y,u=703+19.2*np.sin(t),z+19.2*np.cos(t)
            knurls.append(cylinder((-609,y,u),(-605.5,y,u),.47,n=8))
        add(a,i,215,*knurls)
        def grip(x,d,h,w,r):
            return panel(x,703,z,d,h if z else w,w if z else h,r)
        add(a,i,30,grip(-606,12,36,13,5),grip(-598,5,34,11,4))
        add(a,i,215,*(panel(-593.6,703+(k if z else 0),z+(0 if z else k),1,1 if z else 7,7 if z else 1,.4)
                      for k in range(1,14,2)))
        def pt(u,v):
            return (-592.72,703+v,z-u)
        if z:
            add(a,i,38,hull([pt(-3,0),pt(3,0),pt(0,-14),(-594,696,z)]))
            for side,mat in [(-1,201),(1,38)]:
                stripe=Ink()
                stripe.line(-610.84,703,z,[(side*25*np.cos(t),25*np.sin(t)) for t in np.linspace(-1.26,1.55,44)],3.8)
                stripe.apply(a,438,mat)
            for t in np.linspace(-2.78,2.78,23):
                symbols.line(-610.55,703,z,[(r*np.sin(t),r*np.cos(t)) for r in (26.4,27.7)],.46)
        else:
            add(a,i,216,hull([pt(0,-3),pt(0,3),pt(14,0),(-594,703,-7)]))
            for t in np.arange(4)*np.pi/2:
                symbols.line(-610.78,703,0,[(r*np.sin(t),r*np.cos(t)) for r in (24,27)],1.5)
            for y in (691,713):
                add(a,438,216,cylinder((-615.65,y+5,-32),(-615.22,y+5,-32),1.2,n=20))
                dy=3 if y>700 else -4
                symbols.line(-615.3,y+dy,-31,[(-4,0),(-1,0),(-2,1)],.5)
                symbols.line(-615.3,y+dy,-31,[(-1,0),(-2,-1)],.5)
                symbols.line(-615.3,y,-31,[(0,3),(2,3),(3,0),(6,0),(7,-4)],.75)
                symbols.line(-615.3,y,-31,[(0,-1),(1,-2),(5,-2)],.65)
            symbols.line(-615.3,720,30,[(-5,1),(-3,-3),(3,-3),(5,1),(0,2),(-5,1)],.65)
            for u in (-2,0,2):
                symbols.line(-615.25,722,30,[(u,0),(u-1,2),(u,4)],.44)
    symbols.apply(a,438)
    add(a,441,30,panel(-617,750,0,1,19,201,2))
    add(a,441,29,panel(-619,750,0,4,6,155,2))
    add(a,441,30,panel(-618,750,40,14,13,20,3),panel(-606,750,40,4,12,19,3))
    add(a,441,215,*(panel(-602.4,y,40,1.1,.94,16,.4) for y in range(746,755,2)))
    ink=Ink()
    for j in range(4):
        ink.label(-615.64,743,60-40*j,j,3.8)
        ink.line(-615.64,755,60-40*j,[(0,0),(0,1.2)],.8)
    for t in np.arange(5)*2*np.pi/5:
        ink.line(-615.64,750,89,[(r*np.cos(t+d),r*np.sin(t+d)) for r,d in
                                [(1.4,0),(2.3,.16),(3.1,.38),(3.7,.67)]],1.2)
    add(a,441,216,cylinder((-616.2,750,89),(-615.5,750,89),1.1,n=24))
    ink.apply(a,441)


def update(a):
    for i in (211,493):
        vent(a,i)
    heat(a)
    return {211:'Grile laterale cu role și lamele profilate',493:'Duze cu deflectoare și cursoare striate',
            438:'Inele gradate și simboluri de distribuție',439:'Butoane de temperatură cu repere roșii',
            440:'Selector transversal cu săgeată',441:'Glisor nervurat cu scală și simbol ventilator'}
