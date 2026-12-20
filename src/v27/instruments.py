"""Instrumente W201 diesel. Cotele și variantele de referință sunt în docs/V27.md."""
import numpy as np
from solid import cylinder, loft, hull
from shapes import panel, add
from marks import Ink, turn
from gauges import polar, odometer

FACE=-656.84


def arc(r,start,end):
    return [polar(t,r) for t in np.linspace(start,end,32)]


def hand(a,i,y,z,t,length,size=1,x=-655.7):
    points=[]
    for r,b in [(-3*size,1.04*size),(length*.63,.72*size),(length,.28*size)]:
        for w in (-b,b):
            u,v=polar(t,r)+polar(t+90,w)
            points.extend([(x,y+v,z-u),(x+.65*size,y+v,z-u)])
    add(a,i,214,hull(points))
    add(a,i,30,cylinder((x-2.2,y,z),(x+1.4*size,y,z),4.3*size,4*size),
        cylinder((x+1.4*size,y,z),(x+1.85*size,y,z),4*size,3.55*size))
    add(a,i,215,cylinder((x+1.8*size,y,z),(x+2*size,y,z),3.55*size,3.32*size))


def tick(ink,y,z,t,r,length,w,text='',label_r=0,h=5,x=FACE):
    ink.line(x,y,z,[polar(t,r),polar(t,r-length)],w)
    if text!='':
        u,v=polar(t,label_r)
        ink.label(x,y+v,z-u,text,h,.84*h)


def speed(a,ink,y,z):
    # La versiunea de 200 km/h, verticala cade între 100 și 120.
    for j in range(19):
        major=j%2==0
        tick(ink,y,z,-130+j*260/18,54,8.2 if major else 5.6,1.28 if major else .81,
             20+10*j if major else '',36.8,5.55)
    ink.label(FACE,829,z,'KM/H',3.3)
    ink.label(FACE,825,z,'VDO',1.8)
    odometer(a,ink,872,'257000',6.25)
    odometer(a,ink,847,'0374',5.5)
    for angle,n in [(-94,1),(-30,2),(30,3)]:
        for k in range(n):
            t=angle+2.25*k
            ink.line(FACE,y,z,[polar(t,30.2),polar(t,32.7)],.74)
    # Reper oblic hașurat deasupra gradației 60.
    for j in range(5):
        ink.line(FACE,y,z,[(-50+j*1.95,6),(-55+j*1.95,13)],.7)
    for side in (-1,1):
        u=z+side*22.2
        add(a,188,30,cylinder((-657.3,y,u),(-656,y,u),1.85,n=32))
        add(a,188,215,cylinder((-656,y,u),(-655.7,y,u),1.34,n=32))
        ink.line(-655.63,y,u,[(-.55,-.55),(.55,.55)],.2)
    hand(a,188,y,z,-138,52,1.22,-654.7)
    add(a,188,215,cylinder((-657,822,400),(-653,822,400),1.1))


def revs(a,ink,y,z):
    for t,label in zip([-114,-103,-90,-67.5,-45,-22.5,0,22.5,45,67.5,90,112.5],
                       ['',5,10,'',20,'',30,'',40,'',50,60]):
        tick(ink,y,z,t,47,7.6 if label else 5.6,1.26 if label else .87,label,32.4,5.35)
    ink.label(FACE,y+23,z,'X100',3.4)
    ink.label(FACE,y+18,z,'1/MIN',2.45)
    hand(a,189,y,z,-114,45)
    cy=y-21
    for j in range(12):
        tick(ink,cy,z,j*30,19,3 if j%3 else 2,.82,
             {0:12,3:3,6:6,9:9}.get(j,''),13.3,3.4)
    hand(a,189,cy,z,73,11,.56,-655.7)
    hand(a,189,cy,z,188,18,.45,-655.12)


