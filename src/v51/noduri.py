"""Pozițiile noi din V51: închiderea centralizată, contactele ușilor, clapetele de aerisire și maneta capotei."""

FIRST = 1413
# ansamblu, secțiune, decalaj în vederea descompusă (m), planșe, [(componentă, repere, decalaj propriu)]
ASSEMBLIES = [
    ('Închidere centralizată', 'Electrice', [0, .45, 0], ['80/045', '82/585'], [
        ('Pompă de vid cu unitate de comandă', ['80/045:5'], [0, .22, 0]),
        ('Cutie din spumă a pompei (două jumătăți)', ['80/045:6'], [0, 0, 0]),
        ('Element ușă față dreapta cu tijă și șuruburi', ['80/045:11', '80/045:14', '80/045:35', '80/045:44'], [0, 0, -.15]),
        ('Element ușă față stânga cu tijă și șuruburi', ['80/045:11', '80/045:14', '80/045:35', '80/045:44'], [0, 0, .15]),
        ('Element ușă spate dreapta cu tijă și șuruburi', ['80/045:17', '80/045:38', '80/045:44'], [0, 0, -.15]),
        ('Element ușă spate stânga cu tijă și șuruburi', ['80/045:17', '80/045:38', '80/045:44'], [0, 0, .15]),
        ('Capac element ușă spate dreapta cu șurub', ['80/045:20', '80/045:23'], [0, 0, -.25]),
        ('Capac element ușă spate stânga cu șurub', ['80/045:20', '80/045:23'], [0, 0, .25]),
        ('Element capac portbagaj cu tijă și șuruburi', ['80/045:26', '80/045:29', '80/045:44'], [.1, 0, 0]),
        ('Capac element portbagaj cu șurub', ['80/045:50', '80/045:53'], [-.1, 0, 0]),
        ('Element clapetă rezervor cu știft și manșon', ['80/045:32', '80/045:41', '80/045:47'], [0, 0, -.15]),
        ('Furtunuri de vid cu coturi, cleme și inele', ['80/045:56', '80/045:59', '80/045:62', '80/045:90', '80/045:93', '80/045:99', '80/045:102', '80/045:105', '80/045:108'], [0, 0, 0]),
        ('Distribuitoare și racord la pompă', ['80/045:68', '80/045:71', '80/045:74'], [0, .08, 0]),
        ('Cablaj închidere centralizată cu conectori și cleme', ['82/585:5', '82/585:8', '82/585:11', '82/585:17', '82/585:23', '82/585:26', '82/585:29', '82/585:32', '82/585:35', '82/585:41'], [0, -.05, 0]),
    ]),
    ('Contacte uși față', 'Electrice', [-.12, .2, 0], ['82/045'], [
        ('Contact ușă față dreapta și capac gaură liberă', ['82/045:56', '82/045:59'], [0, 0, -.1]),
        ('Contact ușă față stânga și capac gaură liberă', ['82/045:56', '82/045:59'], [0, 0, .1]),
    ]),
    ('Aerisire portbagaj', 'Caroserie', [.1, -.4, 0], ['83/165'], [
        ('Clapetă de aerisire dreapta', ['83/165:32'], [0, 0, -.1]),
        ('Clapetă de aerisire stânga', ['83/165:32'], [0, 0, .1]),
    ]),
    ('Manetă deschidere capotă', 'Interior', [.15, 0, 0], ['88/120'], [
        ('Manetă cu șurub și capătul cablului', ['88/120:104', '88/120:107'], [0, 0, 0]),
    ]),
]


def names():
    """(id, ansamblu, secțiune, componentă, repere, numele nodului, decalaj propriu). Părintele unui ansamblu vine după componentele lui."""
    i = FIRST
    for title, group, offset, epc, parts in ASSEMBLIES:
        single = len(parts) == 1
        for k, (label, pos, sub) in enumerate(parts):
            yield i, title, group, label, pos, title if single else f'{title} · {k:02} {label}', sub
            i += 1
        i += not single


NEW = [r[0] for r in names()]


def add(atlas, rows=None):
    g, table = atlas.g, list(names())
    for title, group, offset, epc, parts in ASSEMBLIES:
        look = dict(grupa=group, deplasare=offset, epc=', '.join(epc))
        ids = []
        atlas.data['registry'].append(dict(name=title, group=group, epc=epc, offset=offset, faces=0, subs=[]))
        atlas.data['geo9'][title] = []
        for i, _, _, label, pos, name, sub in (r for r in table if r[1] == title):
            assert len(g['nodes']) == i
            extras = dict(denumire=label, epc_pos=','.join(pos), **(look if len(parts) == 1 else dict(deplasare_sub=sub)))
            g['nodes'].append(dict(name=name, mesh=len(g['meshes']), extras=extras))
            g['meshes'].append(dict(primitives=[]))
            atlas.data['registry'][-1]['subs'].append(dict(name=label, pos=pos))
            atlas.data['geo9'][title].append([])
            ids.append(i)
            if rows is not None:
                rows.append([str(i), group, title, label, ', '.join(pos)]+['']*11)
        if len(parts) > 1:
            g['nodes'].append(dict(name=title, children=ids, extras=dict(look, epc_ids=', '.join(epc), offset=offset)))
            ids = [len(g['nodes'])-1]
        g['scenes'][0]['nodes'] += ids
