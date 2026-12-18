"""Învelișuri Sacco. Secțiuni în mm, în ordinea X longitudinal, Y înălțime, Z lateral."""
import numpy as np
from corner import joint


def curve(x, pairs):
    return np.interp(x, *zip(*pairs))


def seams(y):
    # Axele rosturilor comune, extrase din secțiuni orizontale V16.
    a = curve(y, [(235,-804),(300,-808),(380,-821),(460,-839),(490,-847),(515,-858),(545,-863)])
    b = curve(y, [(235,213),(300,209),(380,196),(460,183),(515,174),(545,169)])
    c = curve(y, [(235,829),(309,832),(340,842),(380,856),(420,870),(460,887),(515,911),(545,915)])
    return a, b, c


def bounds(kind, y):
    a, b, c = seams(y)
    if kind == 'față':
        return curve(y, [(235,-1101),(300,-1105),(380,-1121),(460,-1141),(515,-1159),(540,-1119)]), a-2
    if kind == 'ușa1':
        return a+2, b-2
    if kind == 'ușa2':
        return b+2, c-2
    if kind == 'arc':
        return c+2, c+16
    if kind == 'coadă':
        return (curve(y, [(245,1574),(300,1564),(380,1546),(460,1517),(515,1495),(547,1518)]),
                curve(y, [(245,1946),(340,1971),(420,1968),(530,1975),(547,1975)]))
    raise ValueError(kind)


def lateral(x):
    return curve(x, [(-1159,823),(-1080,823),(-900,835),(-850,836),(-750,831),
                     (-500,834),(0,837),(300,838),(510,839),(790,837),(930,834)])


def door_grid(kind):
    # Decroș inferior și buză superioară. Cota de sus urmărește linia centurii.
    levels = [(235,-27),(236,-17),(237,-13),(239,-11),(244,-10),(260,-7),
              (286,-2),(300,1),(303,1.3),(305,1),(307,-1),(309,-6),(311,-9),
              (314,-10),(323,-10),(345,-9),(380,-7),(410,-5.5),(445,-3.5),
              (480,-1.5),(500,-.4),(505,0),(506,1),(507,4),(508,6),(510,7),
              (515,7),(522,6.6),(525,6),(526,5),(527,3),(528,-3)]
    rows = []
    cols = {'față':24, 'ușa1':60, 'ușa2':44, 'arc':5}[kind]
    for h, depth in levels:
        if kind == 'arc' and h < 311:
            continue
        x = np.linspace(*bounds(kind, h), cols)
        for _ in range(4):
            rise = curve(x, [(-1110,0),(-850,2),(-500,5),(0,10),(510,13),(930,15)])
            y = h + rise*np.clip((h-410)/95, 0, 1)
            lo, hi = bounds(kind, y)
            x = lo + np.linspace(0, 1, cols)*(hi-lo)
        z = lateral(x)+depth
        # Fața tablei ușilor V16 urcă sub profil de la Y=498 mm.
        if kind in ('ușa1','ușa2'):
            outer = curve(x, [(-861,835),(-750,830),(-500,833),(0,835),(300,836),(790,836),(930,834)])
            z = np.maximum(z, outer + curve(h, [(445,-10),(480,3.8),(500,4.6),(527,4.6),(528,4)]))
            z += curve(h, [(480,0),(505,1.3),(508,1.3),(515,1),(525,1),(528,0)])
        if kind == 'arc':
            z += 4 + 5*np.clip((h-515)/10,0,1)
        if kind == 'față':
            y -= 7*np.clip((260-h)/25, 0, 1)
            # Buza interioară din nodul 957 rămâne sub panou.
            x += 6*(1-np.linspace(0,1,cols))
            z = np.maximum(z, curve(h, [(235,829),(240,830),(260,830),(300,828),(314,815)]))
            z = np.maximum(z, lateral(x)+curve(h, [(480,-2),(497,4),(527,5),(528,4)]))
            z = np.maximum(z, curve(x, [(-1130,837),(-1090,830),(-1060,790)]))
        rows.append(np.column_stack((x, y, z)))
    return np.array(rows)


