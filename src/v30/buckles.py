"""Închizători și centură abdominală. Forme estimate din imaginile 10383/10384."""
import numpy as np
from profiles import shell, rim, pose, ribbon, eye, cylinder, box


def lettering():
    # Trasee în milimetri, cu racorduri rotunde la capetele gravurii.
    from manifold3d import CrossSection
    bowl = [(0,0),(0,4),(2.2,4),(2.85,3.55),(3,3),(2.85,2.4),(2.2,2),(0,2)]
    letters = {
        'P':[bowl],
        'R':[bowl,[(1.4,2),(3,0)]],
        'E':[[(3,4),(0,4),(0,0),(3,0)],[(0,2),(2.45,2)]],
        'S':[[(3,3.5),(2.5,4),(.6,4),(0,3.5),(0,2.7),(.6,2.25),
              (2.5,1.8),(3,1.35),(3,.55),(2.4,0),(.5,0),(0,.48)]],
    }
    for k,ch in enumerate('PRESS'):
        strokes = CrossSection()
        for line in letters[ch]:
            for a,b in zip(line,line[1:]):
                delta = np.subtract(b,a)
                side = np.array([-delta[1],delta[0]])*.275/np.linalg.norm(delta)
                strokes += CrossSection([[a-side,b-side,b+side,a+side]])
                for q in (a,b):
                    strokes += CrossSection.circle(.275,12).translate(q)
        yield strokes.extrude(1).translate([k*4.45-10.4,.48,1.59])


def buckle():
    case = shell([(-51,28,15,3),(-49,31,18,4),(-24,38,21,4),
                  (-5,41,23,4),(-1,41,23,4),(0,39.6,21.6,3.5)])
    case -= rim(36,18,2.8,29).translate([0,0,-12])
    button = rim(35,16.9,2.4,4)-rim(20,10,2,9).translate([0,-6,0])
    for bit in lettering():
        button -= bit
    bezel = rim(40.9,22.9,4,1.6)-rim(37,19,3,4)
    return case,button,bezel.translate([0,0,-3])


def middle(double):
    parts = {20:[],30:[],38:[],200:[],63:[]}
    case,button,bezel = buckle()
    for z in ([96,144] if double else [-150]):
        tip = np.array([931,650,z])
        direction = np.array([-.375,.927,0])
        def place(obj):
            return pose(obj,tip,[0,0,1],direction)
        parts[20].append(place(case))
        parts[30].append(place(box([-9,2,-28],[9,6,-1])))
        parts[30].append(place(bezel))
        parts[38].append(place(button))
        # Tija textilă și cele două ramuri de cablu se reunesc pe suport.
        if z==96:
            parts[63].append(ribbon([[949,606,z],[954,590,z],[961,571,z],[966,563,112]],26,3))
        else:
            for d in (-5,5):
                parts[30].append(cylinder([949,606,z+d],[965,561,(132 if double else -150)+d],2.65,n=16))
    z0 = 121 if double else -150
    # Placă îndoită și rondelă de strângere, vizibile la izolarea nodului.
    plate = rim(36,24,5,4)-cylinder([0,0,-5],[0,0,5],4)
    parts[200].append(pose(plate,[961,564,z0],[0,0,1],[-.84,1,0]))
    parts[200] += [cylinder([968,555,z0],[956,570,z0],3.8),
                  cylinder([960,565,z0],[958,567,z0],10),
                  cylinder([958,567,z0],[954,572,z0],7,n=6)]
    if not double:
        path = [[960,564,-149],[956,579,-149],[953,593,-149],[947,603,-146],
                [936,610,-137],[920,614,-119],[903,614,-96],[885,611,-69],
                [866,606,-44],[846,603,-23],[825,602,-7],[804,605,4],[782,610,8]]
        parts[63].append(ribbon(path,41))
        # Glisorul este așezat pe banda centrală, cu o întoarcere vizibilă a chingii.
        def flat(s):
            return pose(s,[789,615,7],[0,0,1],[.18,1,0])
        parts[32] = [flat(eye())]
        parts[30] += [flat(rim(66,31,5,6)-rim(50,13,3,10)),
                      flat(rim(54,10,2,5).translate([0,21,0]))]
        parts[63].append(ribbon([[783,610,8],[780,611,8],[779,613,8],[780,615,8],[783,616,8],[798,613,7],
                                 [825,601,-1],[844,596,-7]],41,1.5))
    return parts
