"""Control după redeschiderea scenei V48: număr de fețe, materiale și identificatori.

blender -b src/v48/generated/W201_V48.blend --disable-autoexec --python-exit-code 1 -P src/v48/check_blender.py
"""
import csv
from functools import lru_cache
from mathutils import Vector
from pathlib import Path

import bpy
import numpy as np
from mathutils.bvhtree import BVHTree


out = Path(__file__).resolve().parent/'generated'
scene = bpy.data.scenes[0]
data = np.load(out/'piese.npz')
with (out/'Geometrie_V48.csv').open(encoding='utf-8-sig') as file:
    rows = {int(r[0]): r for r in list(csv.reader(file, delimiter=';'))[1:]}
names_of = {}                                             # numele nodurilor, din toate versiunile reconstruite; nu se schimbă de la una la alta
for package in sorted(out.parent.parent.glob('v*/generated/piese.npz'), key=lambda q: int(q.parts[-3][1:])):
    with np.load(package) as z:
        names_of.update({int(k.split('_')[0]): str(z[k]) for k in z.files if k.endswith('_name')})
objects = {o.name: o for o in scene.objects if o.type == 'MESH' and not o.name.startswith('Studio')}


def find(i):
    name = names_of[i]
    if name in objects:
        return objects[name]
    return next(o for n, o in objects.items() if len(n) > 40 and name.startswith(n))


ids = sorted(int(k.split('_')[0]) for k in data.files if k.endswith('_name'))
changed = {i: find(i) for i in ids}
target = {i: find(i) for i in names_of if i in rows}
assert len({o.name for o in target.values()}) == len(target)
for i, o in changed.items():
    assert len(o.data.polygons) == int(rows[i][11]), (i, len(o.data.polygons), rows[i][11])
    assert all(o.data.materials) and o.data.has_custom_normals, i
print('OK •', len(ids), 'obiecte cu fețele din inventar')


@lru_cache(None)
def tree(obj):
    vertices = [obj.matrix_world @ v.co for v in obj.data.vertices]
    return BVHTree.FromPolygons(vertices, [p.vertices[:] for p in obj.data.polygons])


def part(i):
    if rows[i][2] in objects:
        return objects[rows[i][2]]
    prefix = rows[i][2]+' · '+format(i-min(k for k in rows if rows[k][2]==rows[i][2]),'02')
    if i == 1350:                              # ID-urile alternatorului nu sunt consecutive
        prefix = 'Alternator · 7 '
    return next(o for n,o in objects.items() if n.startswith(prefix))


@lru_cache(None)
def bounds(obj):
    p = np.array([obj.matrix_world @ Vector(v) for v in obj.bound_box])
    return p.min(0),p.max(0)


# Fixările și traversările vizibile sunt limitate la zonele respective.
# Chingile și pivoții trebuie să treacă liber prin deschideri.
for k,pillar,trim,lower,slider,rear,sill,fs,rs in [(0,308,861,862,864,863,309,311,312),(8,300,866,867,869,868,301,303,304)]:
    reel,strap,guide,anchor,latch = range(403+k,408+k)
    zones = {
        reel:{pillar:(440,460),strap:(430,540)},
        strap:{reel:(490,530),
               anchor:(270,290)},
        guide:{pillar:(975,1125)},
        anchor:{771:(248,266),773:(248,266),sill:(248,266),strap:(270,290)},
        trim:{fs:(330,1330),rs:(330,1330),938:(1215,1330),pillar:(1215,1330)},   # marginile sub borduri, capătul pe montant și sub căptușeală
        lower:{pillar:(350,358)},          # ambele șuruburi intră în tabla montantului
        slider:{rear:(1010,1050)},         # rama fantei din panoul C
        latch:{1191:(322,342),771:(322,342),773:(322,342)},
    }
    for i,neighbors in zones.items():
        expected = {part(j): limits for j,limits in neighbors.items()}
        obj = part(i)
        a,b = bounds(obj)
        for other in objects.values():
            c,d = bounds(other)
            if obj==other or (a>d).any() or (c>b).any():
                continue
            hits = tree(obj).overlap(tree(other))
            if hits:
                assert other in expected,(i,other.name)
                if i==guide and other==part(pillar):
                    # Numai cele două blocuri de sprijin din spate ating șina.
                    mat = other.data.materials
                    assert all(mat[other.data.polygons[h].material_index].name=='Vopsea 355'
                               for _,h in hits)
                    assert all(min(abs(1000*(other.matrix_world @ other.data.vertices[v].co).z-y)
                                   for y in (1053,1112))<8 for _,h in hits
                               for v in other.data.polygons[h].vertices)
                lo,hi = expected.pop(other)
                heights = [1000*(obj.matrix_world @ obj.data.vertices[v].co).z
                           for h,_ in hits for v in obj.data.polygons[h].vertices]
                assert lo<=min(heights)<=max(heights)<=hi,(i,other.name,min(heights),max(heights))
        assert not expected,(i,[o.name for o in expected])
# Ornamentele de prag ating numai garnitura de sub treaptă și, la capătul din spate, peretele de sub banchetă, dublat în V48 de marginea ridicată a podelei 960 și 961.
for front,rear,seals,loom in [(782,783,(311,312),True),(784,785,(303,304),False)]:
    for i,allowed in [(front,{seals[0]}),(rear,{seals[1],958,1103,960,961}|({275} if loom else set()))]:
        a,b = bounds(part(i))
        for other in objects.values():
            c,d = bounds(other)
            if other==part(i) or (a>d).any() or (c>b).any():
                continue
            if tree(part(i)).overlap(tree(other)):
                assert other in {part(j) for j in allowed},(i,other.name)
print('OK • contacte localizate la montanți, praguri, tunel și feronerie pe ambele părți')

