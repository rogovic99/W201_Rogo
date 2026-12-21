"""Reconstrucție locală din V33. Export comun pentru atlas, inventar și Blender."""
import csv
import numpy as np
from base import Atlas, BASE, OUT
import grain
import structure

BODY = {300, 301, 303, 304, 308, 309, 311, 312}
RAILS = {771, 772, 773, 782, 783, 784, 785, 275, 1189}
GROUPS = [
    ('Baza montanților B și pragurile', tuple(i for i in structure.LABELS if i in BODY), 'EPC 63/015, Cannstatt 38711 și 30588'),
    ('Ornamente de prag, mochetă și cabluri', tuple(i for i in structure.LABELS if i in RAILS),
     'EPC 68/480, Cannstatt 14609, 31679 și 38714'),
    ('Ornamente montanți B și centuri', tuple(i for i in structure.LABELS if i not in BODY | RAILS),
     'EPC 69/015 și 97/015, Cannstatt 38711, 30588 și 39055'),
]


def build():
    atlas = Atlas(BASE/'W201_V33.html')
    OUT.mkdir(exist_ok=True)
    with (BASE/'Geometrie_V33.csv').open(encoding='utf-8-sig', newline='') as source:
        header, *rows = csv.reader(source, delimiter=';')
    changed = structure.update(atlas)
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
        row[-1] = 'V34'
        entry = [*size, text, 34, title]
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
    with (OUT/'Geometrie_V34.csv').open('w', encoding='utf-8-sig', newline='') as target:
        csv.writer(target, delimiter=';').writerows([header]+sorted(rows, key=lambda r: order.get(int(r[0]), 10**6)))

    def swap(text, old, new):
        assert text.count(old) == 1, (old, text.count(old))
        return text.replace(old, new)
    atlas.pre = swap(swap(atlas.pre, 'ATLAS 3D 33', 'ATLAS 3D 34'), 'W201 Atlas V33', 'W201 Atlas V34')
    post = swap(atlas.post, "entry[4]===33?", "entry[4]===34?'FORMĂ REVIZUITĂ ÎN V34':entry[4]===33?")
    post = swap(post, "v[4]===33?v[5]", "v[4]===34?v[5]:v[4]===33?'V33 · '+v[5]")
    post = swap(post, 'INTERIOR V33 · 10 COMPONENTE', f'INTERIOR V34 · {len(changed)} COMPONENTE')
    post = post.replace('/^V(1[2-9]|2[0-9]|3[0-2])/', '/^V(1[2-9]|2[0-9]|3[0-3])/')
    atlas.post = grain.patch(post, swap)
    atlas.save(OUT/'W201_V34.html')
    print('V34', len(changed), 'piese,', sum(int(r[11]) for r in rows), 'triunghiuri,', len(rows), 'poziții')


if __name__ == '__main__':
    build()
