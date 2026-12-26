"""Piese scoase din model fiindcă nu sunt pe mașina proprietarului.

499, comutatorul de aer recirculat: proprietarul a confirmat că nu îl are. Nodul rămâne în glTF fără geometrie, ca la V49.
"""
from base import module

IDS = (499,)
_scoase = module('scoase', 'v49', 'scoase_v49')
_scoase.IDS = IDS
remove = _scoase.remove