# Panourile de uși: contacte permise numai cu piesele prinse în ele și cu garniturile de pe contur.
# Marginea panoului se sprijină pe tabla interioară, iar tijele de blocare intră în butoanele lor.
KIN = [(range(875, 880), (110, 303, 1200)), (range(881, 886), (117, 311, 1201)), (range(887, 892), (123, 304, 1202)), (range(893, 898), (129, 312, 1203))]
KNOB = {879: 250, 885: 256, 890: 261, 896: 266}
for own, seals in KIN:
    allowed = {part(j) for j in (*own, *seals)}
    for i in own:
        a, b = bounds(part(i))
        for other in objects.values():
            c, d = bounds(other)
            if other in allowed or (a > d).any() or (c > b).any():
                continue
            if i in KNOB and other == target[KNOB[i]]:
                continue
            hits = tree(part(i)).overlap(tree(other))
            assert not hits, (i, other.name, len(hits))
print('OK • panourile nu ating mecanismele, bordul sau montanții')

# Plafonul: fiecare piesă atinge numai piesele de care se prinde.
SEAT = {
    899: {900}, 901: {902},
    900: {899, 903}, 902: {901, 903},                   # lagărul și clema stau pe traversă
    903: {900, 902, 905, 906, 938},                      # talpa oglinzii, rama și marginea căptușelii
    904: {905}, 905: {903, 904}, 906: {903},
    907: {908, 938}, 908: {907, 938},                    # fișa pe contacte, dispersorul pe căptușeală
    909: {910, 938, 304, 312}, 910: {909, 938},
}
for i, seats in SEAT.items():
    allowed = {part(j) for j in seats}
    a, b = bounds(part(i))
    for other in objects.values():
        c, d = bounds(other)
        if other == part(i) or other in allowed or (a > d).any() or (c > b).any():
            continue
        hits = tree(part(i)).overlap(tree(other))
        assert not hits, (i, other.name, len(hits))
print('OK • traversa, parasolarele, oglinda, plafonierele și mânerele ating numai prinderile lor')

# Comenzile de la bord ating numai suportul și perechea lor.
FIT = {
    206: {203, 207}, 207: {203, 206, 208, 210},              # papucii și capacul inferior, moștenite
    209: {203, 1218}, 1218: {203, 209, 1217},
    359: {360}, 360: {203, 359, 1217},                       # capătul inferior intră în bord
    438: {480, 499}, 439: set(), 440: set(), 441: {480}, 442: set(),
    492: {480}, 495: {480, 487, 489}, 496: {480, 500},
}
for i, seats in FIT.items():
    allowed = {part(j) for j in seats}
    a, b = bounds(part(i))
    for other in objects.values():
        c, d = bounds(other)
        if other == part(i) or other in allowed or (a > d).any() or (c > b).any():
            continue
        hits = tree(part(i)).overlap(tree(other))
        assert not hits, (i, other.name, len(hits))
print('OK • comenzile de la bord ating numai prinderile lor')

# Montanții, centurile spate și marginea căptușelii ating numai prinderile lor.
REST = {
    860: {311}, 865: {303},                                  # marginea sub bordura textilă
    863: {312, 1108, 864, 938}, 868: {304, 1108, 869, 938},
    408: {410}, 416: {418}, 409: {410}, 417: {418},          # chinga pe tambur și pe bara ghidajului
    410: {408, 409, 1113}, 418: {416, 417, 1113},
    134: {131, 132, 135, 295},
}
for i, seats in REST.items():
    allowed = {part(j) for j in seats}
    a, b = bounds(part(i))
    for other in objects.values():
        c, d = bounds(other)
        if other == part(i) or other in allowed or (a > d).any() or (c > b).any():
            continue
        hits = tree(part(i)).overlap(tree(other))
        assert not hits, (i, other.name, len(hits))
# Bordura și chederul nu ating centurile, parbrizul, lunetele ori mecanismele de ușă. Cablajul motorului trece prin cheder.
for i, near in {311: (405, 700, 912), 312: (740,), 303: (413,), 304: (), 117: (405,), 129: (), 110: (413,), 123: ()}.items():
    for j in near:
        assert not tree(part(i)).overlap(tree(part(j))), (i, j)
print('OK • montanții, spătarul și centurile spate ating numai prinderile lor')

# Polița, trusa, difuzoarele, scrumiera și capacul de sub bord.
CABIN = {
    963: {964, 965, 981, 419}, 964: {963, 965, 419}, 965: {963, 964}, 981: {963},
    485: {481, 771, 773, 1191}, 210: set(),
}
bad = {}
for i, seats in CABIN.items():
    allowed = {part(j) for j in seats}
    a, b = bounds(part(i))
    for other in objects.values():
        c, d = bounds(other)
        if other == part(i) or other in allowed or (a > d).any() or (c > b).any():
            continue
        hits = tree(part(i)).overlap(tree(other))
        if hits:
            q = np.array([part(i).matrix_world @ part(i).data.vertices[v].co for h, _ in hits for v in part(i).data.polygons[h].vertices])*1000
            bad[i, other.name] = (len(hits), q.min(0).round().tolist(), q.max(0).round().tolist())
assert not bad, '\n'.join(map(str, bad.items()))
print('OK • polița, scrumiera și capacul de sub bord ating numai prinderile lor')

