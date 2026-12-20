"""Secțiuni în mm în axele glTF. Reperele și estimările sunt descrise în docs/V22.md."""
import numpy as np

LABELS = {
    0: 'Șezut cu muchie frontală rotunjită, trei canale și sprijin lateral progresiv',
    2: 'Spătar cu profil lombar, aripi laterale și umeri îngustați',
    5: 'Tetieră cu față concavă, margini rotunjite și tiv lateral',
}
IDS = tuple(base+k for base in (1017, 1029) for k in LABELS)

# Stație X (șezut) sau Y, fața de contact, dos, semilățime, înălțime aripă.
SECTIONS = {
    0: [(-363,421,421,202,0),(-361,440,397,215,1),(-355,461,376,226,2),
        (-343,477,357,235,3),(-324,485,343,241,4),(-295,487,334,244,6),
        (-245,480,328,246,12),(-175,464,323,246,21),(-95,444,319,246,30),
        (-25,428,316,246,31),(35,419,314,246,27),(75,416,314,245,21),
        (104,413,315,242,14),(121,405,318,235,8),(131,390,327,225,3),
        (135,364,364,211,0)],
    2: [(396,145,145,210,0),(402,118,176,226,4),(417,100,196,239,9),
        (446,91,210,246,15),(490,96,224,248,23),(545,108,241,250,33),
        (610,127,261,250,40),(675,152,282,249,42),(740,178,302,246,39),
        (810,204,323,242,33),(874,224,343,237,24),(932,239,361,231,15),
        (987,250,376,226,8),(1020,261,380,222,5),(1044,273,375,213,3),
        (1057,290,362,202,1),(1063,309,344,187,0),(1064,327,327,174,0)],
    5: [(1092,350,350,106,0),(1094,329,369,116,2),(1101,315,385,125,4),
        (1115,308,397,131,7),(1140,306,410,134,10),(1175,313,421,135,13),
        (1210,324,428,135,15),(1243,332,429,134,15),(1270,340,424,130,12),
        (1286,350,414,124,8),(1295,364,402,115,4),(1298,383,383,103,0)]
}


def surface(kind):
    station, face, back, width, wing = np.array(SECTIONS[kind], float).T[:, :, None]
    head = kind == 5
    # Aceleași linii de eșantionare pe dos și față. La capete se unesc fără capace plane.
    grooves = [.84] if head else [0, .34, .68]
    samples = np.r_[np.linspace(0, .9, 37), .93, .96, .98, .993, 1]
    for g in grooves:
        samples = np.r_[samples[abs(samples-g)>.038], g+np.array([-.036,-.018,-.008,0,.008,.018,.036])]
    u = np.unique(np.r_[-samples, samples])[None,:]
    r = abs(u)
    edge = np.sqrt(np.maximum(0, 1-r**(6 if head else 10)))
    relief = r**2 if head else np.exp(-((r-.845)/.129)**2)
    depth = sum(np.exp(-((r-g)/.018)**2) for g in grooves)
    sign = 1 if kind == 0 else -1
    mid = (face+back)/2
    fade = np.minimum(abs(face-back)/70, 1)
    top = mid + edge*((face-back)/2 + sign*(wing*relief - fade*depth*(2 if head else 7)))
    rear_edge = np.sqrt(np.maximum(0, 1-r**24)) if kind == 2 else edge
    bottom = mid + rear_edge*(back-face)/2
    # Retragerea colțurilor menține liniile de tiv continue la trecerea peste muchie.
    t = (station-station[0])/(station[-1]-station[0])
    axis = station + (1-2*t)*r**6*(11 if head else 21)
    z = width*u
    v = np.stack([np.broadcast_to(axis, top.shape), top, z], axis=-1)
    other = v.copy()
    other[:,:,1] = bottom
    if kind != 0:
        v, other = v[:,:,[1,0,2]], other[:,:,[1,0,2]]
    # Contur comun, cu noduri interioare separate pentru dos.
    rows, cols = top.shape
    grid = np.arange(rows*cols).reshape(rows,cols)
    reverse = grid.copy()
    reverse[1:-1,1:-1] = grid.size+np.arange((rows-2)*(cols-2)).reshape(rows-2,cols-2)
    points = np.vstack([v.reshape(-1,3),other[1:-1,1:-1].reshape(-1,3)])
    faces, materials = [], []
    for grid_side in (grid, reverse):
        a,b,c,d = [x.ravel() for x in (grid_side[:-1,:-1],grid_side[:-1,1:],grid_side[1:,1:],grid_side[1:,:-1])]
        # Diagonala intră în interiorul rețelei la fiecare colț.
        flip = np.zeros(len(a), bool)
        flip[[cols-2, -(cols-1)]] = True
        triangles = np.vstack([np.where(flip[:,None],np.c_[a,b,d],np.c_[a,b,c]),
                               np.where(flip[:,None],np.c_[b,c,d],np.c_[c,d,a])])
        if grid_side is reverse:
            triangles = triangles[:,::-1]
        faces.append(triangles)
        distance = np.minimum.reduce([abs(abs((u[0,1:]+u[0,:-1])/2)-g) for g in grooves])
        strip = np.where(distance<.008,192,np.where(distance<.015,193,220))
        materials.append(np.tile(strip if grid_side is grid else np.full_like(strip,220),2*(rows-1)))
    faces = np.vstack(faces)
    a,b,c = points[faces].transpose(1,0,2)
    normal = np.cross(b-a,c-a)
    assert (normal*a).sum()>0
    normals = np.zeros_like(points)
    for indices in faces.T:
        np.add.at(normals,indices,normal/np.linalg.norm(normal,axis=1)[:,None])
    normals /= np.linalg.norm(normals,axis=1)[:,None]
    # Desfășurăm stofa după arcele secțiunilor pentru a evita dungile pe flanc.
    def arc(profile):
        return np.r_[0, np.cumsum(np.linalg.norm(np.diff(profile,axis=0),axis=1))]

    length = arc(v[:,cols//2])
    across = np.array([arc(row) for row in v])
    across -= across[:,cols//2,None]
    mapped = np.stack([.5+across/1240, .85-np.broadcast_to(length[:,None],top.shape)/1240],axis=2)
    uv = np.vstack([mapped.reshape(-1,2),mapped[1:-1,1:-1].reshape(-1,2)])
    return points,normals,faces,np.concatenate(materials),uv


def update(atlas):
    changed = {}
    for kind,label in LABELS.items():
        v,n,f,m,uv = surface(kind)
        for base,center in ((1017,-375),(1029,375)):
            i = base+kind
            parts = atlas.parts(i)
            assert [p['material'] for p in parts] == [220,192,193]
            parts[:] = [atlas.primitive(mat,v+[0,0,center],n,f[m==mat],uv=uv if mat==220 else None)
                        for mat in (220,192,193)]
            changed[i] = label
    return changed