def triple(a,ink,y,z):
    # Trei axe separate, una deasupra și două de o parte și de alta a centrului.
    for t,label in [(-45,'R'),(-23,''),(0,'1/2'),(23,''),(45,'1/1')]:
        tick(ink,y,z,t,46,5.2,.95,label,35.6,4.75)
    for t,label in [(-93,'120'),(-105,''),(-117,'80'),(-133,''),(-149,'40')]:
        tick(ink,y,z,t,46,5.5,1.12,label,36 if label=='40' else 32.8,4.6)
    for t,label in [(81,'3'),(98,'2'),(115,'1'),(133,'0')]:
        tick(ink,y,z,t,46,5.6,1.06,label,35.7,4.9)
    hot=Ink()
    hot.line(FACE,y,z,arc(43,-90,-83),4.2)
    hot.apply(a,187,38)
    ink.label(FACE,y-2,z+20,'C',3.2)
    ink.line(FACE,y,z+22,arc(.72,0,360),.34)
    ink.line(FACE,y+3,z,[(-3,-4),(-3,4),(2,4),(2,-4),(-3,-4),(2,-4),(2,1),
                         (4,1),(4,-2),(5,-2),(5,3),(4,4)],.68)
    ink.line(FACE,y+5,z,[(-2,0),(1,0)],1.9)
    ink.line(FACE,y-20,z-19,[(-6,2),(-3,-2),(2,-2),(6,2),(2,1),(-6,1)],.74)
    ink.line(FACE,y-20,z-19,[(-1,1),(-1,3),(-3,3),(1,3)],.66)
    ink.line(FACE,y-17,z+13,[(0,5),(0,-1),(-1,-2),(1,-2),(0,-1)],1)
    for dy in (-4,-6):
        ink.line(FACE,y-17+dy,z+13,[(-5,0),(-2,.8),(0,0),(2,.8),(5,0)],.52)
    for yy,zz,t,l in [(y+14,z,-58,30),(y-9,z+21,-147,26),(y-9,z-21,137,24)]:
        hand(a,187,yy,zz,t,l,.94)


def signals(a):
    for side in (-1,1):
        z=370+side*54
        arrow=Ink()
        arrow.line(-657.85,902,z,[(side*u,v) for u,v in
            [(-6,0),(-1,5),(-1,2.4),(5,2.4),(5,-2.4),(-1,-2.4),(-1,-5),(-6,0)]],.95)
        arrow.apply(a,185,40)


def lamps(a):
    for i,z in [(191,496),(192,244)]:
        add(a,i,30,panel(-663,800,z,6,15,155,1.25))
        add(a,i,37,panel(-658,800,z,1.6,11.5,152,.9))
    ink=Ink()
    def line(z,path,w=.55):
        ink.line(-656.28,800,z,path,w)
    # Fază lungă, încărcare, plăcuțe, frână, nivel ulei și răcire.
    line(558,[(-1,4),(-1,-4),(2,-4),(5,-2),(5,2),(2,4),(-1,4)])
    for dy in (-3,-1,1,3):
        line(558,[(-7,dy),(-3,dy)])
    line(533,[(-5,3),(-5,-3),(5,-3),(5,3),(-5,3)])
    for u in (-2.7,2.7):
        line(533,[(u-1,0),(u+1,0)])
        line(533,[(u-1,4),(u+1,4)])
    line(533,[(2.7,-1),(2.7,1)])
    for z in (508,483):
        line(z,arc(3.55,0,360))
        for t in (-90,90):
            for d in ([-33,0,33] if z==508 else [0]):
                half=12 if z==508 else 45
                line(z,arc(5.4,t+d-half,t+d+half))
    line(483,[(0,2),(0,0)],.8)
    line(483,[(0,-1.7),(0,-1.9)],.75)
    line(458,[(-6,3),(-4,-1),(2,-1),(6,2),(2,1),(-5,1)])
    line(458,[(-1,1),(-1,3),(-3,3),(1,3)])
    for z in (458,433):
        line(z,[(-5,-3),(-3,-2),(0,-3),(3,-2),(5,-3)])
    line(433,[(-5,-1),(-5,3),(5,3),(5,-1)])
    line(433,[(-2,4),(2,4)])
    ink.apply(a,191)
    ink=Ink()
    line(287,[(-5,1),(-3,-3),(3,-3),(5,1),(0,2),(-5,1)])
    for u in (-1,1):
        line(287,[(0,0),(u*2,4),(u*4,3)])
        line(261,arc(6,u*90-41,u*90+41))
    ink.label(-656.28,800,261,'ABS',3.45)
    # Spirala preîncălzirii la capătul din dreapta.
    line(182,[(-7,-3),(-4,-3)]+[(t*1.15+1.15*np.sin(3*t),-3*np.cos(3*t))
                                  for t in np.linspace(-np.pi,np.pi,112)]+[(7,3)])
    ink.apply(a,192)


