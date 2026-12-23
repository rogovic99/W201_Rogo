"""Reunește modulele V45."""
import brakes
import bulkhead
import cooling
import electrics
import finish
import front
import heating
import hydraulics
import injection
import intake
import looms
import mounts
import tanks
import owncar
import towers
import units


def update(atlas):
    out = {**brakes.update(atlas, hydraulics.PORT), **hydraulics.update(atlas), **electrics.update(atlas), **bulkhead.update(atlas),
           **towers.update(atlas), **owncar.update(atlas), **intake.update(atlas), **tanks.update(atlas), **front.update(atlas), **injection.update(atlas), **cooling.update(atlas), **looms.update(atlas), **heating.update(atlas), **units.update(atlas), **mounts.update(atlas)}
    finish.update(atlas)                                      # după module: schimbă numai materialele
    return out
