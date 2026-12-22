"""Cititorul V18 și căile reviziei curente."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.append(str(HERE.parent/'v18'))
from atlas import Atlas

BASE = HERE.parent/'v33/generated'
OUT = HERE/'generated'

# Ornamentele vin din V33, chinga din V31, profilele comune din V30.
for v in ('v33', 'v31', 'v30'):
    sys.path.append(str(HERE.parent/v))
