"""Reconstrucție locală din V16. Nu scrie în releases."""
import csv
import json
import numpy as np
from atlas import Atlas, BASE, OUT
from geometry import strip


def build():
    atlas = Atlas(BASE/'W201_V16.html')
    OUT.mkdir(exist_ok=True)
    with (BASE/'Geometrie_V16.csv').open(encoding='utf-8-sig', newline='') as source:
        header, *rows = csv.reader(source, delimiter=';')
    studio = {}
    registry = {r['name']: r for r in atlas.data['registry']}
    for row in rows:
        i = int(row[0])
        if i not in range(137, 145):
            continue
        parts = atlas.parts(i)
        assert [p['material'] for p in parts] == [22, 178, 177]
        v, f = atlas.mesh(parts[0])
        triangles = v[f]*[1000, 1000, -1000 if i % 2 else 1000]
        for p in parts[1:]:
            verts, normals, faces = strip(i, triangles, p['material'] == 177)
            p.update(attributes=dict(POSITION=atlas.append(verts), NORMAL=atlas.append(normals)),
                     indices=atlas.append(faces.ravel(), True))
        meshes = [atlas.mesh(p) for p in parts]
        name = atlas.g['nodes'][i]['name']
        studio[name] = [(v.tolist(), f.tolist()) for v, f in meshes]
        size = np.ptp(np.vstack([v for v, f in meshes]).astype(float), axis=0)[[0,2,1]]*1000
        count = sum(len(f) for v, f in meshes)
        desc = 'Ornament și suport profilate pe suprafața bandoului V16'
        row[5:12] = [desc, 'EPC 69/060 și model V16', 'Cote estimate', *size.round(2), count]
        row[-1] = 'V17'
        registry[name]['faces'] = count
        atlas.data['geo9'][name][0] = [*size.round(2), desc, 17, 'Bandouri laterale']
    assert len(studio) == 8
    (OUT/'panouri.json').write_text(json.dumps(studio), encoding='utf8')
    with (OUT/'Geometrie_V17.csv').open('w', encoding='utf-8-sig', newline='') as target:
        csv.writer(target, delimiter=';').writerows([header]+sorted(rows, key=lambda r:r[-1]!='V17'))
    atlas.pre = atlas.pre.replace('ATLAS 3D 16', 'ATLAS 3D 17').replace('W201 Atlas V16', 'W201 Atlas V17')
    atlas.post = (atlas.post.replace('(p.subs[k]?.name||p.name)', '(v[4]===17?p.name:(p.subs[k]?.name||p.name))', 1)
                  .replace('entry[4]===16?', "entry[4]===17?'FORMĂ REVIZUITĂ ÎN V17':entry[4]===16?")
                  .replace("v[4]===16?v[5]", "v[4]===17?v[5]:v[4]===16?'V16 · '+v[5]")
                  .replace('TREN DE RULARE V16 · 92 DE COMPONENTE', 'BANDOURI V17 · 8 COMPONENTE')
                  .replace('/^V1[2345]/', '/^V1[23456]/'))
    atlas.save(OUT/'W201_V17.html')


if __name__ == '__main__':
    build()