# Torpedoul, articulația cotierei, covorașele și pedalierul: contacte între piesele ansamblului și cu punctele de prindere.
SETS = [
    (range(1149, 1163), {1151: {203}, 1152: {203}, 1154: {203}, 1157: {203}, 1159: {203}}),      # rama deschiderii, tălpile balamalelor, placa de închidere
    ((503, 504, 505), {503: {502}, 504: {502, 1031}, 505: {1031}}),                 # articulația stă în cotieră și în spătar
    ((774, 775, 776, 777), {774: {475}, 775: {475}}),                               # conducta de frână din V8 trece peste mochetă
    (range(916, 924), {916: {925, 1078, 1079}, 917: {925}, 921: {524, 925, 1081}, 922: {771, 778, 925}, 923: {925, 930, 1134}}),
]
bad = {}
for own, seats in SETS:
    for i in own:
        allowed = {part(j) for j in (*own, *seats.get(i, ()))}
        a, b = bounds(part(i))
        for other in objects.values():
            c, d = bounds(other)
            if other in allowed or (a > d).any() or (c > b).any():
                continue
            hits = tree(part(i)).overlap(tree(other))
            if hits:
                q = np.array([part(i).matrix_world @ part(i).data.vertices[v].co for h, _ in hits for v in part(i).data.polygons[h].vertices])*1000
                bad[i, other.name] = (len(hits), q.min(0).round().tolist(), q.max(0).round().tolist())
assert not bad, '\n'.join(map(str, bad.items()))
print('OK • torpedoul, cotiera, covorașele și pedalele ating numai prinderile lor')

# Exteriorul: contacte numai cu piesele prinse, în lista de mai jos.
OUT = {
    139: {1103}, 140: {1103},                                     # capătul bandoului pe marginea pragului
    1084: {78, 1085, 1086, 1087}, 1091: {79, 1092, 1093, 1094},
    149: {74, 148, 150, 1123, 1125}, 150: {146, 148, 149, 1098, 1122, 1124},
    153: {1129, 1131}, 1120: set(), 1121: set(), 1128: set(),
    1127: {1129, 1130, 1131, 1132},
    957: {68, 73, 926, 927, 956},                                # sudate 1099: {956, 1407, 1408},
    137: set(), 138: set(), 141: set(), 142: set(), 143: set(), 144: set(),
    836: {837}, 837: {836, 1200}, 838: {1200}, 840: {841}, 841: {840, 1201}, 842: {1201},
    844: {845}, 845: {844, 1202}, 846: {1202}, 848: {849}, 849: {848, 1203}, 850: {1203},
}
bad = {}
for i, seats in OUT.items():
    allowed = {part(j) for j in seats}
    a, b = bounds(part(i))
    for other in objects.values():
        c, d = bounds(other)
        if other == part(i) or other in allowed or (a > d).any() or (c > b).any():
            continue
        hits = tree(part(i)).overlap(tree(other))
        if hits:
            bad[i, other.name] = len(hits)
assert not bad, '\n'.join(map(str, bad.items()))
print('OK • barele, bandourile, pragurile și mânerele ating numai prinderile lor')

# Verificăm separat porțiunile de chingă. Pliurile cusute ating intenționat banda.
for i,expected in [(404,1),(412,1),(861,2),(866,2),(862,3),(867,3)]:
    obj = part(i)
    pts = np.array([v.co[:] for v in obj.data.vertices])
    faces = np.array([p.vertices[:] for p in obj.data.polygons
                      if i>800 or obj.data.materials[p.material_index].name=='Chingă centură'])
    vertices,idx = np.unique(pts[faces].reshape(-1,3),axis=0,return_inverse=True)
    faces = idx.reshape(-1,3)
    near = [[] for _ in vertices]
    for k,face in enumerate(faces):
        for v in face:
            near[v].append(k)
    unused = set(range(len(faces)))
    count = 0
    while unused:
        group = [unused.pop()]
        for k in group:
            for v in faces[k]:
                for j in near[v]:
                    if j in unused:
                        unused.remove(j)
                        group.append(j)
        tris = faces[group]
        bvh = BVHTree.FromPolygons(vertices.tolist(),tris.tolist(),all_triangles=True)
        for a,b in bvh.overlap(bvh):
            if a<b:
                assert set(tris[a]) & set(tris[b]),(i,a,b)
        count += 1
    assert count==expected,(i,count)
print('OK • fără autointersecții în chingi și ornamentele montanților')

# Încălzirea și ventilația: piesele instalației se ating între ele, iar cu vecinii numai în punctele de mai jos.
AIR = {
    362: {1221}, 363: set(), 364: {1221, 925}, 365: {929, 925, 927}, 372: set(), 374: set(),
    375: set(), 378: set(), 379: set(), 380: set(), 369: set(), 370: {925, 930},
    371: set(), 376: set(), 377: set(), 381: set(), 366: {1198, 1221}, 367: {925},
    368: {1198}, 373: set(), 669: {802, 930}, 670: {793}, 671: {925, 930}, 448: {929},
    449: {211}, 450: set(), 451: set(), 452: {211}, 493: {185, 203, 270}, 453: {771, 773},
    454: {771, 773}, 455: {771, 773}, 443: {500}, 444: set(), 445: set(), 446: {44},
    486: {481, 771, 773, 1036}, 487: {480, 481, 495, 771, 773, 1191}, 488: {481, 771, 773, 1183}, 489: {480, 481, 495, 771, 773, 1191},
}
bad = {}
own = {part(i) for i in AIR}
for i, seats in AIR.items():
    allowed = own | {part(j) for j in seats}
    a, b = bounds(part(i))
    for other in objects.values():
        c, d = bounds(other)
        if other in allowed or (a > d).any() or (c > b).any():
            continue
        hits = tree(part(i)).overlap(tree(other))
        if hits:
            q = np.array([part(i).matrix_world @ part(i).data.vertices[v].co for h, _ in hits for v in part(i).data.polygons[h].vertices])*1000
            bad[i, other.name] = (len(hits), q.min(0).round().tolist(), q.max(0).round().tolist())