def update(a):
    for i in [187,188,189,190,191,192]:
        a.parts(i).clear()
    del a.parts(185)[4:]
    # Capetele cozorocului coboară către laterale.
    for k in (0,3):
        part=a.parts(185)[k]
        v,n,f,c,uv=a.data_of(part)
        v[:,1]-=np.clip((abs(v[:,2]-370)-178)/34,0,1)*np.clip((v[:,1]-890)/20,0,1)*19
        a.parts(185)[k]=a.primitive(part['material'],v,n,f,c,uv)
    mask=panel(-667,858,370,9,130,435,22)
    for side in (-1,1):
        mask-=hull([(x,y,370+side*z) for x in (-675,-653) for y,z in
                    [(882,221),(930,175),(940,240),(870,240)]])
    for i,y,z,r,draw in [(187,860,486,51,triple),(188,860,370,57,speed),(189,860,254,51,revs)]:
        mask-=cylinder((-670,y,z),(-650,y,z),r,n=112)
        add(a,i,33,cylinder((-665,y,z),(-657,y,z),r,n=128))
        add(a,i,30,turn(y,z,[(-661,r-1),(-661,r+1.8),(-655,r+1.8),(-654,r+.6),
                              (-654,r-.3),(-657,r-1.25)]))
        ink=Ink()
        draw(a,ink,y,z)
        ink.apply(a,i,46)
    add(a,185,29,mask,panel(-666,800,370,7,18,426,2))
    # Cadru adânc cu colțuri superioare oblice și traversă sub cadrane.
    for side in (-1,1):
        add(a,185,29,loft([[[x,y,370+side*z] for x,z in
                           [(-681,w),(-651,w),(-651,w-28),(-681,w-28)]]
                          for y,w in [(865,219),(892,219),(903,218),(912,207)]]))
        rings=[]
        for y,outer,inner in [(790,218,210),(808,218,210),(850,218,210),
                              (860,216,208),(870,212,204),(900,190,178),(911,179,164),(917,162,149)]:
            rings.append([[x,y,370+side*z] for x,z in [(-669,outer),(-639,outer),(-637,outer-2),
                                                      (-637,outer-6),(-640,inner),(-660,inner-9)]])
        add(a,185,30,loft(rings))
    add(a,185,30,panel(-664,790,370,27,3,436,1),panel(-663,809,370,25,2.4,426,1))
    lamps(a)
    signals(a)
    for z in (328,412):
        add(a,190,30,cylinder((-666,800,z),(-643,800,z),3.3),
            cylinder((-651,800,z),(-640,800,z),4.3,4.7))
        add(a,190,215,*(cylinder((-650,800+v,z-u),(-640,800+v,z-u),.32,n=8)
                        for u,v in [polar(t,4.45) for t in range(0,360,15)]))
    return dict(zip([185,187,188,189,190,191,192],
                    ['Cadru oblic și săgeți','Trei axe distincte și rezervă R','Scală 20–200 și două contoare',
                     'Turometru diesel cu ceas integrat','Tije de reglaj distanțate',
                     'Șase simboluri în bandă','Spirală diesel, spălător și ABS']))
