"""Banchetă W201, cinci noduri EPC existente."""
import support
from trim import surface

LABELS = {
    131:'Șezut cu două inserții matlasate, colțuri racordate și degajări de centură',
    132:'Cadru ajurat cu nervuri, degajare de tunel și două bride posterioare',
    133:'Două cleme elastice îndoite cu talpă și șurub',
    134:'Spătar cu umeri arcuiți, canale longitudinale și bandă centrală',
    135:'Trei console îndoite cu alezaj, șaibă și șurub',
}


def update(atlas):
    assert len(atlas.g['materials']) == 222
    atlas.g['materials'].append(dict(name='Spumă banchetă W201',doubleSided=True,
        pbrMetallicRoughness=dict(baseColorFactor=[.65,.441,.16,1],metallicFactor=0,roughnessFactor=.93)))
    for i in (131,134):
        v,n,f,m,uv = surface(i==134)
        atlas.parts(i)[:] = [atlas.primitive(mat,v,n,f[m==mat],uv=uv if mat==220 else None)
                             for mat in (220,192,193,222,21) if (m==mat).any()]
    for i,make in [(132,support.frame),(133,support.catches),(135,support.mounts)]:
        parts = atlas.parts(i)
        parts[:] = [atlas.primitive(parts[0]['material'],*make())]
    return LABELS
