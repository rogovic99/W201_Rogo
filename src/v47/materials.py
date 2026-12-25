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
       material('Roșu stop (dispersor)', (.4, .004, .024), .05, .22),
       material('Roșu catadioptru (stop)', (.6, .002, .034), .1, .2),
       material('Roșu închis (muchii de prismă)', (.13, .001, .008), .05, .2),
       material('Strat roșu transparent (stop)', (.3, .001, .012), 0, .06, .24),
       material('Roșu deschis (inscripții)', (.72, .13, .17), 0, .25),
       material('Chihlimbar (dispersor stop)', (.86, .27, .006), .05, .22),
       material('Chihlimbar închis (muchii de prismă)', (.52, .085, .003), .05, .2),
       material('Strat chihlimbar transparent', (.8, .2, .004), 0, .06, .24),
       material('Chihlimbar deschis (inscripții)', (.95, .5, .12), 0, .25),
       material('Sticlă albă (dispersor mers înapoi)', (.62, .65, .66), .05, .18),
       material('Gri transparent (muchii de prismă)', (.2, .215, .225), .05, .2),
       material('Strat incolor transparent', (.8, .83, .85), 0, .06, .16),
       material('Aluminizare mată (interior stop)', (.36, .355, .34), .6, .42),
       material('Izolație maro (fire far)', (.2, .075, .026), 0, .42),
       material('Text ocru (etichetă semnalizator)', (.38, .25, .012), 0, .45)]
GREY, FLUTE, AMBERLAC, CLEAR, INK, GROOVE, TINT, RED, REFLEX, REDDARK, REDSKIN, REDMARK, AMBER, AMBERDARK, AMBERSKIN, AMBERMARK, PEARL, PEARLDARK, CLEARSKIN, DULL, BROWN, OCHRE = range(251, 251+len(NEW))


def add(atlas):
    assert len(atlas.g['materials']) == GREY
    atlas.g['materials'].extend(deepcopy(NEW))
