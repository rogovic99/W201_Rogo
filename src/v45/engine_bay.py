"""Reunește modulele V45."""
import brakes
import bulkhead
import cooling
import electrics
import front
import hydraulics
import injection
import intake
import tanks
import owncar
import towers


def update(atlas):
    return {**brakes.update(atlas, hydraulics.PORT), **hydraulics.update(atlas), **electrics.update(atlas), **bulkhead.update(atlas),
            **towers.update(atlas), **owncar.update(atlas), **intake.update(atlas), **tanks.update(atlas), **front.update(atlas), **injection.update(atlas), **cooling.update(atlas)}
