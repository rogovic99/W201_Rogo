"""Feronerie față. Secțiuni estimate după 39055, 30709 și planșa 97/015."""
import numpy as np
from solid import loft, rounded
from profiles import rim, cylinder, box, pose, shell


def pin(x,y,start,end,r,n=32):
    return cylinder([x,y,start],[x,y,end],r,n=n)


def cap(x,y,z,flip=False):
    # Calotă evazată cu două picioare și scobitură la intrarea chingii.
    def skin(offset):
        rings = []
        for h,w,d in [(-23,40,12),(-20,41,14),(-6,37,17),(8,31,17),
                      (14,26,15),(18,18,12),(20,10,9),(20.8,6,6)]:
            p = rounded(w-offset,d-offset,min(4,(d-offset)*.4))
            rings.append(np.c_[p[:,0],np.full(len(p),h),p[:,1]-d/2+offset*.55])
        return loft(rings)
    cover = skin(0)-skin(3.2)-rim(25,20,7,44).translate([0,-26,0])
    if flip:
        cover = cover.rotate([0,0,180])
    return cover.translate([x,y,z])


def retractor():
    # Lățimea benzii fixează distanța dintre obrajii coliviei.
    def drum(a,b,r):
        return cylinder([a,382,734],[b,382,734],r,n=64)
    steel = [drum(188,254,5.5)]
    black = []
    gold = []
    for sign in (-1,1):
        x = 221+sign*25
        gold.append(pose(rim(55,68,9,2.6),[x,381,737],[0,0,1],[1,0,0]))
        black.append(drum(x-sign*2,x,29))
        case = shell([(0,62,64,10),(6,62,64,10),(8,59,61,9),(9,54,56,8)])
        if sign>0:
            case = case.scale([.83,.92,.44]).translate([4,0,0])
        black.append(pose(case,[x,381,734],[0,0,1],[sign,0,0]))
        black.append(drum(x+sign*3,x+sign*5,16) if sign>0 else drum(x-8,x-10,19))
        for dx in (-19,19):
            d = 3 if sign>0 else -8
            steel.append(cylinder([x+d,402,736+dx*.8],[x+d+sign*1.7,402,736+dx*.8],2.2,n=16))
    # Talpă cu ureche de fixare, traversă și fantă în tabla ambutisată.
    foot = rim(52,88,7,3)-pin(0,-32,-5,5,5.6)-rim(24,5,2,7).translate([0,35,0])
    gold += [foot.translate([221,365,762]),box([195,408,713],[247,412,717])]
    steel += [pin(221,333,753,778,5.4),pin(221,333,758,761,11),pin(221,333,752,759,8,6)]
    # Corpul exterior al cilindrului lateral văzut în galeria 39055.
    sleeve = [cylinder([195,409,723],[195,451,723],11,9),
              cylinder([195,450,723],[195,541,723],8.4,7.8),
              cylinder([195,540,723],[195,544,723],7.8,6.6),
              cylinder([181,423,723],[209,423,723],8)-cylinder([180,423,723],[210,423,723],3.7)]
    collars = [cylinder([195,438,723],[195,443,723],14),
              cylinder([195,493,723],[195,495,723],8.8)]
    steel.extend(s.translate([0,0,-7]) for s in sleeve)
    black.extend(s.translate([0,0,-7]) for s in collars)
    parts = {63:[drum(197,245,26)],20:black,32:steel,200:gold}
    return {m:[s.translate([-2,117,3]) for s in group] for m,group in parts.items()}


def guide():
    # Șină cu ferestre și margini întoarse, înclinată după montant.
    def rail(s):
        return pose(s,[216,1050,603],[1,0,0],[0,.39,1])
    plate = rim(28,154,6,2.6)
    for h in (-45,-18,9,36):
        plate -= rim(13,17,1.8,7).translate([0,h,0])
    for h in (-67,67):
        plate -= pin(0,h,-5,5,4)
    gold = [rail(plate),rail(rim(25,32,3,6).translate([0,29,-4]))]
    for side in (-1,1):
        gold.append(rail(box([side*13-1,-68,-6],[side*13+1,68,0])))
    # Autoreglajul nu este simulat. Pivotul e reprezentat în poziția de repaus.
    frame = loft([np.c_[rounded(w,d,3)[:,0],np.full(24,h),rounded(w,d,3)[:,1]+z]
                  for h,w,d,z in [(1029,62,9,543),(1033,66,12,543),(1046,65,13,543),
                                  (1053,55,14,543),(1067,33,12,544),(1082,27,11,545),
                                  (1087,21,10,545),(1090,12,8,545)]])
    frame -= rim(52,13,4,36).translate([0,1042,543])
    frame -= pin(0,1074,530,560,5.3)
    gold += [pin(216,1074,532,600,5),pin(216,1074,537,540,11),pin(216,1074,530,538,8,6)]
    return {200:gold,20:[frame.translate([216,0,0]),cap(216,1073,540)],
            30:[cylinder([189,1034,543],[243,1034,543],4.6)]}


def anchor():
    plate = rim(53,53,10,4)-rim(47,7,2,12).translate([0,14,0])
    plate -= pin(0,-9,-8,8,5.6)
    return {32:[plate.translate([140,266,720])],
            200:[pin(140,257,709,773,5.4),pin(140,257,716,719,11),pin(140,257,709,717,8,6)],
            20:[cap(140,257,718,True)]}
