"""Reunește modulele V45."""
import airbox
import apron
import brakes
import bulkhead
import cooling
import cowl
import electrics
import finish
import front
import heating
import hydraulics
import injection
import intake
import looms
import mounts
import nose
import tanks
import owncar
import rocker
import towers
import units


def update(atlas):
    out = {**brakes.update(atlas, hydraulics.PORT), **hydraulics.update(atlas), **electrics.update(atlas), **bulkhead.update(atlas),
           **towers.update(atlas), **owncar.update(atlas), **intake.update(atlas), **airbox.update(atlas), **tanks.update(atlas), **front.update(atlas), **rocker.update(atlas), **injection.update(atlas), **cooling.update(atlas), **looms.update(atlas), **heating.update(atlas), **units.update(atlas), **mounts.update(atlas), **nose.update(atlas), **cowl.update(atlas)}
    apron.update(atlas)
    out.update(finish.update(atlas))                                      # după module: schimbă numai materialele
    return out