assert not bad, '\n'.join(map(str, bad.items()))
print('OK • încălzirea, ventilatorul, conductele, comenzile și căptușelile ating numai prinderile lor')

# Compartimentul motor: piesele din V45 ating numai prinderile și racordurile lor.
# Atingerile de sub 3 mm rămase după înclinarea motorului au fost măsurate; tablele 64–71 sunt sudate pe lonjeroanele 68 și 73.
BAY = {
    1078: {925, 916, 1079, 1080, 1082}, 1079: {925, 916, 1078}, 1080: {472, 1081, 66, 1078}, 1081: {921, 925, 932, 1080}, 472: {473, 1080, 1192}, 473: {64, 65, 66, 68, 71, 1192, 1204, 472, 474, 475},
    1192: {472, 473, 475, 1193, 1195, 1197}, 1193: {1192, 1196}, 1194: set(), 1195: {1192, 68}, 1196: {545, 1061, 1193, 1082, 542}, 1197: {64, 1192},
    542: {288, 544, 545, 546, 1196}, 543: set(), 544: {542}, 545: {288, 1196, 542}, 546: {542},
    983: {65, 288, 984, 985}, 984: {983, 985, 288}, 985: {288, 819, 983, 984}, 288: {545, 932, 983, 984, 985, 542, 287},
    # Cablajul 427 și furtunele 1010 trec prin capătul din față al panoului și în V44.
    64: {65, 68, 427, 77, 1197}, 69: {70, 73, 427, 76, 1008, 1010}, 65: {64, 288, 66, 68, 427, 45, 983, 87, 89, 474, 985, 95}, 70: {35, 69, 166, 71, 933, 73, 474, 1010, 90, 92},
    66: {1056, 65, 1057, 67, 68, 1058, 1059, 1060, 49, 1080, 473, 93, 1055}, 71: {932, 70, 39, 72, 73, 1065, 1066, 1067, 1068, 1069, 1070, 473},
    49: {50, 66, 1396}, 39: {932, 933, 71, 40, 1387}, 50: {49, 1396}, 40: {39, 1387},
    1061: {1059, 1082, 1196}, 1071: {1069}, 36: {34}, 46: {44},
    # Capătul vechi al cablului 164 la electromotor și capacul 798 cu vecinii lui sunt ca în V44; cadrul 166 stă pe marginea scutului 1046.
    163: {164, 165, 166}, 164: {163, 932, 616, 385}, 165: {163, 932, 166}, 166: {163, 932, 165, 1046}, 932: {288, 930, 164, 165, 933, 71, 39, 1081},
    933: {930, 932, 70, 39, 1010, 821, 343, 1082, 925}, 798: {800, 801, 803, 1411, 651, 1277, 815, 816, 1298, 1272, 1273, 284, 797, 799}, 799: {798},
    # Conducta scurtă a filtrului intră în pompa 814, furtunul crem în returul 816. Flanșele la chiulasă 797, bujiile 819, alternatorul 0 cu suportul 827, placa 828, carcasa distribuției 801 și cuplajele la tobă 1230/1231 sunt cele vechi.
    657: {653, 655, 800}, 800: {289, 657, 818, 798, 287}, 820: {653, 655, 1135, 1137, 818, 819, 1274, 797}, 821: {0, 933, 1230, 1231, 822, 827, 828, 797}, 651: {284, 798, 814, 816, 1082}, 975: {803, 1358},
    # Carcasa distribuției 801 îmbracă pinioanele, lanțul, patinele și arborii, ca în V44.
    # Termostatul 1348 stă în corpul 803, turnat lipit de carcasa distribuției.
    803: {801, 1348, 968, 975, 1207, 1274, 797, 798}, 967: {1344, 801, 1082, 1297}, 968: {1221, 801, 803, 969, 817, 658, 818, 1082}, 1082: {651, 933, 967, 968, 969, 1078, 1196},   # atingerea cu ramificația 969, la x -1140, este din V44
    1411: {801, 1412, 823, 1298, 1207, 798}, 1412: {1411}, 1348: {801, 802, 803}, 986: {822, 284, 797, 798},
    # Cablul senzorului 1008 trece lângă aripă prin același loc ca furtunele 1010.
    1204: {1006, 1205, 1206, 1207, 473}, 1205: {1204}, 1206: {1204, 1207}, 1207: {803, 972, 976, 1204, 1206, 1411}, 1101: {348, 716, 718, 1170, 1171},
    1006: {1007, 1008, 1009, 1010, 1204}, 1007: {1006}, 1008: {69, 1006, 1010}, 1009: {1006, 1010},
    656: {653, 654}, 654: {656, 653, 655}, 655: {653, 654, 657, 820}, 658: {968, 1310},
    # Injecția și accelerația: piulițele pe injectoare și pe racordurile pompei, conductele în coliere și în clema albă.
    # Capătul vechi al trunchiului 284 prin peretele 925 și ramificația 287 la electromotorul 613/617 sunt ca în V44.
    284: {285, 651, 287, 289, 798, 925, 986}, 287: {164, 284, 288, 385, 613, 616, 617, 826}, 289: {800, 284, 822}, 384: {1354, 1355, 1356, 383}, 1356: {384}, 814: {651, 810, 1340}, 824: {825}, 825: {824},
    817: {818, 811, 1310, 815}, 1310: {1316, 817, 658, 818, 1332, 1305}, 1316: {1334, 818, 1310, 1311}, 1322: {818, 1317, 1336}, 1328: {818, 1323, 1338},
    818: {800, 1316, 968, 1322, 1328, 817, 820, 1310}, 816: {651, 798, 815, 1305, 1311, 1317, 1323},
    806: {805}, 972: {971, 156, 1207}, 823: {793, 827, 1411},
    # Agregatele: axul, fulia și înfășurările stau în carcasă, limbile suportului între urechi, corpul pompei pe talpa rezervorului.
    # Șuruburile vechi ale pompei de apă 802 ating lanțul 1299, iar capătul din spate al returului 400 atinge furtunul 398, ca în V44.
    0: {1, 2, 3, 4, 827, 1350, 1351, 1352, 1353}, 1: {0, 808, 1353}, 2: {0}, 3: {0, 5}, 4: {0, 5}, 5: {3, 4, 6}, 827: {0, 793, 802}, 1350: {0, 1351},
    383: {384, 395, 801, 1354, 1355}, 1354: {384, 808, 383}, 395: {383, 396}, 400: {384, 393, 398, 399}, 802: {801, 1345, 1346, 1347, 1348, 976, 1299, 827, 669},
    1116: {793, 1117, 1164}, 1117: {290, 1116},
    # Radiatorul, traversa și peretele central: miezul, tampoanele, consolele și încuietoarea sunt cele vechi.
    971: {972, 973, 974, 1172, 1174, 1357, 1358}, 972: {971, 1207}, 974: {971}, 1170: {94, 715, 716, 718, 1101, 1171, 1173}, 95: {65, 94, 348},
    1134: {923, 930, 1135, 1136}, 1135: {820, 1134, 1136}, 1136: {1134, 1135, 1137}, 1137: {1136, 820}, 1138: {1139, 805, 812},
}
def component(i):
    """Obiectul unui nod al cărui ansamblu nu are ID-uri consecutive, după numele componentei."""
    if i in target:
        return target[i]
    found = [o for n, o in objects.items() if n.startswith(rows[i][2]+' · ') and (n.endswith(rows[i][3]) or len(n.encode()) > 58 and rows[i][3][:14] in n)]
    return found[0] if len(found) == 1 else part(i)