def tail_grid():
    # Decupajul roții și racordul îngust care continuă deasupra barei.
    rows = []
    for h, relief in [(245,-30),(248,-26),(255,-22),(275,-16),(300,-10),(340,-4),
                      (380,-1),(420,0),(460,0),(490,0),(519,0),(525,0),(527,2),
                      (529,14),(531,20),(533,21),(538,21),(544,21),(546,20),(547,16)]:
        lo, hi = bounds('coadă', h)
        x = np.linspace(lo, hi, 36)
        y = h + (x-lo)/(hi-lo)*max(0, 1-(h-245)/120)*55
        x += (joint(y)-2.5-hi)*np.linspace(0,1,len(x))
        z = curve(x, [(1490,819),(1550,804),(1650,783),(1800,758),(1950,735),(1975,731)])
        y += 7*np.clip((300-h)/55,0,1)*np.clip((1750-x)/100,0,1)
        z += 7*np.clip((1610-x)/50,0,1)*np.clip((500-h)/60,0,1)
        ledge = curve(x, [(1490,526),(1600,526),(1800,528),(1900,530),(1975,532)])
        y += (ledge-531)*np.clip((h-519)/8,0,1)
        y -= (ledge-531)*np.clip((h-533)/14,0,1)
        z += relief + curve(h, [(245,5),(300,5),(420,4),(519,4),(525,4),(527,4),(529,9),(531,9),(547,8)])
        z += curve(x, [(1500,8),(1550,7),(1650,5),(1800,0)])
        # Buza anterioară se întoarce spre pasaj, peste peretele 1112.
        # Urmărim muchia exterioară a bordurii 1110, fără a dubla relieful ei.
        if h >= 525:
            cap = curve(x, [(1490,826),(1515,835),(1530,835),(1550,831),
                            (1600,821),(1650,811),(1700,801),(1800,785),
                            (1900,769),(1975,758)])
            cap += curve(h, [(525,-10),(527,-6),(529,-1),(533,1),(544,1),(547,-.4)])
            z = np.minimum(z,cap)
        edge = curve(h, [(245,1571),(300,1561),(340,1551),(380,1543),(420,1528),
                         (460,1513),(490,1500),(519,1491),(529,1493),(538,1491),(547,1487)])
        # Trei secțiuni scurte rotunjesc capătul. Grosimea este deja în shell.
        x[0] = max(edge+6,min(x[0],edge+12))
        end_z = curve(h, [(245,797),(260,803),(300,811),(340,816.5),(380,820),
                         (420,822),(460,823),(519,825),(527,828),(540,829),(547,829)])
        z[0] = max(z[0],end_z+1.5)
        rounded = [(edge,y[0],end_z),(edge+1.2,y[0],end_z+1.3),
                   (edge+3.4,y[0],end_z+.65*(z[0]-end_z))]
        rows.append(np.vstack([rounded,np.column_stack((x, y, z))]))
    # Racord superior până la tabla aripii, peste muchia piesei 1110.
    rim = rows[-1].copy()
    rim[:,1] += 1.8
    rim[:,2] = curve(rim[:,0], [(1487,829),(1495,828),(1500,824),(1510,819),(1520,816),
                               (1550,810),(1600,800),(1650,790),(1700,781),
                               (1800,764),(1900,749),(1975,737)])
    rows.append(rim)
    return np.array(rows)


def tip_grid():
    rows = []
    for h, d in [(533,-2),(535,0),(540,0),(545,0),(546,-1),(547,-5)]:
        x = np.linspace(1975.5, 2149-abs(h-543)*.4, 17)
        z = curve(x, [(1975,752),(2010,746),(2075,728),(2117,710),(2149,690)])
        y = h+curve(x, [(1975,0),(2100,4),(2149,4)])*(547-h)/14
        rows.append(np.column_stack((x, y, z+d+9)))
    return np.array(rows)


def sill_grid():
    # Profil continuu inclus anterior în ambele uși. Capetele urmează pasajele.
    rows = []
    for y, dz in [(160,-24),(162,-19),(166,-17),(176,-14),(190,-10),(205,-6),
                  (220,-2),(226,0),(229,0),(230,-1),(231,-4),(232,-14),(233,-32)]:
        x = np.linspace(-801+(y-160)*.11, 812+(y-160)*.21, 84)
        z = curve(x, [(-801,818),(-500,822),(0,825),(400,824),(790,821),(828,820)])
        # Conturul inferior urmează podeaua V16 (960/961) și traversa 958.
        foot = curve(x, [(-801,180),(-743,183),(-465,193),(-129,197),(210,200),
                         (306,196),(475,189),(649,174),(718,167),(759,163),(812,163)])
        height = foot + (y-160)*(226-foot)/66 if y < 226 else np.full_like(x,y)
        skin = curve(x, [(-801,802),(-465,807),(0,809),(245,810),(475,812),
                         (649,811),(759,808),(812,807)])
        lower = skin + curve(y, [(160,1),(162,3),(166,4),(176,6),(205,7),(226,8)])
        face = np.maximum(z+dz, lower) if y<226 else z+dz
        face += curve(x, [(760,0),(790,5),(828,6)])*np.clip((231-y)/6,0,1)
        rows.append(np.column_stack((x, height, face)))
    return np.array(rows)


def shell(grid, thickness=3):
    """Închide fața și dosul pe întreg conturul, inclusiv la capete."""
    h, w, _ = grid.shape
    # Retururi laterale scurte pe muchiile libere.
    grid[:,[0,-1],2] -= .7
    front = grid.reshape(-1,3)
    q = len(front)
    faces = []
    for j in range(h-1):
        for k in range(w-1):
            a = j*w+k
            faces.extend([(a,a+1,a+w+1), (a,a+w+1,a+w)])
    faces += [(a+q,c+q,b+q) for a,b,c in faces]
    edges = [*range(w), *range(2*w-1,q,w), *range(q-2,q-w-1,-1), *range(q-2*w,0,-w)]
    for a,b in zip(edges, edges[1:]+edges[:1]):
        faces.extend([(b,a,a+q),(b,a+q,b+q)])
    return np.vstack([front, front-[0,0,thickness]]), np.array(faces)


def panel(i):
    key = i if i%2 else i-1
    grids = {137:lambda:[door_grid('față')], 139:lambda:[door_grid('arc'),tail_grid(),tip_grid()],
             141:lambda:[door_grid('ușa1')], 143:lambda:[door_grid('ușa2')], 1407:lambda:[sill_grid()]}
    vv, ff = [], []
    offset = 0
    for grid in grids[key]():
        v, f = shell(grid)
        vv.append(v)
        ff.append(f+offset)
        offset += len(v)
    v, f = np.vstack(vv), np.vstack(ff)
    if i%2:
        v[:,2] *= -1
        f = f[:,::-1]
    a,b,c = v[f].transpose(1,0,2)
    normals = np.zeros_like(v)
    cross = np.cross(b-a,c-a)
    cross /= np.linalg.norm(cross, axis=1)[:,None]
    for k in range(3):
        np.add.at(normals, f[:,k], cross)
    normals /= np.linalg.norm(normals, axis=1)[:,None]
    return v/1000, normals, f
