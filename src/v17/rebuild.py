"""Reconstrucție locală din V16. Nu scrie în releases."""
import csv
import json
import numpy as np
from atlas import Atlas, BASE, OUT
from geometry import strip
from panels import panel
import bumper
import trim


def add_sills(atlas, rows):
    for i, side in [(1407, 'dreapta'), (1408, 'stânga')]:
        assert len(atlas.g['nodes']) == i
        name = 'Înveliș prag ' + side
        label = 'Înveliș exterior de prag ' + side
        offset = [0, .9 if i%2 else -.9, -.1]
        atlas.g['nodes'].append(dict(name=name, mesh=len(atlas.g['meshes']),
            extras=dict(grupa='Caroserie', denumire=label, deplasare=offset, epc='', epc_pos='')))
        atlas.g['meshes'].append(dict(primitives=[dict(material=22)]))
        atlas.g['scenes'][0]['nodes'].append(i)
        atlas.data['registry'].append(dict(name=name, group='Caroserie', epc=[],
            offset=offset, faces=0, subs=[dict(name=label, pos=[])]))
        atlas.data['geo9'][name] = [[]]
        rows.append([str(i), 'Caroserie', name, label]+['']*12)



def build():
    atlas = Atlas(BASE/'W201_V16.html')
    OUT.mkdir(exist_ok=True)
    with (BASE/'Geometrie_V16.csv').open(encoding='utf-8-sig', newline='') as source:
        header, *rows = csv.reader(source, delimiter=';')
    add_sills(atlas, rows)
    studio = {}
    registry = {r['name']: r for r in atlas.data['registry']}
    for row in rows:
        i = int(row[0])
        if i not in range(137, 145) and i not in (1407, 1408):
            continue
        parts = atlas.parts(i)
        assert [p['material'] for p in parts] == ([22] if i>=1407 else [22, 178, 177])
        verts, normals, faces = panel(i)
        parts[0].update(attributes=dict(POSITION=atlas.append(verts), NORMAL=atlas.append(normals)),
                        indices=atlas.append(faces.ravel(), True))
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
        desc = ('Înveliș continuu separat de cele două uși' if i>=1407 else
                'Panou Sacco cu margini întoarse, suport și ornament profilat')
        row[5:12] = [desc, ('Secțiuni V16, fără cod EPC confirmat' if i>=1407 else 'EPC 69/060 și model V16'), 'Cote estimate', *size.round(2), count]
        row[-1] = 'V17'
        registry[name]['faces'] = count
        atlas.data['geo9'][name][0] = [*size.round(2), desc, 17, 'Praguri exterioare' if i>=1407 else 'Bandouri laterale']
    trim.update(atlas, rows, studio, registry)
    bumper.update(atlas, rows, studio, registry)
    assert len(studio) == 20
    (OUT/'panouri.json').write_text(json.dumps(studio), encoding='utf8')
    with (OUT/'Geometrie_V17.csv').open('w', encoding='utf-8-sig', newline='') as target:
        csv.writer(target, delimiter=';').writerows([header]+sorted(rows, key=lambda r:(r[-1]!='V17', r[0] in ('76','77','146','147','150','152','153','633','649','1098'))))
    atlas.pre = atlas.pre.replace('ATLAS 3D 16', 'ATLAS 3D 17').replace('W201 Atlas V16', 'W201 Atlas V17')
    atlas.post = (atlas.post.replace('(p.subs[k]?.name||p.name)', '(v[4]===17&&!p.name.startsWith("Bară ")?p.name:(p.subs[k]?.name||p.name))', 1)
                  .replace('entry[4]===16?', "entry[4]===17?'FORMĂ REVIZUITĂ ÎN V17':entry[4]===16?")
                  .replace("v[4]===16?v[5]", "v[4]===17?v[5]:v[4]===16?'V16 · '+v[5]")
                  .replace('TREN DE RULARE V16 · 92 DE COMPONENTE', 'EXTERIOR V17 · 20 COMPONENTE')
                  .replace('/^V1[2345]/', '/^V1[23456]/'))
    atlas.save(OUT/'W201_V17.html')


if __name__ == '__main__':
    build()
