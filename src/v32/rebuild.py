"""Reconstrucție locală din V31. Export comun pentru atlas, inventar și Blender."""
import csv
import numpy as np
from base import Atlas, BASE, OUT
import pillars

GROUPS = [
    ('Treceri centuri față', tuple(pillars.LABELS), 'EPC 63/015, 69/015 și 97/015, Cannstatt 38711 și 42653'),
]


def build():
    atlas = Atlas(BASE/'W201_V31.html')
    OUT.mkdir(exist_ok=True)
    with (BASE/'Geometrie_V31.csv').open(encoding='utf-8-sig', newline='') as source:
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
        row[-1] = 'V32'
        entry = [*size, text, 32, title]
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
    with (OUT/'Geometrie_V32.csv').open('w', encoding='utf-8-sig', newline='') as target:
        csv.writer(target, delimiter=';').writerows([header]+sorted(rows, key=lambda r: order.get(int(r[0]), 10**6)))

    def swap(text, old, new):
        assert text.count(old) == 1, (old, text.count(old))
        return text.replace(old, new)
    atlas.pre = swap(swap(atlas.pre, 'ATLAS 3D 31', 'ATLAS 3D 32'), 'W201 Atlas V31', 'W201 Atlas V32')
    post = swap(atlas.post, "entry[4]===31?", "entry[4]===32?'FORMĂ REVIZUITĂ ÎN V32':entry[4]===31?")
    post = swap(post, "v[4]===31?v[5]", "v[4]===32?v[5]:v[4]===31?'V31 · '+v[5]")
    post = swap(post, 'INTERIOR V31 · 10 COMPONENTE', f'INTERIOR V32 · {len(changed)} COMPONENTE')
    atlas.post = post.replace('/^V(1[2-9]|2[0-9]|30)/', '/^V(1[2-9]|2[0-9]|3[01])/')
    atlas.save(OUT/'W201_V32.html')
    print('V32', len(changed), 'piese,', sum(int(r[11]) for r in rows), 'triunghiuri,', len(rows), 'poziții')


if __name__ == '__main__':
    build()
