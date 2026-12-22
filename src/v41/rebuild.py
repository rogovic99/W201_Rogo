"""Reconstrucție locală din V40. Export comun pentru atlas, inventar și Blender."""
import csv
import numpy as np
from base import Atlas, BASE, OUT
import armrest
import floor
import glovebox
import pedals
from compact import compact

PARTS = 'piese demontate W201, Classic Mercedes Parts'
EVO = '190 E Evolution I The MB Market'
GROUPS = [
    ('Torpedoul: capacul', (1149, 1150, 1151), f'EPC 68/210, capacul 25168 (190 D 1991), {PARTS}, și {EVO}'),
    ('Torpedoul: balamale și opritoare', (1152, 1153, 1155, 1156, 1157, 1158, 1159), f'EPC 68/210, capacul 25168 (190 D 1991), {PARTS}'),
    ('Torpedoul: cutia', (1154, 1160), f'EPC 68/210, cutia 42676 (190 E 1990), oglindită pentru volan pe stânga, {PARTS}'),
    ('Torpedoul: lampa și comutatorul', (1161, 1162), f'EPC 82/165 și 82/045, lampa 14727 și comutatorul 33875, {PARTS}'),
    ('Deschiderea din planșă', (203,), f'Planșa 54686, {PARTS}, și {EVO}'),
    ('Articulația cotierei', (503, 504, 505), 'EPC 91/195, instrucțiuni de montaj W201 e.V., octombrie 2012'),
    ('Covorașele față', (774, 776), f'EPC 68/085, covorașul 31562 (201 680 69 62), oglindit, {PARTS}, și {EVO}'),
    ('Covorașele spate', (775, 777), f'EPC 68/085, covorașele 54048 și 54049 (1989), {PARTS}'),
    ('Pedalierul', (916, 917, 918, 919, 920, 921), f'EPC 29/015 și 29/030, piesele 42698, 33710, 30668, 26828, 31129, 30616 și 31780, {PARTS}, și {EVO}'),
    ('Pedala de accelerație', (922, 923), f'EPC 30/015, piesele 42693 și 25178 (190 D 1991), {PARTS}, și {EVO}'),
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
    atlas = Atlas(BASE/'W201_V40.html')
    OUT.mkdir(exist_ok=True)
    with (BASE/'Geometrie_V40.csv').open(encoding='utf-8-sig', newline='') as source:
        header, *rows = csv.reader(source, delimiter=';')
    changed = {}
    for module in (glovebox, armrest, floor, pedals):
        changed.update(module.update(atlas))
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
        row[-1] = 'V41'
        entry = [*size, text, 41, title]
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
    with (OUT/'Geometrie_V41.csv').open('w', encoding='utf-8-sig', newline='') as target:
        csv.writer(target, delimiter=';').writerows([header]+sorted(rows, key=lambda r: order.get(int(r[0]), 10**6)))

    def swap(text, old, new):
        assert text.count(old) == 1, (old, text.count(old))
        return text.replace(old, new)
    atlas.pre = swap(swap(atlas.pre, 'ATLAS 3D 40', 'ATLAS 3D 41'), 'W201 Atlas V40', 'W201 Atlas V41')
    post = swap(atlas.post, "entry[4]===40?", "entry[4]===41?'FORMĂ REVIZUITĂ ÎN V41':entry[4]===40?")
    post = swap(post, "v[4]===40?v[5]", "v[4]===41?v[5]:v[4]===40?'V40 · '+v[5]")
    post = swap(post, 'INTERIOR V40 · 8 COMPONENTE', f'INTERIOR V41 · {len(changed)} COMPONENTE')
    assert post.count('3[0-9])/') == 2
    atlas.post = post.replace('3[0-9])/', '3[0-9]|40)/')
    narrow(atlas)
    freed = compact(atlas)
    atlas.save(OUT/'W201_V41.html')
    print('V41', len(changed), 'piese,', sum(int(r[11]) for r in rows), 'triunghiuri,', len(rows), 'poziții •', round(freed/2**20, 1), 'MB nefolosiți scoși')


if __name__ == '__main__':
    build()
