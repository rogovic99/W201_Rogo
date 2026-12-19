"""Reconstrucție locală V18 din V17. Nu scrie în releases și nu modifică src/v17/generated."""
import csv
import json

import numpy as np

from atlas import Atlas, BASE, OUT
import details
import exhaust
import glass
import rear
import tyres

GALLERY = 'https://angliacarauctions.co.uk/auctions/2706-14-Jun-2025/10297~1-1992-mercedes-190d-auto'
DRAWING = 'Desen cotat 190 D 2.5'
# secțiunea din interfață, referința și precizia pentru fiecare ID
GROUPS = [
    ('Evacuare', (1141, 1142, 1143, 1144, 1049, 1050, 1236), 'EPC 49/285 și desen cotat', 'Poziție din desen, secțiuni estimate'),
    ('Podea și portbagaj', (1114, 1112, 1113, 153, 1013, 1014, 1015, 507, 508, 509, 510, 511), 'EPC 61/045, 88/075 și desen cotat', 'Cote estimate'),
    ('Uși și chedere', (1200, 1201, 1202, 1203, 314, 316, 318, 320, 698, 701, 704, 707, 1409, 1410),
     'EPC 72/060, 73/060 și fotografii 190 D 1992', 'Contur măsurat pe model, secțiuni estimate'),
    ('Anvelope', tyres.IDS, 'Profil V16, 185/65 R15', 'Rafinare fără schimbarea profilului'),
    ('Caroserie exterioară', (741, 12, 78, 79, 1111), 'Fotografii 190 D 1992 și model V17', 'Cote estimate'),
    ('Corecții ascunse', (408, 416, 910, 204, 203, 298, 306, 323, 956, 957, 958, 960, 961, 1103), 'Model V17', 'Mutări și finisaj, fără formă nouă'),
]


def add_bars(atlas, rows):
    for i, side in [(1409, 'dreapta'), (1410, 'stânga')]:
        assert len(atlas.g['nodes']) == i
        name, label = 'Montant geam fix ușă spate '+side, 'Montant și chedere geam fix ușă spate'
        offset = [0, .75 if i % 2 else -.75, 0]
        atlas.g['nodes'].append(dict(name=name, mesh=len(atlas.g['meshes']), extras=dict(
            grupa='Geamuri', denumire=label, deplasare=offset, epc='73/060', epc_pos='73/060:11')))
        atlas.g['meshes'].append(dict(primitives=[]))
        atlas.g['scenes'][0]['nodes'].append(i)
        atlas.data['registry'].append(dict(name=name, group='Geamuri', epc=['73/060'], offset=offset, faces=0,
                                           subs=[dict(name=label, pos=['73/060:11'])]))
        atlas.data['geo9'][name] = [[]]
        rows.append([str(i), 'Geamuri', name, label, '73/060:11']+['']*11)


def build():
    atlas = Atlas(BASE/'W201_V17.html')
    OUT.mkdir(exist_ok=True)
    with (BASE/'Geometrie_V17.csv').open(encoding='utf-8-sig', newline='') as source:
        header, *rows = csv.reader(source, delimiter=';')
    add_bars(atlas, rows)
    changed = {}
    for module in (rear, exhaust, tyres, glass, details):
        result = module.update(atlas)
        assert not set(result) & set(changed), set(result) & set(changed)
        changed.update(result)
    info = {i: g for g in GROUPS for i in g[1]}
    assert set(info) == set(changed), set(info) ^ set(changed)

    by_id = {int(r[0]): r for r in rows}
    members = {}
    for i in sorted(by_id):
        members.setdefault(by_id[i][2], []).append(i)
    registry = {r['name']: r for r in atlas.data['registry']}
    arrays = {}
    for i, text in changed.items():
        title, _, source, precision = info[i]
        parts = atlas.parts(i)
        meshes = [atlas.data_of(p) for p in parts]
        points = np.vstack([v[np.unique(f)] for v, n, f, c, t in meshes])
        size = np.ptp(points, axis=0)[[0, 2, 1]].round(2).tolist()
        count = sum(len(m[2]) for m in meshes)
        row, name = by_id[i], by_id[i][2]
        row[5:12] = [text, source, precision, *size, count]
        if 'fotografii' in source.lower():
            row[13] = GALLERY
        row[-1] = 'V18'
        entry = [*size, text, 18, title]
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
    with (OUT/'Geometrie_V18.csv').open('w', encoding='utf-8-sig', newline='') as target:
        csv.writer(target, delimiter=';').writerows([header]+sorted(rows, key=lambda r: order.get(int(r[0]), 10**6)))

    def swap(text, old, new):
        assert text.count(old) == 1, (old, text.count(old))
        return text.replace(old, new)
    atlas.pre = swap(swap(atlas.pre, 'ATLAS 3D 17', 'ATLAS 3D 18'), 'W201 Atlas V17', 'W201 Atlas V18')
    post = swap(atlas.post, '(v[4]===17&&!p.name.startsWith("Bară ")?p.name:(p.subs[k]?.name||p.name))',
                '(v[4]===18?(list.length===1?p.name:p.name+" · "+(p.subs[k]?.name||"")):v[4]===17&&!p.name.startsWith("Bară ")?p.name:(p.subs[k]?.name||p.name))')
    post = swap(post, "entry[4]===17?", "entry[4]===18?'FORMĂ REVIZUITĂ ÎN V18':entry[4]===17?")
    post = swap(post, "v[4]===17?v[5]", "v[4]===18?v[5]:v[4]===17?'V17 · '+v[5]")
    post = swap(post, 'EXTERIOR V17 · 20 COMPONENTE', f'EXTERIOR V18 · {len(changed)} COMPONENTE')
    assert post.count('/^V1[23456]/') == 2
    atlas.post = post.replace('/^V1[23456]/', '/^V1[234567]/')
    atlas.save(OUT/'W201_V18.html')
    print('V18', len(changed), 'piese,', sum(int(r[11]) for r in rows), 'triunghiuri,', len(rows), 'poziții')


if __name__ == '__main__':
    build()
