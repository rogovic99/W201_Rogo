"""Reconstrucție locală din V50. Export comun pentru atlas, inventar și Blender."""
import csv
import numpy as np
from base import Atlas, BASE, OUT
import mechanisms
import noduri
from compact import compact

PLAN = 'EPC 80/045'
CMP = 'Classic Mercedes Parts'
EVO = '190 E 2.5-16 Evolution I (The MB Market)'
GROUPS = [
    ('Închiderea centralizată', tuple(range(1413, 1427)), f'{PLAN} și 82/585, {CMP} 30623, 25313, 25314, 42772, 36637, 53932, 54179, 33694, 41960, 21568 și 43680; traseele sunt estimate'),
    ('Contactele ușilor din față', (1428, 1429, 105, 112, 300, 308), f'EPC 82/045, {CMP} 42991'),
    ('Aerisirea portbagajului', (1431, 1432, 1114), f'EPC 83/165, {CMP} 25245'),
    ('Maneta capotei', (1434,), f'EPC 88/120, {CMP} 25326'),
    ('Ornamentul portbagajului', (556,), 'EPC 69/045, reperul 47'),
    ('Panourile ușilor la broaște', (875, 881, 887, 893, 110, 117, 123, 129), f'EPC 72/030 și 73/030, {EVO}'),
    ('Marginile aripilor', (76, 77, 78, 79, 789, 790, 1200, 1201, 1202, 1203), f'{CMP} 42971, 42972 și 25228; geometria din V8–V50, mutată la piesa ei'),
    ('Șuruburile consolei', (487, 489), 'EPC 68/300, reperele 149, 155 și 158'),
    ('Elementul filtrului de aer', (654, 656, 657), 'Mecatechnic MB00168 (Bosch, 602 094 01 04)'),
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
    atlas = Atlas(BASE/'W201_V50.html')
    OUT.mkdir(exist_ok=True)
    with (BASE/'Geometrie_V50.csv').open(encoding='utf-8-sig', newline='') as source:
        header, *rows = csv.reader(source, delimiter=';')
    before = [list(r) for r in rows]
    noduri.add(atlas, rows)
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
        row[-1] = 'V51'
        entry = [*size, text, 51, title]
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
    with (OUT/'Geometrie_V51.csv').open('w', encoding='utf-8-sig', newline='') as target:
        csv.writer(target, delimiter=';').writerows([header]+sorted(rows, key=lambda r: order.get(int(r[0]), 10**6)))

    def swap(text, old, new):
        assert text.count(old) == 1, (old, text.count(old))
        return text.replace(old, new)
    atlas.pre = swap(swap(atlas.pre, 'ATLAS 3D 50', 'ATLAS 3D 51'), 'W201 Atlas V50', 'W201 Atlas V51')
    post = swap(atlas.post, "entry[4]===50?", "entry[4]===51?'PIESE ȘI CORECTURI V51':entry[4]===50?")
    post = swap(post, "v[4]===50?v[5]:", "v[4]===51?v[5]:v[4]===50?'V50 · '+v[5]:")
    post = swap(post, f'CORECTURI V50 · {sum(r[-1] == "V50" for r in before)} COMPONENTE', f'V51 · {len(changed)} COMPONENTE')
    assert post.count('3[0-9]|4[0-9])/') == 2
    atlas.post = post.replace('3[0-9]|4[0-9])/', '3[0-9]|4[0-9]|50)/')
    narrow(atlas)
    freed = compact(atlas)
    atlas.save(OUT/'W201_V51.html')
    print('V51', len(changed), 'piese,', sum(int(r[11]) for r in rows), 'triunghiuri,', len(rows), 'poziții •', round(freed/2**20, 1), 'MB nefolosiți scoși')


if __name__ == '__main__':
    build()
