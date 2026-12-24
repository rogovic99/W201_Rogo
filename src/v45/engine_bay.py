"""Reunește modulele V45."""
import numpy as np

import airbox
import apron
import brakes
import bulkhead
import cooling
import cowl
import drive
import electrics
import finish
import fit
import front
import heating
import head
import hydraulics
import injection
import intake
import looms
import mounts
import nose
import tanks
import owncar
import rails
import rocker
import tilt
import towers
import units


def sound(atlas, i):
    """Scoate triunghiurile strivite de tăierile pe un plan."""
    mesh = atlas.g['meshes'][atlas.g['nodes'][i]['mesh']]
    parts = []
    for p in mesh['primitives']:
        v, _, f, *_ = atlas.data_of(p)
        a, b, c = v[f].transpose(1, 0, 2)
        good = np.linalg.norm(np.cross(b-a, c-a), axis=1) > 1e-4
        parts.append(p if good.all() else atlas.keep(p, good))
    mesh['primitives'] = parts


def update(atlas):
    out = {**brakes.update(atlas, hydraulics.PORT), **hydraulics.update(atlas), **electrics.update(atlas), **bulkhead.update(atlas),
           **towers.update(atlas), **owncar.update(atlas), **intake.update(atlas), **airbox.update(atlas), **tanks.update(atlas), **front.update(atlas), **rocker.update(atlas), **injection.update(atlas), **cooling.update(atlas), **looms.update(atlas), **heating.update(atlas), **units.update(atlas), **mounts.update(atlas), **nose.update(atlas), **cowl.update(atlas)}
    text = {}
    for part in (head, drive, tilt, rails, fit):                                      # motorul se construiește drept, apoi se înclină
        for i, note in part.update(atlas).items():
            text.setdefault(i, note)
    out = {**text, **out}
    apron.update(atlas)
    for i in (637, 793, 797, 1098, 1171, 558, 166):
        sound(atlas, i)
    out.update(finish.update(atlas))                                      # după module: schimbă numai materialele
    return out
