"""Separarea finisajelor pe învelișul existent, fără schimbarea conturului."""
import numpy as np

# Limitele estimate ale benzii din profilul V16 și din vederile W201 facelift.
BOTTOM, TOP = .388, .530
PAINT, BLACK = 15, 185
SOURCE = 'https://angliacarauctions.co.uk/auctions/2718-30-Aug-2025/11758~1-1991-mercedes-190e-20-auto'


def clip(poly, height, above):
    result = []
    for a, b in zip(poly, poly[1:]+poly[:1]):
        if (a[1] >= height) == above:
            result.append(a)
        if (a[1] >= height) != (b[1] >= height):
            low, high = (a,b) if a[1] < b[1] else (b,a)
            t = (height-low[1])/(high[1]-low[1])
            result.append(low+t*(high-low))
    return result


def finish(atlas):
    cap, = atlas.parts(152)
    shell, rubber, insert = atlas.parts(153)
    assert [p['material'] for p in (cap,shell,rubber,insert)] == [22,185,178,177]
    v, f = atlas.mesh(shell)
    n = atlas.read(shell['attributes']['NORMAL']).astype(float)
    n /= np.linalg.norm(n,axis=1)[:,None]
    data = np.column_stack((v,n))
    triangles = {PAINT:[], BLACK:[]}
    for face in f:
        poly = list(data[face])
        upper = clip(poly, BOTTOM, True)
        for material, polygon in [(PAINT,clip(poly,BOTTOM,False)),
                                  (BLACK,clip(upper,TOP,False)),
                                  (PAINT,clip(upper,TOP,True))]:
            for j in range(1,len(polygon)-1):
                triangles[material].append([polygon[0],polygon[j],polygon[j+1]])
    cap['material'] = PAINT
    insert['material'] = BLACK
    parts = atlas.parts(153)
    parts.clear()
    for material, faces in triangles.items():
        values, indices = np.unique(np.array(faces).reshape(-1,6),axis=0,return_inverse=True)
        normals = values[:,3:]
        normals /= np.linalg.norm(normals,axis=1)[:,None]
        parts.append(dict(material=material, indices=atlas.append(indices.ravel(), True),
                          attributes=dict(POSITION=atlas.append(values[:,:3]),
                                          NORMAL=atlas.append(normals))))
    parts.extend([rubber,insert])


def update(atlas, rows, studio, registry):
    finish(atlas)
    total = 0
    for i, label in [(152,'Ornament superior în vopseaua caroseriei 355'),
                     (153,'Bară facelift cu bandă neagră și partea inferioară în vopseaua 355')]:
        meshes = [atlas.mesh(p) for p in atlas.parts(i)]
        name = atlas.g['nodes'][i]['name']
        studio[name] = [(v.tolist(),f.tolist()) for v,f in meshes]
        size = np.ptp(np.vstack([v for v,f in meshes]).astype(float),axis=0)[[0,2,1]]*1000
        count = sum(len(f) for v,f in meshes)
        total += count
        row = next(r for r in rows if int(r[0])==i)
        row[5:12] = [label,'EPC 88/075 și W201 facelift','Delimitare estimată',*size.round(2),count]
        row[13], row[-1] = SOURCE, 'V17'
        atlas.data['geo9']['Bară spate'][i-152] = [*size.round(2),label,17,'Bară spate']
    registry['Bară spate']['faces'] = total
