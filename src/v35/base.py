"""Cititorul V18 și căile reviziei curente."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.append(str(HERE.parent/'v18'))
from atlas import Atlas

BASE = HERE.parent/'v34/generated'
OUT = HERE/'generated'

# Profilele comune vin din V30.
for v in ('v30',):
    sys.path.append(str(HERE.parent/v))
