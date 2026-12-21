"""Cititorul V18 și căile reviziei curente."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.append(str(HERE.parent/'v18'))
from atlas import Atlas

BASE = HERE.parent/'v32/generated'
OUT = HERE/'generated'

# Traseul chingii și șina vin din V31, profilele comune din V30.
sys.path.append(str(HERE.parent/'v31'))
sys.path.append(str(HERE.parent/'v30'))
