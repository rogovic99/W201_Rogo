"""Pasajele centurilor din montanții B. Toate măsurile sunt estimări în mm glTF."""
import numpy as np
from manifold3d import CrossSection, triangulate
from solid import mesh, rounded, cylinder
from profiles import rim, packed

LABELS = {}
for pillar,trim,ring,side in [(308,861,864,'stânga'),(300,866,869,'dreapta')]:
    LABELS[pillar] = f'Montant B {side} cu deschideri pentru chingă și pivot'
    LABELS[trim] = f'Ornament superior {side} cu fereastră pentru reglajul centurii'
    LABELS[ring] = f'Ramă {side} cu placă de reglaj, priză și fantă de trecere. Inel spate păstrat'


def sheet(atlas,i):
    """Decupăm numai pielea interioară. La plafon există două volume cu muchie comună."""
    p, = atlas.parts(i)
    v,n,f,c,_ = atlas.data_of(p)
    slots = CrossSection([rounded(55,20,6)+[218,1029]])
    slots += CrossSection.circle(7.5,40).translate([216,1074])
    attrs = np.c_[v,n,c]
    kept,patch = [],[]
    for face in f:
        tri = v[face]
        center = tri.mean(0)
        depth = abs(center[2])+.395*(center[1]-1040)
        if not (1010<center[1]<1098 and depth<581 and 185<center[0]<254):
            kept.append(face)
            continue
        basis = np.c_[tri[:,:2],np.ones(3)]
        direction = 1 if np.linalg.det(basis)>0 else -1
        contours = (CrossSection([tri[::direction,:2]])-slots).to_polygons()
        if contours:
            xy = np.vstack(contours)
            weights = np.c_[xy,np.ones(len(xy))] @ np.linalg.inv(basis)
            patch.extend((weights @ attrs[face])[triangulate(contours)[:,::direction]])
    extra = np.vstack(patch)
    extra[:,3:6] /= np.linalg.norm(extra[:,3:6],axis=1)[:,None]
    data = np.vstack([attrs,extra])
    faces = np.vstack([kept,len(v)+np.arange(len(extra)).reshape(-1,3)])
    # Rebord al deschiderii spre interiorul montantului și două scaune pentru șină.
    lip = rim(59,24,8,2.4)-rim(55,20,6,6)
    supports = [rim(22,15,3,29).translate([216,h,14]) for h in (1053,1112)]
    sign = 1 if i==308 else -1
    def inner(s):
        return s.transform([[1,0,0,0],[0,1,0,0],[0,-.395*sign,sign,988*sign]])
    v2,n2,f2 = packed({15:[inner(lip.translate([218,1029,0])),*map(inner,supports)]})[15]
    atlas.parts(i)[:] = [atlas.primitive(p['material'],data[:,:3],data[:,3:6],faces,data[:,6:]),
                          atlas.primitive(p['material'],v2,n2,f2)]


def trim_window(atlas,i,side):
    p, = atlas.parts(i)
    v,n,f,c,_ = atlas.data_of(p)
    # Secțiune deschisă în U cu întoarceri rotunjite, după 38711 și 42653.
    # Stațiile înălțime, față, muchie anterioară și posterioară urmează V31.
    stations = np.array([
        [800,649.3,720,721],[837,639.4,686,704],[874,627.5,658,686],
        [911,613.3,634,666],[948,598.2,616,646],[985,583.5,599,625],
        [1022,569,589,601],[1060,554.4,582,574],[1097,539.8,578,553],
        [1134,525.3,579,538],[1171,510.8,587,524],[1208,496.2,591,509],
        [1245,481.6,585,495]])
    contour = [(-40,30),(-40,11),(-39,6),(-37,3),(-33,1.8),(-25,.8),(-12,.2),
               (0,0),(12,.2),(25,.8),(33,1.8),(37,3),(39,6),(40,11),(40,30),
               (39.5,31),(37.5,31),(37,30),(37,11),(36,8),(33,6),(25,5),
               (12,4.4),(0,4.2),(-12,4.4),(-25,5),(-33,6),(-36,8),(-37,11),
               (-37,30),(-37.5,31),(-39.5,31)]
    def shape(q):
        x,y,d = q.T
        y = y+800
        face,front,back = [np.interp(y,stations[:,0],col) for col in stations.T[1:]]
        depth = d
        extra = np.maximum(0,(depth-11)/20)
        z = face+depth+extra*(np.where(x<0,front,back)-face-31)
        return np.c_[219+x,y,z]
    shell = CrossSection([contour]).extrude(445,35).rotate([-90,0,0]).mirror([0,0,1]).warp_batch(shape)
    if side<0:
        shell = shell.mirror([0,0,1])
    cutter = rim(60,128,10,170).translate([218,1078,side*560])
    opened = shell-cutter
    assert opened.volume()>0 and len(opened.decompose())==1
    xyz,normals,faces = mesh(opened,40)
    # Refolosim culorile de umbrire din ornamentul original.
    near = np.argmin(((xyz[:,None]-v)**2).sum(2),axis=1)
    atlas.parts(i)[:] = [atlas.primitive(p['material'],xyz,normals,faces,c[near])]


def slider():
    # Axele locale urmează panta ornamentului. Z pozitiv intră în montant.
    def place(s):
        return s.transform([[1,0,0,218],[0,1,0,1078],[0,-.39,1,548]])
    surround = rim(66,134,12,10)-rim(58,126,9,16)
    reveal = rim(59,127,9,5)-rim(55,123,8,9)
    plate = rim(54,91,6,6).translate([0,15,2])
    plate -= cylinder([-2,-4,-10],[-2,-4,12],18)
    # Locaș retras sub capacul pivotului, cu umăr și trecere axială.
    cup = cylinder([-2,-4,2],[-2,-4,13],19.5)
    cup -= cylinder([-2,-4,0],[-2,-4,11],18)
    cup -= cylinder([-2,-4,9],[-2,-4,15],6)
    plate += cup
    # Traversa de sub fantă și nervurile de pe dosul glisorului.
    bottom = rim(56,14,5,6).translate([0,-55,2])
    shoulder = rim(50,14,4,5).translate([0,33,-2])
    grip = rim(43,8,3,7).translate([0,33,-6])
    ribs = [rim(36,1.4,.65,1.5).translate([0,33+d,-9.5]) for d in (-1.6,1.6)]
    guides = [rim(6,85,2,10).translate([x,15,7]) for x in (-25.5,25.5)]
    return {43:[place(s) for s in (surround,plate,bottom,shoulder,*guides)],
            30:[place(s) for s in (reveal,grip,*ribs)]}


def update(atlas):
    parts = packed(slider())
    for pillar,trim,ring,side in [(308,861,864,1),(300,866,869,-1)]:
        sheet(atlas,pillar)
        trim_window(atlas,trim,side)
        p, = atlas.parts(ring)
        v,_,f,*_ = atlas.data_of(p)
        rear = atlas.keep(p,v[f,0].mean(1)>1000)
        scale = [1,1,side]
        atlas.parts(ring)[:] = [rear]+[atlas.primitive(mat,v*scale,n*scale,f[:,::side])
                                      for mat,(v,n,f) in parts.items()]
    return LABELS
