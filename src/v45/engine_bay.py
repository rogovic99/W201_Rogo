"""Reunește modulele V45."""
import brakes
import bulkhead
import electrics
import hydraulics


def update(atlas):
    return {**brakes.update(atlas, hydraulics.PORT), **hydraulics.update(atlas), **electrics.update(atlas), **bulkhead.update(atlas)}