bad = {}
for i, seats in BAY.items():
    allowed = {component(j) for j in seats}
    a, b = bounds(component(i))
    for other in objects.values():
        c, d = bounds(other)
        if other == component(i) or other in allowed or (a > d).any() or (c > b).any():
            continue
        hits = tree(component(i)).overlap(tree(other))
        if hits:
            bad[i, other.name] = len(hits)
assert not bad, '\n'.join(map(str, bad.items()))
print('OK • compartimentul motor: frânele, agregatele, suporții motorului, unitatea ABS, cutia de siguranțe, releul, filtrul, turnurile, bateria și capacul motorului ating numai prinderile lor')

# Mecanismele V46: fiecare piesă atinge numai prinderile ei, pe ambele părți.
LEFT = {
    # Suporții elastici ai macaralei sunt prinși în tabla interioară, iar cornierul urcă prin fanta de sub geam.
    753: {754, 756, 1201}, 754: {753, 755}, 755: {754, 1201}, 756: {753, 757}, 757: {756},
    765: {766, 767, 768, 1203}, 766: {765, 1203}, 767: {765}, 768: {765, 769}, 769: {768, 1203},
    # Balamalele: pe stâlp, pe ușă; garnitura ușii din spate nu le mai atinge.
    113: {114, 311, 1201}, 114: {112, 113, 311, 1201}, 115: {116, 1201}, 116: {112, 115, 1201},
    125: {126, 308}, 126: {125, 1203}, 127: {128, 308, 1203}, 128: {127}, 129: {308, 312, 1203},
    # Broaștele stau între tabla interioară și cea exterioară; tijele se prind de pârghii și ies prin buton.
    254: {117, 255, 256, 257, 1201}, 255: {254, 1201}, 256: {254, 885, 1201}, 257: {254}, 258: {310},
    265: {266, 267, 1203}, 266: {265, 896, 1203}, 267: {265, 1203}, 268: {307, 1203}, 310: {258, 268, 307, 308, 311, 312},
    87: {65, 88}, 88: {87}, 89: {65}, 97: {98, 323, 324}, 98: {97}, 99: {324},
}
OTHER = {**{l: r for l, r in zip(range(753, 758), range(747, 752))}, **{l: r for l, r in zip(range(765, 770), range(759, 764))}, **{l: l-7 for l in range(112, 118)},
         **{l: l-6 for l in range(125, 130)}, **{l: l-6 for l in range(254, 259)}, **{l: l-5 for l in range(265, 269)}, 885: 879, 896: 890, 1201: 1200, 1203: 1202,
         307: 299, 308: 300, 310: 302, 311: 303, 312: 304, 87: 90, 88: 91, 89: 92, 65: 70, 97: 100, 98: 101, 99: 102, 323: 323, 324: 324}
MECH = {**LEFT, **{OTHER[i]: {OTHER[j] for j in seats} for i, seats in LEFT.items()}, 94: {1170}, 323: {97, 100, 324}, 1223: {874, 1224}, 1224: {1223}}
bad = {}
for i, seats in MECH.items():
    allowed = {component(j) for j in seats}
    a, b = bounds(component(i))
    for other in objects.values():
        c, d = bounds(other)
        if other == component(i) or other in allowed or (a > d).any() or (c > b).any():
            continue
        hits = tree(component(i)).overlap(tree(other))
        if hits:
            q = np.array([component(i).matrix_world @ component(i).data.vertices[v].co for h, _ in hits for v in component(i).data.polygons[h].vertices])*1000
            bad[i, other.name] = (len(hits), q.min(0).round().tolist(), q.max(0).round().tolist())
assert not bad, '\n'.join(map(str, bad.items()))
print('OK • macaralele, balamalele, opritoarele, broaștele, capota și portbagajul ating numai prinderile lor')

