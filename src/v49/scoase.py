"""Piese scoase din model la cererea proprietarului (punctul 23 din docs/GRESELI.md).

822, scutul termic al galeriei de evacuare: nu se vede în fotografiile mașinii proprietarului.
Pagina leagă piesele de listă după ordine, deci copilul ansamblului, rândul din `subs` și fișa din `geo9` ies împreună. Nodul rămâne în
glTF fără geometrie și în afara scenei, ca numerele celorlalte noduri să nu se schimbe.
"""
IDS = (822,)


def remove(atlas, rows):
    """Scoate piesele din atlas și întoarce rândurile de inventar rămase."""
    g = atlas.g
    registry = {r['name']: r for r in atlas.data['registry']}
    for i in IDS:
        node = g['nodes'][i]
        parent, = [n for n in g['nodes'] if i in n.get('children', ())]
        k, name = parent['children'].index(i), parent['name']
        subs, cards = registry[name]['subs'], atlas.data['geo9'][name]
        assert len(subs) == len(cards) == len(parent['children']) and subs[k]['name'] == node['extras']['denumire'], i
        for table in (parent['children'], subs, cards):
            del table[k]
        mesh = node.pop('mesh')
        assert not any(n.get('mesh') == mesh for n in g['nodes']), i
        del g['meshes'][mesh]
        for n in g['nodes']:
            if n.get('mesh', -1) > mesh:
                n['mesh'] -= 1
    return [r for r in rows if int(r[0]) not in IDS]
