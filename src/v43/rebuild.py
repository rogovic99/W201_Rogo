"""Reconstrucție locală din V42. Export comun pentru atlas, inventar și Blender."""
import csv
import numpy as np
from base import Atlas, BASE, OUT
import around
import blower
import coolant
import ducts
import heater
import knobs
import lining
from compact import compact

PARTS = 'piese demontate W201, Classic Mercedes Parts'
GROUPS = [
    ('Unitatea de încălzire: carcasa', (362, 363, 364, 365, 372, 374, 375, 378, 379, 380), f'EPC 83/045, unitatea 53893 (190 E 1989), {PARTS}'),
    ('Unitatea de încălzire: radiatorul și țevile', (369, 370, 371), f'EPC 83/045, unitatea 53893 (190 E 1989), {PARTS}'),
    ('Unitatea de încălzire: pârghiile și suporții', (376, 377, 381), f'EPC 83/045 și 83/150, unitatea 53893 (190 E 1989), {PARTS}'),
    ('Ventilatorul', (366, 367, 368), f'EPC 83/045, carcasele 42657, 38862, 36477 și 53892, motorul 53953 (Behr) și capacul 53866, {PARTS}'),
    ('Circuitul de apă', (373, 669, 670, 671), f'EPC 83/045 și 83/180, robinetele 25196 (190 D) și 36574, {PARTS}'),
    ('Conductele de aer spre bord și parbriz', (448, 449, 450, 451, 452, 493), f'EPC 83/165, conductele 30611, 25139 (190 D 1991) și 33584, {PARTS}'),
    ('Conductele de aer ale podelei', (453, 454, 455), f'EPC 83/165, conductele 33580, 25136 (190 D), 33581 și 33582, {PARTS}'),
    ('Mecanismul comenzilor de încălzire', (443, 444, 445, 446), f'EPC 83/150, comutatorul 25192 (190 D, 201 830 02 85), {PARTS}'),
    ('Căptușelile laterale ale consolei', (486, 487, 488, 489), f'EPC 68/300, căptușelile 25261 și 25262 (190 D, albastre) și 42647 (1990), {PARTS}'),
    ('Vecinii instalației', (80, 83, 203, 270, 475, 480, 771, 773, 774, 776, 925, 929, 930, 1189, 1221), 'adaptare la volumul instalației din V43 (estimat)'),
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
    atlas = Atlas(BASE/'W201_V42.html')
    OUT.mkdir(exist_ok=True)
    with (BASE/'Geometrie_V42.csv').open(encoding='utf-8-sig', newline='') as source:
        header, *rows = csv.reader(source, delimiter=';')
    changed = {}
    for module in (heater, blower, coolant, ducts, around, knobs, lining):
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
        if title == 'Vecinii instalației':                # forma lor vine în continuare din sursa veche
            source = f'{row[6]}; {source}'
        row[5:12] = [text, source, "Profil estimat", *size, count]
        row[-1] = 'V43'
        entry = [*size, text, 43, title]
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
    with (OUT/'Geometrie_V43.csv').open('w', encoding='utf-8-sig', newline='') as target:
        csv.writer(target, delimiter=';').writerows([header]+sorted(rows, key=lambda r: order.get(int(r[0]), 10**6)))

    def swap(text, old, new):
        assert text.count(old) == 1, (old, text.count(old))
        return text.replace(old, new)
    atlas.pre = swap(swap(atlas.pre, 'ATLAS 3D 42', 'ATLAS 3D 43'), 'W201 Atlas V42', 'W201 Atlas V43')
    post = swap(atlas.post, "entry[4]===42?", "entry[4]===43?'FORMĂ REVIZUITĂ ÎN V43':entry[4]===42?")
    post = swap(post, "v[4]===42?v[5]", "v[4]===43?v[5]:v[4]===42?'V42 · '+v[5]")
    post = swap(post, 'EXTERIOR V42 · 61 COMPONENTE', f'INTERIOR V43 · {len(changed)} COMPONENTE')
    assert post.count('3[0-9]|4[01])/') == 2
    atlas.post = post.replace('3[0-9]|4[01])/', '3[0-9]|4[0-2])/')
    narrow(atlas)
    freed = compact(atlas)
    atlas.save(OUT/'W201_V43.html')
    print('V43', len(changed), 'piese,', sum(int(r[11]) for r in rows), 'triunghiuri,', len(rows), 'poziții •', round(freed/2**20, 1), 'MB nefolosiți scoși')


if __name__ == '__main__':
    build()
