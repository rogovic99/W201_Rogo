"""Tija, glisiera și cablajul închizătorii față, după 39055 și 30884."""
import numpy as np
from profiles import rim, pose, cylinder, shell
from buckles import lettering
from hardware import pin
from solid import loft, rounded


def latch(driver=True):
    def head(s):
        return pose(s,[0,534,107],[1,.37,0],[-.37,1,0])
    body = shell([(-73,35,16,4),(-70,40,20,5),(-60,43,21,5),(-18,45,22,4),
                  (-5,45,22,4),(-1,44,21,4),(0,42,20,3)])
    body -= rim(38,18,3,33).translate([0,0,-15])
    button = rim(37,17,2.4,4)-rim(23,9,2,9).translate([0,-6,0])
    for bit in lettering():
        button -= bit
    if not driver:
        button = button.mirror([1,0,0])
    seam = rim(45.3,22.3,4,1.8)-rim(38,18,3,5)
    black = [head(body),head(seam.translate([0,0,-6])),head(rim(24,5,2,32).translate([0,3,-15.5]))]
    # Gât în două curbe, îndepărtat de tunel la bază.
    def stem(w,d):
        p = rounded(w,d,min(2,d*.4))
        return loft([np.c_[p[:,0]+x,np.full(len(p),h),p[:,1]+z]
                     for x,h,z in [(12,333,135),(12,360,130),(13,399,119),
                                   (16,439,112),(23,471,107)]])
    steel = [stem(17,4)]
    black.append(stem(22,9))
    rail = rim(214,17,4,6)-rim(166,6,2,10)
    for x in (-91,91):
        rail -= pin(x,0,-4,4,5)
    black.append(rail.translate([0,332,130]))
    for x in (-91,91):
        steel += [pin(x,332,110,139,4.9),pin(x,332,132,135,10),pin(x,332,134,141,7,6)]
    saddle = rim(42,40,5,10)-pin(-12,10,-8,8,3)-pin(12,-10,-8,8,3)
    steel += [saddle.translate([12,332,135]),pin(12,345,127,142,8),pin(12,345,140,145,7,6)]
    red = [head(button)]
    if driver:
        cable = [[20,471,108],[9,453,112],[4,412,120],[3,373,131],
                 [-2,343,140],[20,319,140],[-8,312,139],[-46,311,138],[-68,309,138]]
        for a,b in zip(cable,cable[1:]):
            d = np.subtract(b,a)
            black.append(cylinder(a,b+.08*d,2.25,n=16))
        socket = rim(14,10,2,21)-rim(10,6,1,13).translate([0,0,7])
        red.append(pose(socket,[-76,309,138],[0,1,0],[-1,0,0]))
        for dy in (-2.4,2.4):
            steel.append(cylinder([-84,309+dy,138],[-75,309+dy,138],.85,n=12))
    return {20:black,32:steel,38:red}
