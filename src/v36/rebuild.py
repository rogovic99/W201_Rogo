"""Reconstrucție locală din V35. Export comun pentru atlas, inventar și Blender."""
import csv
import numpy as np
from base import Atlas, BASE, OUT
import roof
from compact import compact

C = 'Cannstatt'
GROUPS = [
    ('Traversa din față și parasolarele', (899, 900, 901, 902, 903, 938, 939, 940),
     f'EPC 69/015 și 69/030, {C} 25204, 25205 și 42680, 190 D 1992 Anglia, Evolution I fără trapă'),
    ('Oglinda interioară', (904, 905), f'EPC 69/015, {C} 25193, 51432 și 51444'),
    ('Plafonierele', (906, 907, 908), f'EPC 82/165, {C} 53939 și 38838'),
    ('Mânerele de plafon', (909, 910), f'EPC 69/015, {C} 25252, 25253 și 25254'),
]


def build():
    atlas = Atlas(BASE/'W201_V35.html')
    OUT.mkdir(exist_ok=True)
    with (BASE/'Geometrie_V35.csv').open(encoding='utf-8-sig', newline='') as source:
        header, *rows = csv.reader(source, delimiter=';')
    changed = roof.update(atlas)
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
        row[-1] = 'V36'
        entry = [*size, text, 36, title]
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
    arrays['culoare_plafon'] = np.array([*roof.CLOTH_COLOR, 1])
    for m in atlas.g['materials']:
        arrays['material_'+m['name']] = np.array(m['pbrMetallicRoughness'].get('baseColorFactor', [1, 1, 1, 1]))
    np.savez_compressed(OUT/'piese.npz', **arrays)
    order = {i: k for k, i in enumerate(changed)}
    with (OUT/'Geometrie_V36.csv').open('w', encoding='utf-8-sig', newline='') as target:
        csv.writer(target, delimiter=';').writerows([header]+sorted(rows, key=lambda r: order.get(int(r[0]), 10**6)))

    def swap(text, old, new):
        assert text.count(old) == 1, (old, text.count(old))
        return text.replace(old, new)
    atlas.pre = swap(swap(atlas.pre, 'ATLAS 3D 35', 'ATLAS 3D 36'), 'W201 Atlas V35', 'W201 Atlas V36')
    post = swap(atlas.post, "entry[4]===35?", "entry[4]===36?'FORMĂ REVIZUITĂ ÎN V36':entry[4]===35?")
    post = swap(post, "v[4]===35?v[5]", "v[4]===36?v[5]:v[4]===35?'V35 · '+v[5]")
    post = swap(post, 'INTERIOR V35 · 20 COMPONENTE', f'INTERIOR V36 · {len(changed)} COMPONENTE')
    atlas.post = post.replace('/^V(1[2-9]|2[0-9]|3[0-4])/', '/^V(1[2-9]|2[0-9]|3[0-5])/')
    freed = compact(atlas)
    atlas.save(OUT/'W201_V36.html')
    print('V36', len(changed), 'piese,', sum(int(r[11]) for r in rows), 'triunghiuri,', len(rows), 'poziții •', round(freed/2**20, 1), 'MB nefolosiți scoși')


if __name__ == '__main__':
    build()
