"""Reconstrucție locală din V56. Export comun pentru atlas, inventar și Blender."""
import csv
import numpy as np
from base import Atlas, BASE, OUT
import mechanisms
from compact import compact

Q190 = '190 E 1987 cu interiorul scos (The MB Market)'
MB86 = '190 D 2.5 din 1986 (The MB Market)'
GROUPS = [
    ('Traversa și podeaua din spate', (958, 960, 961, 1103, 1191, 1464, 1472, 1481), f'EPC 61/015 și 61/045; {Q190}'),
    ('Mocheta, covorașele și pragurile', (771, 772, 773, 775, 777, 783, 785), f'EPC 68/480; {Q190}; {MB86}'),
    ('Bancheta la locul ei', (131, 132, 133, 134, 410, 418, 420, 421), f'{MB86}, fotografia laterală cu ușile deschise'),
    ('Lagărul cardanului', (23, 24, 25, 26), 'EPC 41/015; cotele sunt estimate'),
    ('Conducte și tuburi peste podea', (663, 665, 666, 667, 1413, 1414, 1424, 1425, 1426), 'Formele din V46–V56, mutate'),
    ('Stelele', (709, 714, 322, 324, 874), f'EPC 88/135 și 75/030; {MB86}; A 201 758 00 58'),
    ('Antena', (12, 1185, 1186, 1187, 1188), f'EPC 82/345; {MB86}'),
    ('Oglinzile exterioare', (852, 853, 854, 856, 857, 858, 1200, 1201), f'EPC 72/150 și 72/175; {MB86}'),
    ('Gura de alimentare', (78, 424, 1003, 1004), f'EPC 63/075; {MB86}'),
]


def precision(i):
    return 'Cote estimate din fotografii'


def narrow(atlas):
    """Indici pe 16 biți la primitivele cu mai puțin de 65536 de vârfuri. Valorile rămân aceleași."""
    g, done = atlas.g, {}
    for p in (q for m in g['meshes'] for q in m['primitives']):
        k = p['indices']
        if g['accessors'][k]['componentType'] != 5125 or g['accessors'][p['attributes']['POSITION']]['count'] >= 65536:
            continue
        if k not in done:
            values = atlas.read(k)
            assert values.max() < 65535                           # 65535 are rol special în WebGL
            atlas.buf.extend(b'\0'*(-len(atlas.buf) % 4))
            raw = values.astype('<u2').tobytes()
            g['bufferViews'].append(dict(buffer=0, byteOffset=len(atlas.buf), byteLength=len(raw), target=34963))
            atlas.buf.extend(raw)
            g['accessors'].append(dict(bufferView=len(g['bufferViews'])-1, count=len(values), type='SCALAR', componentType=5123))
            done[k] = len(g['accessors'])-1
        p['indices'] = done[k]


def build():
    atlas = Atlas(BASE/'W201_V56.html')
    OUT.mkdir(exist_ok=True)
    with (BASE/'Geometrie_V56.csv').open(encoding='utf-8-sig', newline='') as source:
        header, *rows = csv.reader(source, delimiter=';')
    before = [list(r) for r in rows]
    changed = mechanisms.update(atlas)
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
        row[5:12] = [text, source, precision(i), *size, count]
        row[-1] = 'V57'
        entry = [*size, text, 57, title]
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
        slot = m['pbrMetallicRoughness']
        arrays['finish_'+m['name']] = np.array([slot.get('metallicFactor', 1), slot.get('roughnessFactor', 1)])
        arrays['material_'+m['name']] = np.array(m['pbrMetallicRoughness'].get('baseColorFactor', [1, 1, 1, 1]))
    np.savez_compressed(OUT/'piese.npz', **arrays)
    order = {i: k for k, i in enumerate(changed)}
    with (OUT/'Geometrie_V57.csv').open('w', encoding='utf-8-sig', newline='') as target:
        csv.writer(target, delimiter=';').writerows([header]+sorted(rows, key=lambda r: order.get(int(r[0]), 10**6)))

    def swap(text, old, new):
        assert text.count(old) == 1, (old, text.count(old))
        return text.replace(old, new)
    atlas.pre = swap(swap(atlas.pre, 'ATLAS 3D 56', 'ATLAS 3D 57'), 'W201 Atlas V56', 'W201 Atlas V57')
    post = swap(atlas.post, "entry[4]===56?", "entry[4]===57?'PIESE ȘI CORECTURI V57':entry[4]===56?")
    post = swap(post, "v[4]===56?v[5]:", "v[4]===57?v[5]:v[4]===56?'V56 · '+v[5]:")
    n = sum(r[-1] == 'V56' for r in before)
    label = [f'V56 · {k} COMPONENTE' for k in range(n, n+80) if f'V56 · {k} COMPONENTE' in post]
    post = swap(post, label[0], f'V57 · {len(changed)} COMPONENTE')
    assert post.count('5[0-245])/') == 2
    atlas.post = post.replace('5[0-245])/', '5[0-2456])/')
    narrow(atlas)
    freed = compact(atlas)
    atlas.save(OUT/'W201_V57.html')
    print('V57', len(changed), 'piese,', sum(int(r[11]) for r in rows), 'triunghiuri,', len(rows), 'poziții •', round(freed/2**20, 1), 'MB nefolosiți scoși')


if __name__ == '__main__':
    build()
