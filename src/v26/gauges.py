"""Blocul diesel. Axe și prinderi V25, măști și repere după imaginile VDO."""
import numpy as np
from solid import cylinder, hull, loft
from shapes import add, panel
from marks import Ink, turn


def polar(deg,r):
    t=np.radians(deg)
    return r*np.array([np.sin(t),np.cos(t)])


def scale(ink,y,z,r,lo,hi,count,major,labels,h,x=-656.8):
    for j,t in enumerate(np.linspace(lo,hi,count+1)):
        big=j%major==0
        ink.line(x,y,z,[polar(t,r),polar(t,r-(5.2 if big else 2.4)*h/5)],h*(.21 if big else .09))
        if big and labels:
            u,v=polar(t,r-h*(2.85 if len(str(labels[j//major]))==3 and h<4.6 else 2.15))
            ink.label(x,y+v,z-u,labels[j//major],h,.79*h)


def pointer(a,i,y,z,t,length,size=1,x=-655.7):
    def point(r,w,dx):
        u,v=polar(t,r)+polar(t+90,w*size)
        return [x+dx,y+v,z-u]
    blade=hull([point(r,w,d) for r,b in [(-5*size,1.35),(length,.31)]
                for w in (-b,b) for d in (0,.74*size)])
    add(a,i,39,blade)
    add(a,i,30,cylinder((x-2,y,z),(x+1.6*size,y,z),4.4*size,4*size),
        cylinder((x+1.5*size,y,z),(x+2.25*size,y,z),3.7*size,3.2*size))


def odometer(a,ink,y,string,h):
    pitch=h*.86
    width=pitch*len(string)
    add(a,188,29,panel(-657.3,y,370,1.2,h+3,width+2,.65))
    for j,ch in enumerate(string):
        z=370+pitch*((len(string)-1)/2-j)
        light=len(string)==4 and j==3
        add(a,188,216 if light else 37,panel(-656.4,y,z,.85,h+1.5,pitch-.38,.28))
        digit=Ink() if light else ink
        digit.label(-655.46,y,z,ch,h*.86)
        if light:
            digit.apply(a,188,29)


def update(a):
    # Originile celor trei cadrane provin din V25.
    for i in [187,188,189,190]:
        a.parts(i).clear()
    case=a.parts(185)
    case.pop(1)
    top=[]
    for z in np.linspace(156,584,49):
        h=935-19*((z-370)/214)**2
        top.append([[-671,898,z],[-671,h,z],[-660,h,z],[-660,898,z]])
    add(a,185,29,loft(top))
    mask=panel(-667,858,370,9,130,435,22)
    for i,y,z,r in [(187,862,484,49),(188,860,370,54),(189,862,256,49)]:
        mask-=cylinder((-670,y,z),(-650,y,z),r,n=96)
        add(a,i,33,cylinder((-665,y,z),(-657,y,z),r,n=112))
        add(a,i,30,turn(y,z,[(-661,r-1),(-661,r+2),(-655,r+2),(-654,r+1),
                              (-654,r-.3),(-657,r-1.6)]))
        ink=Ink()
        if i==188:
            scale(ink,y,z,50,-135,135,40,4,['']+list(range(20,201,20)),5.6)
            ink.label(-656.8,882,z,'KM/H',2.45)
            ink.label(-656.8,830,z,'VDO',2.2)
            odometer(a,ink,872,'257000',5.8)
            odometer(a,ink,842,'0374',5.3)
            for angle,n in [(-84,1),(-37,2),(20,3)]:
                for k in range(n):
                    t=angle+2*k
                    ink.line(-656.8,y,z,[polar(t,42),polar(t,44)],.8)
            pointer(a,i,y,z,-135,48,1.16,-654.7)
            add(a,i,215,cylinder((-657,826,402),(-653,826,402),1.1))
        elif i==189:
            scale(ink,y,z,45,-120,120,60,5,['','5',10,'',20,'',30,'',40,'',50,'',60],4.8)
            ink.label(-656.8,879,z,'X100',2.8)
            ink.label(-656.8,874,z,'1/MIN',2.2)
            pointer(a,i,y,z,-120,43)
            add(a,i,29,cylinder((-657.3,837,z),(-656.4,837,z),17,n=80))
            scale(ink,837,z,15.7,0,360,60,5,[],2.45,-656.2)
            for t,label in [(0,12),(90,3),(180,6),(270,9)]:
                u,v=polar(t,10.8)
                ink.label(-656.15,837+v,z-u,label,2.4)
            pointer(a,i,837,z,-55,8,.49,-655.9)
            pointer(a,i,837,z,62,13,.4,-655.35)
        else:
            scale(ink,y,z,45,-58,58,8,2,['0','','1/2','','1/1'],4.35)
            scale(ink,y,z,45,-165,-96,6,3,['40','80','120'],3.8)
            scale(ink,y,z,45,165,96,6,2,['0','1','2','3'],4)
            ink.label(-656.8,854,500,'C',3.3)
            ink.label(-656.8,854,467,'BAR',2.9)
            ink.line(-656.8,876,z,[(-3,-3),(-3,4),(2,4),(2,-3),(-3,-3),(2,-3),(2,1),(4,1),(4,-2),(5,-2),(5,3),(4,4)],.6)
            ink.line(-656.8,876,z,[(-2,1),(1,1)],1.5)
            ink.line(-656.8,847,467,[(-5,1),(-3,-2),(2,-2),(5,2),(1,1),(-5,1)],.65)
            ink.line(-656.8,847,467,[(-1,1),(-1,3),(-3,3),(1,3)],.6)
            ink.line(-656.8,846,500,[(0,4),(0,-1),(-1,-2),(1,-2),(0,-1)],.85)
            for dy in (-4,-6):
                ink.line(-656.8,846+dy,500,[(-4,0),(-2,.8),(0,0),(2,.8),(4,0)],.48)
            for yy,zz,t,l in [(866,484,-34,38),(857,490,-164,36),(857,478,164,36)]:
                pointer(a,i,yy,zz,t,l,.73)
            for t,mat in [(-101,38),(-55,39)]:
                stripe=Ink()
                stripe.line(-656.88,y,z,[polar(k,43) for k in range(t-4,t+5)],3.7)
                stripe.apply(a,i,mat)
        ink.apply(a,i)
    # Bandă de martori sub cadrane, cu rame separate.
    mask-=panel(-674,800,370,26,16,422,3)
    add(a,185,29,mask,panel(-667,800,370,6,16,418,2))
    for i,z in [(191,485),(192,255)]:
        for k,p in enumerate(a.parts(i)):
            a.parts(i)[k]=a.move(p,np.eye(3),[4,-13,0],np.ones(len(a.data_of(p)[0]),bool))
        add(a,i,30,panel(-661,800,z,3.8,14,92,1)-panel(-663,800,z,8,10,89,1))
    for side in (-1,1):
        arrow=Ink()
        arrow.line(-657.85,902,370+side*57,[(side*u,v) for u,v in
            [(-6,0),(-1,4),(-1,2),(5,2),(5,-2),(-1,-2),(-1,-4),(-6,0)]],.95)
        arrow.apply(a,185,40)
    for z in (337,403):
        add(a,190,30,cylinder((-666,800,z),(-643,800,z),3.3),
            cylinder((-651,800,z),(-641,800,z),4.3,4.7))
        add(a,190,215,*(cylinder((-650,800+v,z-u),(-641,800+v,z-u),.32,n=8)
                        for u,v in [polar(t,4.45) for t in range(0,360,15)]))
    return dict(zip([185,187,188,189,190,191,192],
                    ['Mască cu trei locașuri','Trei ace și scale auxiliare','Două contoare cu tamburi',
                     'Turometru diesel și ceas cu două limbi','Tije de reglaj striate',
                     'Martori stânga în ramă','Martori dreapta în ramă']))
