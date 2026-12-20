"""Furnir procedural, limitat la placa orizontală. Nuanță și fibră estimate."""
import base64
import numpy as np
from PIL import Image
from base import OUT

NAME = 'Furnir consolă • lac satinat'


def install(atlas):
    x,y = np.mgrid[0:768,0:768]/768
    rng = np.random.default_rng(23)
    grain = x + .008*np.sin(7*y+9*x)+.003*np.cos(17*y-22*x)+.002*np.sin(45*x+3*y)
    tone = np.zeros_like(x)
    for count,weight in [(21,10),(76,8),(174,6),(420,4)]:
        tone += weight*np.interp(grain,np.linspace(-.04,1.04,count),rng.normal(size=count))
    tone += rng.normal(0,3,x.shape)
    rgb = np.clip([154,85,43]+tone[:,:,None]*[1,.76,.44],0,255).astype('uint8')
    path = OUT/'Furnir.png'
    Image.fromarray(rgb).save(path)
    g = atlas.g
    # ca texturile moștenite: imaginea stă în Rt.imgs, iar glTF o cere ca w201img/N;
    # un URI data: ar fi mutat de gltfpack în buffer, iar optimize.mjs ar opri publicarea
    atlas.data['imgs'].append('data:image/png;base64,'+base64.b64encode(path.read_bytes()).decode())
    g['images'].append(dict(name=NAME,uri=f"w201img/{len(atlas.data['imgs'])-1}"))
    g['textures'].append(dict(source=len(g['images'])-1,sampler=1))
    g['materials'].append(dict(name=NAME,pbrMetallicRoughness=dict(
        baseColorTexture=dict(index=len(g['textures'])-1),metallicFactor=0,roughnessFactor=.32)))
    return len(g['materials'])-1
