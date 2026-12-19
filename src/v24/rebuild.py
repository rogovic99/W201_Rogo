"""Reconstrucție locală din V23. Export comun pentru atlas, inventar și Blender."""
import csv
import numpy as np
from base import Atlas, BASE, OUT
import fascia
import tunnel

GROUPS = [
    ('Bord', (185,203,204,205,211,493,498,499,500,480), 'W201-190er, NF Automotive, Mercedes-Fans, EPC 68/180 și 82/045'),
    ('Consolă', (481,483,484,494,497,979), 'Plăci W201 cu patru taste, Le Parnass și EPC 68/300'),
]


def build():
    atlas = Atlas(BASE/'W201_V23.html')
    OUT.mkdir(exist_ok=True)
    with (BASE/'Geometrie_V23.csv').open(encoding='utf-8-sig', newline='') as source:
        header, *rows = csv.reader(source, delimiter=';')
    changed = fascia.update(atlas) | tunnel.update(atlas)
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
        row[-1] = 'V24'
        entry = [*size, text, 24, title]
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
    np.savez_compressed(OUT/'piese.npz', **arrays)
    order = {i: k for k, i in enumerate(changed)}
    with (OUT/'Geometrie_V24.csv').open('w', encoding='utf-8-sig', newline='') as target:
        csv.writer(target, delimiter=';').writerows([header]+sorted(rows, key=lambda r: order.get(int(r[0]), 10**6)))

    def swap(text, old, new):
        assert text.count(old) == 1, (old, text.count(old))
        return text.replace(old, new)
    atlas.pre = swap(swap(atlas.pre, 'ATLAS 3D 23', 'ATLAS 3D 24'), 'W201 Atlas V23', 'W201 Atlas V24')
    post = swap(atlas.post, "entry[4]===23?", "entry[4]===24?'FORMĂ REVIZUITĂ ÎN V24':entry[4]===23?")
    post = swap(post, "v[4]===23?v[5]", "v[4]===24?v[5]:v[4]===23?'V23 · '+v[5]")
    post = swap(post, 'INTERIOR V23 · 20 COMPONENTE', f'INTERIOR V24 · {len(changed)} COMPONENTE')
    atlas.post = post.replace('/^V(1[2-9]|2[0-2])/', '/^V(1[2-9]|2[0-3])/')
    atlas.save(OUT/'W201_V24.html')
    print('V24', len(changed), 'piese,', sum(int(r[11]) for r in rows), 'triunghiuri,', len(rows), 'poziții')


if __name__ == '__main__':
    build()