# Direcția: fiecare piesă atinge numai piesele cu care se îmbină (șuruburi în filet, bolțuri în ochi, furtunuri pe racorduri).
STEER = {
    168: {68}, 169: set(), 170: {171, 182}, 171: {170, 385}, 172: set(), 173: {73}, 174: set(), 175: {177}, 176: {385}, 177: {175, 691},
    178: set(), 179: {181}, 180: set(), 181: {179, 679}, 182: {170, 183}, 183: {182, 1166}, 1405: set(), 1406: set(), 1164: {68, 73, 675, 687, 1165}, 1165: {68, 73, 1164, 1166},
    385: {171, 176, 386, 387, 389, 390, 392, 393}, 386: {385}, 387: {385}, 388: set(), 389: {385}, 390: {385}, 391: set(), 392: {385, 397}, 393: {385, 398},
    394: {436}, 397: {392, 396}, 398: {393, 399}, 429: {203, 1215, 1217}, 430: {203}, 431: {1212}, 432: set(), 433: {434}, 434: {433, 435, 436},
    435: {434, 925}, 436: {394, 434}, 1212: {431}, 1217: {429, 1218, 1220, 1221}, 1218: {209, 1217}, 1219: set(), 273: set(), 359: set(), 360: set(),
}
names = {i: component(i) for i in {*STEER, *(j for seats in STEER.values() for j in seats)}}
trees = {}
for i, seats in STEER.items():
    allowed = {names[j].name for j in seats}
    a, b = bounds(names[i])
    for other in objects.values():
        c, d = bounds(other)
        if other == names[i] or other.name in allowed or (a > d).any() or (c > b).any():
            continue
        for o in (names[i], other):
            if o.name not in trees:
                trees[o.name] = tree(o)
        hits = trees[names[i].name].overlap(trees[other.name])
        assert not hits, (i, other.name, len(hits))
print('OK • direcția: caseta, levierele, coloana și contactul ating numai piesele cu care se îmbină')


# Luminile și masca V47: contacte numai cu piesele în care sunt prinse sau pe care se sprijină.
LIGHTS = {
    # Sticla stă în carcasă pe garnitură.
    635: {636, 637}, 636: {635, 637}, 637: {635, 636, 638, 639, 640, 641, 643, 644, 645, 427, 642, 1358}, 638: {637, 640, 642}, 639: {637, 641}, 640: {637, 638, 642, 643}, 641: {637, 639, 643}, 642: {637, 638, 640},
    643: {637, 640, 641, 645}, 644: {637, 638, 639, 645}, 645: {637, 643, 644}, 646: {647, 648}, 647: {646, 648, 77}, 648: {646, 647}, 649: {709},
    1091: {79, 1092, 1093, 1094}, 1092: {79, 1091, 1093, 1109}, 1093: {79, 1091, 1092, 1094, 1096}, 1094: {1091, 1093, 1095, 277}, 1095: {1094}, 1096: {1093},
}
MATE = {**{i: i-16 for i in range(635, 650)}, **{i: i-7 for i in range(1091, 1097)}, 77: 76, 79: 78, 709: 709, 427: 427, 1109: 1109, 277: 277, 1358: 1358}
LIGHTS = {**LIGHTS, **{MATE[i]: {MATE[j] for j in seats} for i, seats in LIGHTS.items()},
          710: {709, 711, 712, 713}, 711: {709, 710}, 712: {709, 710}, 713: {709, 710}, 744: {275, 874}, 745: {275, 874}, 426: {1171, 427}, 277: {1094, 1087, 275},
          427: {637, 621, 426, 65}, 1171: {426, 1101, 1170, 95, 1172}}              # pe 65 stă piciorul clemei cablajului 427
bad = {}
for i, seats in LIGHTS.items():
    allowed = {component(j).name for j in seats}
    a, b = bounds(component(i))
    for other in objects.values():
        c, d = bounds(other)
        if other == component(i) or other.name in allowed or (a > d).any() or (c > b).any():
            continue
        hits = tree(component(i)).overlap(tree(other))
        if hits:
            q = np.array([component(i).matrix_world @ component(i).data.vertices[v].co for h, _ in hits for v in component(i).data.polygons[h].vertices])*1000
            bad[i, other.name] = (len(hits), q.min(0).round().tolist(), q.max(0).round().tolist())
assert not bad, '\n'.join(map(str, bad.items()))
print('OK • farurile, semnalizatoarele, masca, stopurile, lămpile de număr și claxoanele ating numai prinderile lor')


