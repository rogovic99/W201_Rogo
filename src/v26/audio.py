"""Radio digital 1 DIN fără identificare de marcă, în locașul de 180 × 50."""
import numpy as np
from shapes import panel,add
from solid import cylinder
from marks import Ink,turn


def update(a):
    i=978
    a.parts(i).clear()
    add(a,i,29,panel(-632,637,0,20,50,180,3),
        panel(-615,637,0,6,49,179,3)-panel(-617,637,0,12,44,174,2))
    add(a,i,30,panel(-613,637,0,5,43.5,173,2))
    add(a,i,217,panel(-609,641,-14,2.4,26,108,2)-panel(-611,641,-14,7,22,104,1))
    add(a,i,29,panel(-608.5,641,-14,1.5,22,104,1))
    # Spate scurt în spațiul dintre ramă și mufa din nodul 500.
    rear=panel(-645,637,0,14,46,174,2)
    socket=panel(-653,653,0,15,16,25,1)
    rear-=socket
    for z in range(-78,-49,6):
        for y in range(633,655,6):
            rear-=cylinder((-647,y,z),(-638,y,z),1.6,n=16)
    add(a,i,3,rear,*(panel(-651,628,z,7,24,1.8,.7) for z in range(-32,33,5)))
    add(a,i,30,panel(-650,652,0,10,16,29,1.5)-panel(-652,653,0,14,13,23,.9))
    for z in (58,72):
        for y,mat in [(631,38),(644,216)]:
            add(a,i,mat,turn(y,z,[(-653,2),(-653,4),(-645,4),(-645,2)]))
            add(a,i,32,turn(y,z,[(-655,1.8),(-655,3),(-652,3),(-652,1.8)]))
    add(a,i,32,turn(621,-72,[(-656,4),(-656,5.5),(-645,5.5),(-645,4)]))
    # Potențiometru striat și inel de accent.
    add(a,i,38,turn(637,56,[(-609,13),(-609,16.3),(-606,16.3),(-605,15.7),(-605,13)]))
    add(a,i,30,cylinder((-609,637,56),(-596,637,56),14.7,14.2,n=80),
        cylinder((-596,637,56),(-595,637,56),14.2,12.7,n=80))
    add(a,i,215,*(cylinder((-604,637+14.3*np.sin(t),56+14.3*np.cos(t)),
                          (-596,637+14*np.sin(t),56+14*np.cos(t)),.45,n=8)
                  for t in np.arange(60)*np.pi/30))
    add(a,i,217,cylinder((-595.3,637,56),(-594.6,637,56),11.7,n=80))
    ink=Ink()
    ink.line(-594.53,637,56,[(-8,8),(-6,6)],.95)
    red=Ink()
    for j in range(6):
        z=30-17.5*j
        add(a,i,29,panel(-609,622,z,4,8.5,16.9,1.1))
        ink.label(-604.87,622.6,z,j+1,3)
        red.line(-604.86,619.1,z,[(-7,0),(7,0)],.52)
    for y,key in [(649,'SRC'),(637,'>'),(625,'<')]:
        add(a,i,29,panel(-609,y,78,4,10.8,13.4,2))
        ink.label(-604.84,y,78,key,2.7)
    for y,key in [(651,'BAND'),(643,'DISP')]:
        add(a,i,29,panel(-609,y,-77,4,7.5,14,1))
        ink.label(-604.84,y,-77,key,2.1)
    # USB în locaș și intrare auxiliară concentrică.
    add(a,i,32,panel(-609,634,-77,2,6,13,.75)-panel(-610,634,-77,5,5,12,.5))
    add(a,i,29,panel(-608.4,634,-77,.65,5,12,.5),
        cylinder((-609,623,-77),(-606,623,-77),3.7))
    add(a,i,215,panel(-608,633,-77,1.1,1.5,10,.4))
    add(a,i,32,turn(623,-77,[(-607,1.9),(-607,2.8),(-605.8,2.8),(-605.8,1.9)]))
    ink.label(-606.82,642,26,'FM1',3.4)
    ink.label(-606.82,640,-6,'98.0',9.4)
    ink.label(-606.82,639,-33,'MHZ',3.1)
    ink.label(-606.82,648,-32,'ST',2.4)
    for j,h in enumerate([4,7,11,8,5,8,12,9,6]):
        for y in range(635,635+h,2):
            ink.line(-606.81,y,-45-j*2.1,[(-.66,0),(.66,0)],1)
    for j in range(28):
        red.line(-606.8,632,31-2.5*j,[(0,0),(0,1.5 if j%5==0 else .8)],.55)
    ink.apply(a,i,46)
    red.apply(a,i,38)
    return {i:'Radio digital cu selector striat, șase memorii, USB și AUX'}
