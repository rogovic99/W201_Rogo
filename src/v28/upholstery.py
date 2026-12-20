"""Tapițerie după scaunul 190 D fotografiat din față, lateral și din spate."""
import numpy as np

# Rapoarte din imaginile frontală și laterală, cu pivotul păstrat la Y 420.
RATIO = .88
DROP = (1064-420)*(1-RATIO)


def height(y):
    return 420+(y-420)*RATIO


LABELS = {
    0: 'Șezut cu patru câmpuri matlasate, margine arcuită și bază retrasă',
    2: 'Spătar cu aripi lombare, umeri trapezoidali și flancuri bleumarin',
    5: 'Tetieră cu secțiune înclinată, ceafă concavă și fețe laterale rotunjite',
}
IDS = tuple(base+k for base in (1017,1029) for k in LABELS)

# Stație, față, dos, semilățime, înălțime sprijin lateral, poziția vipuștii.
SECTIONS = {
    0: [(-366,442,442,201,0,442),(-364,451,434,211,4,442),
        (-359,459,422,222,10,441),(-350,465,406,232,15,440),
        (-335,469,385,239,21,438),(-316,470,359,244,24,435),
        (-295,469,337,246,27,431),(-271,466,326,247,29,427),
        (-225,457,320,247,32,418),(-155,440,317,245,34,402),
        (-90,425,314,241,30,390),(-25,416,314,237,24,383),
        (35,411,315,232,19,379),(76,418,316,233,13,375),
        (107,421,319,228,9,371),(126,412,327,214,5,368),
        (135,364,364,185,0,364)],
    2: [(396,145,145,180,0,145),(402,124,176,191,3,140),
        (417,105,196,205,10,134),(446,92,210,222,25,124),
        (490,98,224,242,48,100),(530,110,236,248,61,89),
        (570,124,249,250,65,91),(610,140,261,249,64,104),
        (675,168,282,245,58,138),(740,191,302,239,48,172),
        (810,212,323,232,34,206),(874,228,343,225,22,233),
        (932,238,361,219,13,252),(987,246,376,214,6,265),
        (1018,252,380,211,3,273),(1037,261,378,206,1,283),
        (1051,274,369,199,0,293),(1060,295,352,188,0,306),
        (1064,311,311,172,0,311)],
    5: [(1074,350,350,107,0,350),(1077,322,375,116,2,332),
        (1085,302,387,123,4,313),(1100,286,391,130,7,296),
        (1125,269,386,135,10,279),(1155,257,375,138,12,265),
        (1185,252,362,138,12,259),(1210,251,350,135,10,260),
        (1230,255,339,130,7,265),(1244,265,327,123,4,277),
        (1252,279,313,115,2,287),(1255,289,289,104,0,289)]
}


def surface(kind):
    station, face, back, width, wing, seam = np.array(SECTIONS[kind],float).T[:,:,None]
    head = kind == 5
    grooves = [] if head else [0,.32,.64]
    samples = np.r_[np.linspace(0,.92,47),.94,.96,.976,.987,.995,.999,1]
    for g in grooves:
        samples = np.r_[samples[abs(samples-g)>.048],g+np.array([-.045,-.022,-.009,-.004,0,.004,.009,.022,.045])]
    u = np.unique(np.r_[-samples,samples])[None,:]
    r = abs(u)
    # Patru câmpuri longitudinale, cu umplutură bombată între cusături.
    fade = np.minimum((abs(face-back)/72),1)
    if head:
        relief = wing*r**2
    else:
        crown = np.where(r<.64,4*np.sin(np.pi*r/.32)**2,0)
        ditch = sum(np.exp(-((r-g)/.024)**2) for g in grooves)
        side = np.exp(-((r-.835)/.137)**2)
        relief = wing*side+fade*(crown-8*ditch)
    sign = 1 if kind==0 else -1
    top = seam+np.sqrt(1-r**12)*(face-seam+sign*relief)
    # Baza șezutului coboară spre interior. Dosul spătarului urmează panoul V28.
    exponent = {0:7,2:32,5:14}[kind]
    bottom = seam+np.sqrt(1-r**exponent)*(back-seam)
    t = (station-station[0])/(station[-1]-station[0])
    pull = {0:38,2:12,5:5}[kind]
    axis = station+(1-2*t)*r**5*pull
    if kind == 0:
        # Muchia de sub coapse urcă la colțuri, curbată și în plan.
        axis += 18*r**2*(1-t)**4
        rise = 16*r**2*(1-t)**5
        top += rise
        bottom += rise
    z = width*u
    v = np.stack([np.broadcast_to(axis,top.shape),top,z],axis=-1)
    other = v.copy()
    other[:,:,1] = bottom
    if kind==0:
        other[:,:,2] *= 1-.105*fade*np.sqrt(1-r**8)
    else:
        v,other = v[:,:,[1,0,2]],other[:,:,[1,0,2]]
    if kind == 2:
        for skin in (v,other):
            skin[:,:,1] = height(skin[:,:,1])
    elif head:
        for skin in (v,other):
            skin[:,:,1] -= DROP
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
        mid = abs((u[0,1:]+u[0,:-1])/2)
        strip = np.full(cols-1,192)
        if grid_side is grid:
            strip[:] = 220
            for g in grooves:
                strip[abs(mid-g)<.009] = 193
                strip[abs(mid-g)<.004] = 192
            strip[mid>.997] = 193
        materials.append(np.tile(strip,2*(rows-1)))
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


def armrest(atlas):
    from solid import loft, mesh, rounded
    # Secțiuni transversale cu prelungire spre prinderea din spătar.
    rings = []
    for x,w,h,z in [(-116,70,46,67),(-114,85,61,67),(-108,94,71,67),
                    (-98,98,76,67),(-72,99,78,67),(40,98,79,67),(88,98,80,67),
                    (118,105,81,71),(143,116,82,77),(167,122,82,80),
                    (189,117,78,80),(200,101,64,80),(204,88,49,80)]:
        yz = rounded(w,h,min(20,h*.4),9)
        rings.append(np.c_[np.full(len(yz),x),620+yz[:,1],z+yz[:,0]])
    v,n,f = mesh(loft(rings),53)
    # Desfășurare independentă a fețelor frontale, superioare și laterale.
    a,b,c = v[f].transpose(1,0,2)
    dominant = abs(np.cross(b-a,c-a)).argmax(axis=1)
    v,n = v[f.ravel()],n[f.ravel()]
    f = np.arange(len(v)).reshape(-1,3)
    axis = dominant.repeat(3)
    uv = .5+np.c_[np.where(axis==0,v[:,2]-70,v[:,0]),
                   np.where(axis==1,v[:,2]-70,620-v[:,1])]/1240
    atlas.parts(502)[:] = [atlas.primitive(220,v,n,f,uv=uv)]


def update(atlas):
    armrest(atlas)
    changed = {502:'Cotieră rotunjită cu racord lărgit spre axul spătarului'}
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
