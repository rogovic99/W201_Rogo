"""Materiale noi, după culorile din fotografiile pieselor demontate."""


def material(name, color, metal, rough):
    return dict(name=name, pbrMetallicRoughness=dict(baseColorFactor=[*color, 1], metallicFactor=metal, roughnessFactor=rough))


NEW = [material('Plastic albastru deschis (role)', (.03, .21, .72), 0, .38),
       material('Izolație verde (cablu motor geam)', (.02, .42, .06), 0, .42),
       material('Plastic roșu portocaliu (clemă)', (.78, .07, .02), 0, .42),
       material('Tablă pasivată măslinie', (.36, .33, .19), .72, .42),
       material('Plastic alb îngălbenit', (.68, .62, .46), 0, .45)]
BLUE_ROLL, GREEN_WIRE, ORANGE, OLIVE, AGED = range(246, 251)


def add(atlas):
    assert len(atlas.g['materials']) == BLUE_ROLL
    atlas.g['materials'].extend(NEW)