# Piesele ascunse din V48: fiecare atinge numai piesele de care se prinde sau pe care se sprijină. Perechile au fost verificate pe rând, în secțiuni.
UNDER = {
    8: {10, 1238}, 9: set(), 10: {8}, 17: {20}, 18: {20, 522}, 19: {529}, 20: {17, 18, 21, 22}, 21: {20}, 27: {22, 24, 28, 29, 30}, 28: {27, 573, 575}, 29: {27, 573}, 30: {27, 573}, 34: {35, 36, 37, 38, 677, 679,
    1387, 1389}, 35: {34, 677, 679}, 36: {34}, 37: {34, 38}, 38: {34, 37}, 44: {45, 46, 47, 48, 689, 691, 1396, 1398}, 45: {44, 689, 691}, 46: {44}, 47: {44, 48}, 48: {44, 47}, 52: {53}, 53: {52, 54}, 54: {53, 55,
    56, 219, 1105, 1390, 1393}, 55: {54, 219}, 56: {54, 1113, 1390}, 58: {59}, 59: {58, 60}, 60: {59, 61, 62, 235, 1107, 1399, 1402}, 61: {60, 235}, 62: {60, 1113, 1399}, 80: {81, 83, 270, 773, 1191}, 81: {80, 520,
    521}, 155: {156, 157}, 156: {68, 73, 155}, 157: {155, 673, 685}, 159: {160}, 160: {159}, 161: set(), 174: set(), 175: {177}, 176: {385}, 177: {175, 691}, 178: set(), 179: {181}, 180: set(), 181: {179, 679},
    216: {218, 219, 220, 222, 224, 226, 227, 228, 229, 603, 1364}, 217: {601, 945, 947, 1364}, 218: {216, 220, 1395}, 219: {54, 55, 216, 220, 221, 292}, 220: {216, 218, 219, 1395}, 221: {219, 292}, 222: {216, 223,
    292}, 223: {222, 292}, 224: {216, 225, 292}, 225: {224, 292}, 226: {216, 227, 292}, 227: {216, 226, 292}, 228: {216, 229, 292}, 229: {216, 228, 292}, 230: set(), 232: {234, 235, 236, 238, 240, 242, 243, 244,
    245, 609, 1378}, 233: {607, 952, 954, 1378}, 234: {232, 236, 1404}, 235: {60, 61, 232, 236, 237, 292}, 236: {232, 234, 235, 1404}, 237: {235, 292}, 238: {232, 239, 292}, 239: {238, 292}, 240: {232, 241, 292},
    241: {240, 292}, 242: {232, 243, 292}, 243: {232, 242, 292}, 244: {232, 245, 292}, 245: {232, 244, 292}, 246: set(), 287: {284, 616, 617, 826}, 292: {219, 221, 222, 223, 224, 225, 226, 227, 228, 229, 235, 237,
    238, 239, 240, 241, 242, 243, 244, 245, 293, 294, 295, 296, 568, 570, 1147}, 293: {292, 568}, 294: {292, 568, 570}, 295: {131, 292, 1103, 1104, 1112}, 296: {292, 1112, 1113}, 349: {350, 351, 354}, 351: {349,
    352, 353}, 354: {349, 355, 356}, 357: set(), 457: {459, 463, 464, 466, 467, 468}, 458: {460, 463, 464, 466, 467, 470}, 459: {457, 461}, 460: {458, 462}, 461: {459}, 462: {460}, 463: {457, 458, 475}, 464: {457,
    458, 465, 475}, 465: {464}, 474: {473, 584, 593}, 475: {463, 464, 473, 476, 1192}, 476: {475, 477, 1113}, 477: {476, 478}, 478: {477, 603, 609}, 507: set(), 508: {1114}, 509: set(), 515: {517, 523, 525, 793,
    794}, 516: {794}, 517: {515, 518, 519, 523, 527}, 518: {517}, 519: {517, 520, 527, 538, 539, 540, 1233}, 520: {81, 519}, 521: {81}, 522: {18}, 523: {515, 517, 524, 525}, 524: {523, 921, 925}, 525: {515, 523},
    526: set(), 527: {517, 519, 1042}, 528: {529, 535, 538}, 529: {19, 528, 530, 531, 532, 533, 534, 535, 536}, 530: {529, 535, 538}, 531: {529, 538}, 532: {529, 538}, 533: {529, 539}, 534: {529, 537, 538}, 535:
    {528, 529, 530}, 536: {529}, 537: {534, 538}, 538: {519, 528, 530, 531, 532, 534, 537, 539}, 539: {519, 533, 538}, 540: {519}, 568: {292, 293, 294, 569, 570, 571, 572, 1072, 1073, 1074}, 569: {568}, 570: {292,
    294, 568, 571}, 571: {568, 570}, 572: {568}, 573: {28, 29, 30, 574, 575}, 574: {573}, 575: {28, 573, 576}, 579: {580, 943, 950}, 583: {681, 720}, 584: {474, 585, 586, 587, 588, 589, 1363}, 585: {584}, 586:
    {584, 587, 588, 677, 1362, 1363}, 587: {584, 586}, 588: {584, 586, 589}, 589: {584, 588, 1362, 1363}, 590: {1064}, 592: {693, 725}, 593: {474, 594, 595, 596, 597, 598, 1377}, 594: {593}, 595: {593, 596, 597,
    689, 1376, 1377}, 596: {593, 595}, 597: {593, 595, 598}, 598: {593, 597, 1376, 1377}, 599: {1054}, 601: {217, 603, 604}, 602: {1367, 1368, 1369}, 603: {216, 478, 601, 1371}, 604: {601, 1372}, 605: set(), 607:
    {233, 609, 610}, 608: {1381, 1382, 1383}, 609: {232, 478, 607, 1385}, 610: {607, 1386}, 611: set(), 613: {614, 615, 793}, 614: {613}, 615: {613, 616, 617}, 616: {287, 615}, 617: {287, 615}, 660: {482, 661, 662,
    771}, 663: {481, 771, 773, 1191}, 665: {666, 667, 1191}, 666: {665, 960}, 667: {665}, 670: {370, 793}, 673: {157}, 674: set(), 675: {1164, 1166}, 676: {1394}, 677: {34, 35, 586, 678, 679, 680, 682, 683, 1062,
    1063, 1394}, 678: {677, 1394}, 679: {34, 35, 181, 677, 680}, 680: {677, 679}, 681: {583, 682, 1064, 1361}, 682: {677, 681, 683, 1359, 1360}, 683: {677, 682, 1361}, 685: {157}, 686: set(), 687: {1164, 1166},
    688: {1403}, 689: {44, 45, 595, 690, 691, 692, 694, 695, 1052, 1053, 1403}, 690: {689, 1403}, 691: {44, 45, 177, 689, 692}, 692: {689, 691}, 693: {592, 694, 1054, 1375}, 694: {689, 693, 695, 1373, 1374}, 695:
    {689, 694, 1375}, 720: {583, 721, 723}, 721: {720}, 725: {331, 592, 726, 728}, 726: {725}, 730: {335, 731, 733}, 731: {730}, 735: {736, 738}, 736: {735}, 778: {771, 779, 922, 926, 1221}, 793: {515, 613, 670,
    794, 796, 801, 812, 1238, 1239, 1240, 1241, 1242, 1247, 1248, 1253, 1254, 1259, 1260, 1265, 1266, 1271, 1274, 1329}, 794: {515, 516, 793, 795, 1271}, 826: {287, 797}, 828: set(), 926: {771, 773, 778, 925, 931,
    956, 1191}, 942: {943, 944}, 943: {579, 942, 944}, 945: {217, 944, 946, 947}, 946: {945}, 947: {217, 945}, 949: {950, 951}, 950: {579, 949, 951}, 952: {233, 951, 953, 954}, 953: {952}, 954: {233, 952}, 956:
    {773, 926, 927, 957, 960, 961, 1098, 1099}, 957: {68, 73, 956}, 958: {772, 773, 960, 961, 1191, 1407, 1408}, 959: set(), 960: {666, 773, 783, 956, 958, 1048, 1050, 1112, 1118, 1191}, 961: {773, 785, 956, 958,
    1047, 1048, 1050, 1112, 1118, 1191}, 988: {989, 990, 991, 992, 994, 995, 996, 997, 999, 1003, 1004}, 991: {988, 992}, 992: {988, 991}, 995: {988, 994}, 996: {988, 997, 998}, 997: {988, 996}, 999: {988, 1000,
    1001}, 1000: {999}, 1001: {999}, 1002: set(), 1013: {1113, 1114}, 1014: set(), 1015: set(), 1041: {771, 773, 1042, 1043, 1191}, 1042: {527, 1041}, 1043: {481, 771, 1041, 1044}, 1047: {961, 1050}, 1048: {960,
    961, 1050}, 1049: {1050}, 1050: {773, 960, 961, 1047, 1048, 1049, 1114}, 1052: {689, 1053, 1055}, 1053: {689, 1052}, 1054: {599, 693}, 1055: {66, 1052, 1056}, 1056: {1055}, 1062: {677, 1063, 1065}, 1063: {677,
    1062}, 1064: {590, 681}, 1065: {71, 1062, 1066}, 1066: {1065}, 1103: {132, 139, 140, 295, 772, 773, 783, 785, 1104, 1112, 1191}, 1105: {54, 1112, 1393}, 1107: {60, 1112, 1402}, 1111: {1112, 1113}, 1112: {78,
    79, 131, 295, 296, 960, 961, 1103, 1104, 1105, 1107, 1111, 1113, 1114}, 1113: {56, 62, 296, 410, 418, 420, 421, 476, 1013, 1111, 1112, 1114, 1390, 1399}, 1114: {508, 1013, 1050, 1112, 1113}, 1118: {771, 960,
    961, 1191}, 1141: {1142, 1143, 1236}, 1142: {1141, 1147, 1236}, 1143: {1141}, 1144: set(), 1146: {1147, 1232, 1236}, 1147: {292, 1142, 1146}, 1164: {68, 73, 675, 687, 1165}, 1165: {68, 73, 1164, 1166}, 1166:
    {183, 675, 687, 1165}, 1191: {80, 82, 83, 407, 415, 481, 485, 663, 665, 771, 772, 773, 780, 926, 927, 928, 958, 960, 961, 1024, 1036, 1041, 1103, 1118}, 1230: {821, 1231, 1232}, 1232: {1146, 1230}, 1233: {519,
    1234}, 1234: {1233}, 1236: {1141, 1142, 1146}, 1238: {8, 793, 807, 1239, 1246, 1252, 1258, 1264, 1270, 1296}, 1359: {682}, 1360: {682}, 1361: {681, 683}, 1362: {586, 589, 1363}, 1363: {584, 586, 589, 1362},
    1364: {216, 217, 1365, 1366}, 1365: {1364}, 1366: {1364}, 1367: {602}, 1368: {602, 1369}, 1369: {602, 1368}, 1370: set(), 1371: {603}, 1372: {604}, 1373: {694}, 1374: {694}, 1375: {693, 695}, 1376: {595, 598,
    1377}, 1377: {593, 595, 598, 1376}, 1378: {232, 233, 1379, 1380}, 1379: {1378}, 1380: {1378}, 1381: {608}, 1382: {608, 1383}, 1383: {608, 1382}, 1384: set(), 1385: {609}, 1386: {610}, 1387: {34, 39, 1388,
    1389}, 1388: {1387}, 1389: {34, 1387}, 1390: {54, 56, 1113, 1391, 1392}, 1391: {1390}, 1392: {1390}, 1393: {54, 1105}, 1394: {676, 677, 678}, 1395: {218, 220}, 1396: {44, 49, 1397, 1398}, 1397: {1396}, 1398:
    {44, 1396}, 1399: {60, 62, 1113, 1400, 1401}, 1400: {1399}, 1401: {1399}, 1402: {60, 1107}, 1403: {688, 689, 690}, 1404: {234, 236},
}
names = {i: component(i) for i in {*UNDER, *(j for seats in UNDER.values() for j in seats)}}
bad = {}
for i, seats in UNDER.items():
    allowed = {names[j].name for j in seats}
    a, b = bounds(names[i])
    for other in objects.values():
        c, d = bounds(other)
        if other == names[i] or other.name in allowed or (a > d).any() or (c > b).any():
            continue
        hits = tree(names[i]).overlap(tree(other))
        if hits:
            bad[i, other.name] = len(hits)
assert not bad, '\n'.join(map(str, bad.items()))
print('OK •', len(UNDER), 'piese de sub mașină ating numai prinderile lor')
