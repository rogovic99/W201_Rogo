"""Reconstrucție locală din V36. Export comun pentru atlas, inventar și Blender."""
import csv
import numpy as np
from base import Atlas, BASE, LINER, OUT
import controls
import roof
from compact import compact

CARS = '190 D 1992 Anglia, 190 E Bilweb, 190 E Evolution I The MB Market'
GROUPS = [
    ('Comutatorul de lumini', (203, 206, 207), f'EPC 68/180 și 54/450, {CARS}'),
    ('Contactul și carcasa coloanei', (209, 359, 360, 1218), f'EPC 68/180 și 46/105, {CARS}'),
    ('Comenzile de încălzire', (438, 439, 440, 441, 442), f'EPC 83/150 și 68/300, {CARS}'),
    ('Scrumiera față, bricheta și grilele laterale', (492, 495, 496), f'EPC 68/300, {CARS}'),
    ('Martorii plafonierei', (906,), 'EPC 82/165, Cannstatt 53939, Evolution I The MB Market, confirmați de proprietar'),
]


def build():
    atlas = Atlas(BASE/'W201_V36.html')
    OUT.mkdir(exist_ok=True)
    with (BASE/'Geometrie_V36.csv').open(encoding='utf-8-sig', newline='') as source:
        header, *rows = csv.reader(source, delimiter=';')
    whole = Atlas(LINER)
    liner = roof.Liner(np.concatenate([whole.data_of(p)[0][whole.data_of(p)[2]] for p in whole.parts(938)]).astype(float))
    changed = controls.update(atlas, liner)
    info = {i: g for g in GROUPS for i in g[1]}
    assert set(info) == set(changed), set(info) ^ set(changed)

    by_id = {int(r[0]): r for r in rows}
    members = {}
    for i in sorted(by_id):
        members.setdefault(by_id[i][2], []).append(i)
    registry = {r['name']: r for r in atlas.data['registry']}
    arrays = {}
    for i, text in changed.items():
        title, _, source = info[i]
        parts = atlas.parts(i)
        meshes = [atlas.data_of(p) for p in parts]
        points = np.vstack([v[np.unique(f)] for v, n, f, c, t in meshes])
        size = np.ptp(points, axis=0)[[0, 2, 1]].round(2).tolist()
        count = sum(len(m[2]) for m in meshes)
        row, name = by_id[i], by_id[i][2]
        row[5:12] = [text, source, "Profil estimat", *size, count]
        row[-1] = 'V37'
        entry = [*size, text, 37, title]
        atlas.data['geo9'][name][members[name].index(i)] = entry
        for k, (p, (v, n, f, color, uv)) in enumerate(zip(parts, meshes)):
            for label, a in (('v', v.astype('f4')), ('n', n.astype('f4')), ('f', f.astype('i4')), ('c', color), ('t', uv)):
                if a is not None:
                    arrays[f'{i}_{k}_{label}'] = a
            arrays[f'{i}_{k}_m'] = np.array(atlas.g['materials'][p['material']]['name'])
            if uv is not None:
                slot = atlas.g['materials'][p['material']]['pbrMetallicRoughness']
                assert 'baseColorTexture' in slot
        arrays[f'{i}_name'] = np.array(atlas.g['nodes'][i]['name'])
    for name in {by_id[i][2] for i in changed}:
        registry[name]['faces'] = sum(int(by_id[i][11]) for i in members[name])
    for m in atlas.g['materials']:
        arrays['material_'+m['name']] = np.array(m['pbrMetallicRoughness'].get('baseColorFactor', [1, 1, 1, 1]))
    np.savez_compressed(OUT/'piese.npz', **arrays)
    order = {i: k for k, i in enumerate(changed)}
    with (OUT/'Geometrie_V37.csv').open('w', encoding='utf-8-sig', newline='') as target:
        csv.writer(target, delimiter=';').writerows([header]+sorted(rows, key=lambda r: order.get(int(r[0]), 10**6)))

    def swap(text, old, new):
        assert text.count(old) == 1, (old, text.count(old))
        return text.replace(old, new)
    atlas.pre = swap(swap(atlas.pre, 'ATLAS 3D 36', 'ATLAS 3D 37'), 'W201 Atlas V36', 'W201 Atlas V37')
    post = swap(atlas.post, "entry[4]===36?", "entry[4]===37?'FORMĂ REVIZUITĂ ÎN V37':entry[4]===36?")
    post = swap(post, "v[4]===36?v[5]", "v[4]===37?v[5]:v[4]===36?'V36 · '+v[5]")
    post = swap(post, 'INTERIOR V36 · 15 COMPONENTE', f'INTERIOR V37 · {len(changed)} COMPONENTE')
    assert '3[0-5])/' in post
    atlas.post = post.replace('3[0-5])/', '3[0-6])/')
    freed = compact(atlas)
    atlas.save(OUT/'W201_V37.html')
    print('V37', len(changed), 'piese,', sum(int(r[11]) for r in rows), 'triunghiuri,', len(rows), 'poziții •', round(freed/2**20, 1), 'MB nefolosiți scoși')


if __name__ == '__main__':
    build()
