"""Reconstrucție locală din V39. Export comun pentru atlas, inventar și Blender."""
import csv
import numpy as np
from base import Atlas, BASE, OUT
import cabin
from compact import compact

PARTS = 'piese demontate W201, Classic Mercedes Parts'
GROUPS = [
    ('Polița spate și rama capacului', (963, 964), f'EPC 68/480, polița 54046 din 190 E 1989, {PARTS}'),
    ('Tava și trusa medicală', (965,), f'EPC 68/480, tava 54025 (201 843 00 07), {PARTS}'),
    ('Difuzoarele din poliță', (981,), 'EPC 82/300, 190 E Evolution I The MB Market'),
    ('Scrumiera spate', (485,), f'EPC 68/300, scrumierele 25169 (190 D 1991) și 36663, {PARTS}'),
    ('Capacul inferior al bordului', (210,), f'EPC 68/180, capacele 42645 și 10408, oglindite pentru volan pe stânga, {PARTS}'),
    ('Textura bordurii ușilor din față', (303, 311), 'Corecție a V39'),
]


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
    atlas = Atlas(BASE/'W201_V39.html')
    OUT.mkdir(exist_ok=True)
    with (BASE/'Geometrie_V39.csv').open(encoding='utf-8-sig', newline='') as source:
        header, *rows = csv.reader(source, delimiter=';')
    changed = cabin.update(atlas)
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
        row[-1] = 'V40'
        entry = [*size, text, 40, title]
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
    with (OUT/'Geometrie_V40.csv').open('w', encoding='utf-8-sig', newline='') as target:
        csv.writer(target, delimiter=';').writerows([header]+sorted(rows, key=lambda r: order.get(int(r[0]), 10**6)))

    def swap(text, old, new):
        assert text.count(old) == 1, (old, text.count(old))
        return text.replace(old, new)
    atlas.pre = swap(swap(atlas.pre, 'ATLAS 3D 39', 'ATLAS 3D 40'), 'W201 Atlas V39', 'W201 Atlas V40')
    post = swap(atlas.post, "entry[4]===39?", "entry[4]===40?'FORMĂ REVIZUITĂ ÎN V40':entry[4]===39?")
    post = swap(post, "v[4]===39?v[5]", "v[4]===40?v[5]:v[4]===39?'V39 · '+v[5]")
    post = swap(post, 'INTERIOR V39 · 19 COMPONENTE', f'INTERIOR V40 · {len(changed)} COMPONENTE')
    assert '3[0-8])/' in post
    atlas.post = post.replace('3[0-8])/', '3[0-9])/')
    narrow(atlas)
    freed = compact(atlas)
    atlas.save(OUT/'W201_V40.html')
    print('V40', len(changed), 'piese,', sum(int(r[11]) for r in rows), 'triunghiuri,', len(rows), 'poziții •', round(freed/2**20, 1), 'MB nefolosiți scoși')


if __name__ == '__main__':
    build()
