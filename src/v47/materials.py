"""Materiale noi, după culorile din fotografiile lămpilor demontate."""
from copy import deepcopy


def material(name, color, metal, rough, alpha=1):
    m = dict(name=name, doubleSided=True, pbrMetallicRoughness=dict(baseColorFactor=[*color, alpha], metallicFactor=metal, roughnessFactor=rough))
    return m if alpha == 1 else dict(m, alphaMode='BLEND')


NEW = [material('Plastic gri verzui (carcasă Bosch)', (.205, .213, .182), 0, .52),
       material('Sticlă striată far', (.88, .92, .92), 0, .1, .22),
       material('Lac chihlimbar (spatele reflectorului)', (.32, .11, .025), .25, .3),
       material('Plastic transparent (lampă număr)', (.72, .76, .77), .05, .12, .42),
       material('Etichetă neagră', (.012, .012, .012), 0, .5),
       material('Șanț de prismă far', (.05, .06, .065), 0, .15, .24),
       material('Portocaliu transparent (semnalizare)', (.85, .16, .004), .05, .12, .42),
       material('Roșu stop (dispersor)', (.47, .003, .014), .05, .15, .95),
       material('Roșu catadioptru (stop)', (.4, .004, .015), 0, .28)]
GREY, FLUTE, AMBERLAC, CLEAR, INK, GROOVE, TINT, RED, REFLEX = range(251, 260)


def add(atlas):
    assert len(atlas.g['materials']) == GREY
    atlas.g['materials'].extend(deepcopy(NEW))
