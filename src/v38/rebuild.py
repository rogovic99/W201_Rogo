"""Reconstrucție locală din V37. Export comun pentru atlas, inventar și Blender."""
import csv
import numpy as np
from base import Atlas, BASE, OUT
import pillars
from compact import compact

CARS = '190 E Evolution I The MB Market și 190 D 1992 Anglia'
GROUPS = [
    ('Ornamentele montanților A', (860, 865), f'EPC 69/015, {CARS}'),
    ('Ornamentele montanților C și fantele centurilor', (863, 864, 868, 869), f'EPC 69/015, {CARS}'),
    ('Căptușeala până la lunetă', (938,), f'EPC 69/015, {CARS}'),
    ('Spătarul banchetei la nivelul poliței', (134,), f'EPC 92/015, Cannstatt 25269 și 42979, {CARS}'),
    ('Centurile spate prin ornament', (408, 409, 410, 416, 417, 418), f'EPC 97/045, Cannstatt 33833 și 42805, {CARS}'),
]


def build():
    atlas = Atlas(BASE/'W201_V37.html')
    OUT.mkdir(exist_ok=True)
    with (BASE/'Geometrie_V37.csv').open(encoding='utf-8-sig', newline='') as source:
        header, *rows = csv.reader(source, delimiter=';')
    changed = pillars.update(atlas)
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
        row[-1] = 'V38'
        entry = [*size, text, 38, title]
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
    with (OUT/'Geometrie_V38.csv').open('w', encoding='utf-8-sig', newline='') as target:
        csv.writer(target, delimiter=';').writerows([header]+sorted(rows, key=lambda r: order.get(int(r[0]), 10**6)))

    def swap(text, old, new):
        assert text.count(old) == 1, (old, text.count(old))
        return text.replace(old, new)
    atlas.pre = swap(swap(atlas.pre, 'ATLAS 3D 37', 'ATLAS 3D 38'), 'W201 Atlas V37', 'W201 Atlas V38')
    post = swap(atlas.post, "entry[4]===37?", "entry[4]===38?'FORMĂ REVIZUITĂ ÎN V38':entry[4]===37?")
    post = swap(post, "v[4]===37?v[5]", "v[4]===38?v[5]:v[4]===37?'V37 · '+v[5]")
    post = swap(post, 'INTERIOR V37 · 16 COMPONENTE', f'INTERIOR V38 · {len(changed)} COMPONENTE')
    assert '3[0-6])/' in post
    atlas.post = post.replace('3[0-6])/', '3[0-7])/')
    freed = compact(atlas)
    atlas.save(OUT/'W201_V38.html')
    print('V38', len(changed), 'piese,', sum(int(r[11]) for r in rows), 'triunghiuri,', len(rows), 'poziții •', round(freed/2**20, 1), 'MB nefolosiți scoși')


if __name__ == '__main__':
    build()
