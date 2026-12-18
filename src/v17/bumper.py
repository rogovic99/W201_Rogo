"""Ajustarea colțurilor și separarea finisajelor."""
import numpy as np
from corner import reshape, joint

# Limitele estimate ale benzii din profilul V16 și din vederile W201 facelift.
BOTTOM, TOP = .388, .530
PAINT, BLACK = 22, 185
SOURCE = 'https://angliacarauctions.co.uk/auctions/2718-30-Aug-2025/11758~1-1991-mercedes-190e-20-auto'


def split(poly, distance):
    """Decupează pe planele benzii. Muchia de separație aparține ambelor suprafețe."""
    inside, outside = [], []
    for a,b in zip(poly,poly[1:]+poly[:1]):
        da,db = distance(a),distance(b)
        if da >= 0:
            inside.append(a)
        if da <= 0:
            outside.append(a)
        if da*db < 0:
            point = a+(b-a)*(da/(da-db))
            inside.append(point)
            outside.append(point)
    return inside, outside


def margin(point, front):
    x,y = point[:2]
    if front:
        return -1.806+.35*(y-.390)-x
    return x-joint(y*1000)/1000-.014


def finish(atlas, i):
    front = i == 150
    shell, rubber, insert = atlas.parts(i)
    assert [p['material'] for p in (shell,rubber,insert)] == [185,178,177]
    v,f = atlas.mesh(shell)
    n = atlas.read(shell['attributes']['NORMAL']).astype(float)
    n /= np.linalg.norm(n,axis=1)[:,None]
    if not front:
        v,n = reshape(v,n)
    for p in (rubber,insert):
        a = p['attributes']
        pos, normal = atlas.read(a['POSITION']),atlas.read(a['NORMAL'])
        if front:
            # Nervura se oprește înainte de zona rotunjită a benzii.
            pos[:,0] -= .022*np.clip((pos[:,0]+1.90)/.11,0,1)
        else:
            pos,normal = reshape(pos,normal)
            pos[:,0] += .009*np.clip((2.055-pos[:,0])/.09,0,1)
        a.update(POSITION=atlas.append(pos), NORMAL=atlas.append(normal))
    data = np.column_stack((v,n))
    triangles = {PAINT:[], BLACK:[]}
    base = .396 if front else BOTTOM
    planes = [lambda a:a[1]-base, lambda a:TOP-a[1], lambda a:margin(a,front),
              lambda a:margin(a,front)+a[1]-base-.005,
              lambda a:margin(a,front)+TOP-a[1]-.005]
    for face in f:
        poly = list(data[face])
        for distance in planes:
            poly, edge = split(poly,distance)
            for j in range(1,len(edge)-1):
                triangles[PAINT].append([edge[0],edge[j],edge[j+1]])
        for j in range(1,len(poly)-1):
            triangles[BLACK].append([poly[0],poly[j],poly[j+1]])
    insert['material'] = BLACK
    parts = atlas.parts(i)
    parts.clear()
    for material, faces in triangles.items():
        faces = np.array(faces)
        a,b,c = faces[:,:,:3].astype('f').transpose(1,0,2)
        faces = faces[np.linalg.norm(np.cross(b-a,c-a),axis=1)>1e-14]
        values, indices = np.unique(faces.reshape(-1,6),axis=0,return_inverse=True)
        normals = values[:,3:]
        normals /= np.linalg.norm(normals,axis=1)[:,None]
        parts.append(dict(material=material, indices=atlas.append(indices.ravel(), True),
                          attributes=dict(POSITION=atlas.append(values[:,:3]),
                                          NORMAL=atlas.append(normals))))
    parts.extend([rubber,insert])


def update(atlas, rows, studio, registry):
    finish(atlas,150)
    finish(atlas,153)
    for i, label in [(150,'Bandă de protecție retrasă între marginile în nuanța Sacco'),
                     (152,'Ornament superior în nuanța panourilor Sacco'),
                     (153,'Bară facelift cu rost oblic, bandă neagră și partea inferioară în nuanța Sacco')]:
        meshes = [atlas.mesh(p) for p in atlas.parts(i)]
        name = atlas.g['nodes'][i]['name']
        studio[name] = [(v.tolist(), f.tolist(), atlas.read(part['attributes']['NORMAL']).tolist())
                        for part,(v,f) in zip(atlas.parts(i),meshes)]
        size = np.ptp(np.vstack([v for v,f in meshes]).astype(float),axis=0)[[0,2,1]]*1000
        count = sum(len(f) for v,f in meshes)
        group = "Bară față" if i==150 else "Bară spate"
        row = next(r for r in rows if int(r[0])==i)
        row[5:12] = [label,'EPC 88/030 și W201 facelift' if i==150 else 'EPC 88/075 și W201 facelift','Delimitare estimată',*size.round(2),count]
        row[13], row[-1] = SOURCE, 'V17'
        atlas.data['geo9'][group][5 if i==150 else i-152] = [*size.round(2),label,17,group]
    for group in ('Bară față','Bară spate'):
        registry[group]['faces'] = sum(int(r[11]) for r in rows if r[2]==group)
