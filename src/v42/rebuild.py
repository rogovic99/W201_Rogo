"""Reconstrucție locală din V41. Export comun pentru atlas, inventar și Blender."""
import csv
import numpy as np
from base import Atlas, BASE, OUT
import arches
import bumpers
import details
import lamps
import handles
import nose
import sides
import stripe
from compact import compact

DRAW = 'desenul cotat de fabrică din references (vedere laterală și din față)'
CARS = '190 D 1992 și 190 E 1991, Anglia Car Auctions'
PARTS = 'Classic Mercedes Parts'
OWNER = 'fotografiile mașinii proprietarului'
GROUPS = [
    ('Aripile față și banda decorativă', (76, 77), f'{OWNER}, Rostul cu ușile din V41, {DRAW}, {CARS}'),
    ('Bandourile laterale', (137, 138, 139, 140, 141, 142, 143, 144), f'{OWNER}, {DRAW}, {CARS}'),
    ('Pragurile', (957, 1099, 1407, 1408), f'{DRAW}, {CARS}'),
    ('Bara față', (148, 149, 150), f'{OWNER}, {DRAW}, {CARS}, barele 42976 și 30900, {PARTS}'),
    ('Bara spate', (153,), f'{OWNER}, {DRAW}, {CARS}'),
    ('Armăturile barelor', (1120, 1121, 1127, 1128, 1129, 1131, 1172), 'Adaptate la volumul barelor din V42 (estimat)'),
    ('Grila radiatorului', (709, 710), f'{OWNER}, {DRAW}, {CARS}, setul de baghete 54563, {PARTS}'),
    ('Mânerele exterioare', (836, 837, 838, 840, 841, 842, 844, 845, 846, 848, 849, 850), f'{OWNER}, {CARS}'),
    ('Banda decorativă și locașurile mânerelor', (78, 79, 874, 1200, 1201, 1202, 1203), f'{OWNER}'),
    ('Oglinzile exterioare', (852, 853, 856, 857), f'{DRAW}'),
    ('Capacele de roți', (326, 327, 330, 331, 334, 335, 338, 339), f'{OWNER}'),
    ('Stopurile', (1084, 1091), f'{OWNER}'),
    ('Carenajele pasajelor față', (1098,), f'Carenajele 54218 (201 884 01 35, 1989) și 14716 (1991), {PARTS}'),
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
    atlas = Atlas(BASE/'W201_V41.html')
    OUT.mkdir(exist_ok=True)
    with (BASE/'Geometrie_V41.csv').open(encoding='utf-8-sig', newline='') as source:
        header, *rows = csv.reader(source, delimiter=';')
    changed = {}
    for module in (sides, bumpers, nose, handles, arches, details, lamps, stripe):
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
        row[-1] = 'V42'
        entry = [*size, text, 42, title]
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
    with (OUT/'Geometrie_V42.csv').open('w', encoding='utf-8-sig', newline='') as target:
        csv.writer(target, delimiter=';').writerows([header]+sorted(rows, key=lambda r: order.get(int(r[0]), 10**6)))

    def swap(text, old, new):
        assert text.count(old) == 1, (old, text.count(old))
        return text.replace(old, new)
    atlas.pre = swap(swap(atlas.pre, 'ATLAS 3D 41', 'ATLAS 3D 42'), 'W201 Atlas V41', 'W201 Atlas V42')
    post = swap(atlas.post, "entry[4]===41?", "entry[4]===42?'FORMĂ REVIZUITĂ ÎN V42':entry[4]===41?")
    post = swap(post, "v[4]===41?v[5]", "v[4]===42?v[5]:v[4]===41?'V41 · '+v[5]")
    post = swap(post, 'INTERIOR V41 · 30 COMPONENTE', f'EXTERIOR V42 · {len(changed)} COMPONENTE')
    assert post.count('3[0-9]|40)/') == 2
    atlas.post = post.replace('3[0-9]|40)/', '3[0-9]|4[01])/')
    narrow(atlas)
    freed = compact(atlas)
    atlas.save(OUT/'W201_V42.html')
    print('V42', len(changed), 'piese,', sum(int(r[11]) for r in rows), 'triunghiuri,', len(rows), 'poziții •', round(freed/2**20, 1), 'MB nefolosiți scoși')


if __name__ == '__main__':
    build()
