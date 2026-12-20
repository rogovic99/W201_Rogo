"""Traseul peste spătar, ghidajele și rulourile. Poziții în reperul V29."""
import numpy as np
from solid import loft, rounded
from profiles import rim, pose, eye, ribbon, packed, cylinder, box
from buckles import middle

LABELS = {
    408:'Retractor stânga cu tambur, flanșe și bridă de montaj',
    409:'Ghidaj stânga cu fantă, rolă și pivot',
    410:'Chingă stânga profilată după spătar, limbă perforată și ancoră',
    416:'Retractor dreapta cu tambur, flanșe și bridă de montaj',
    417:'Ghidaj dreapta cu fantă, rolă și pivot',
    418:'Chingă dreapta profilată după spătar, limbă perforată și ancoră',
    420:'Închizătoare dublă cu butoane în U, cablu și tijă textilă',
    421:'Centură abdominală cu glisor, limbă și închizătoare dreaptă',
}


def retractor():
    x,y,z = 1360,989,519
    def axle(a,b,r):
        return cylinder([x,y,z+a],[x,y,z+b],r,n=48)
    parts = {63:[axle(-23,23,29)],20:[axle(-26,-23,32),axle(23,26,32)],
             30:[axle(-32,-26,33),axle(26,35,33),axle(35,37,29)],
             200:[axle(-34,37,6)]}
    plate = rim(54,58,5,4)-cylinder([0,0,-4],[0,0,4],5)
    parts[200].append(pose(plate,[1360,945,z],[0,0,1],[0,1,0]))
    parts[200].append(cylinder([1360,946,z],[1360,955,z],9,n=6))
    parts[200].append(cylinder([1360,938,z],[1360,950,z],4.9))
    for side in (-1,1):
        parts[20].append(box([1339,946,z+side*25-1.6],[1381,988,z+side*25+1.6]))
        parts[30].append(axle(side*32,side*33,23))
    return parts


def guide():
    # Leagă porțiunea vizibilă de returul pe după spătar.
    plate = rim(60,32,5,5)-rim(51,11,3,10).translate([0,-6,0])
    plate -= cylinder([0,7,-6],[0,7,6],4)
    center = [1223,1138,530]
    return {20:[pose(plate,center,[0,0,1],[-1,0,0])],
                   30:[cylinder([1222,1127,503],[1222,1127,557],3.7,n=36),
                       cylinder([1214,1145,530],[1221,1145,530],7.5,n=32)],
                   200:[cylinder([1216,1145,530],[1232,1145,530],4.2),
                       cylinder([1226,1145,530],[1229,1145,530],9),
                       cylinder([1228,1145,530],[1228,1145,568],5)]}


def shoulder():
    path = [[965,595,568],[963,608,570],[963,635,570],[966,661,568],
            [972,688,565],[983,716,557],[996,745,550],[1011,775,545],
            [1044,840,539],[1076,900,534],[1109,960,530],[1143,1020,529],
            [1177,1074,530],[1199,1106,530],[1210,1121,530],[1216,1127,530],
            [1221,1130.9,530],[1225,1131,530],[1232,1129,530],[1258,1116,529],
            [1285,1102,526],[1317,1077,522],[1350,1016,519]]
    # Axe locale X pe lățimea benzii și Y în direcția umărului.
    def face(s):
        return pose(s,[1123,992,530],[0,0,1],[-1,.56,0])
    anchor = rim(43,45,7,5)-rim(35,6,2,9).translate([0,12,0])
    anchor -= cylinder([0,-8,-6],[0,-8,6],5.2)
    # Pliul trece peste bara limbii. Cele trei rânduri de cusături fixează capătul.
    fold = [[-3,-9],[-2,-5],[2,-3],[5,-1],[5,1],[2,3],[-2,5],[-3,9]]
    section = rounded(45,1.35,.4,4)
    loop = face(loft([np.c_[section[:,0],np.full(len(section),h),section[:,1]+d] for d,h in fold]))
    stitches = [cylinder([959.7+.13*(k==0),608+6*k,554+k*.5+j*4],[959.7+.13*(k==0),608+6*k,557+k*.5+j*4],.35,n=8)
                for k in range(3) for j in range(8)]
    return {63:[loop,ribbon(path),ribbon([[965,596,568],[961,600,568],[960,616,570],[960,633,570]],39,1.4)],
                   20:[face(rim(62,27,5,6)-rim(49,12,2,10))],
                   32:[face(eye())],
                   30:[*stitches,face(rim(54,7,2,5).translate([0,0,3])),
                       face(cylinder([0,-54,-6],[0,-54,0],4,n=24))],
                   200:[pose(anchor,[963.5,585.6,568],[0,0,1],[-1,0,0]),
                       cylinder([953,577.6,568],[980,577.6,568],5),
                       cylinder([958,577.6,568],[961.4,577.6,568],9),
                       cylinder([952,577.6,568],[958,577.6,568],8,n=6)]}


def update(atlas):
    for i,make in ((408,retractor),(409,guide),(410,shoulder)):
        parts = packed(make())
        for side,k in [(1,0),(-1,8)]:
            scale = [1,1,side]
            atlas.parts(i+k)[:] = [atlas.primitive(mat,v*scale,n*scale,f[:,::side])
                                   for mat,(v,n,f) in parts.items()]
    for i in (420,421):
        atlas.parts(i)[:] = [atlas.primitive(mat,*part) for mat,part in packed(middle(i==420)).items()]
    return LABELS
