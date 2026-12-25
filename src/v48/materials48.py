"""Materiale noi pentru partea de dedesubt, după culorile din fotografii."""
from copy import deepcopy


def material(name, color, metal, rough):
    return dict(name=name, doubleSided=True, pbrMetallicRoughness=dict(baseColorFactor=[*color, 1], metallicFactor=metal, roughnessFactor=rough))


NEW = [material('Mastic PVC bej (podea)', (.235, .195, .13), 0, .8),
       material('Mastic PVC închis (podea)', (.05, .046, .04), 0, .82),
       material('Țeavă de eșapament ruginită', (.105, .062, .045), .3, .74),
       material('Tobă neagră vopsită', (.03, .028, .028), .25, .46),
       material('Rugină', (.11, .05, .026), .2, .84),
       material('Disc zincat pătat', (.42, .41, .36), .5, .5),
       material('Tablă ondulată de aluminiu', (.6, .6, .59), .75, .42),
       material('Fontă vopsită neagră (punte)', (.032, .032, .035), .25, .5),
       material('Plastic portocaliu (traductor rezervor)', (.62, .19, .035), 0, .45)]
PVC, PVCDARK, RUSTPIPE, MUFFLER, RUST, STAINED, ALUSHEET, AXLECAST, ORANGE = range(273, 273+len(NEW))


def add(atlas):
    assert len(atlas.g['materials']) == PVC
    atlas.g['materials'].extend(deepcopy(NEW))
