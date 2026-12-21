"""Cititorul V18 și căile reviziei curente."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.append(str(HERE.parent/'v18'))
from atlas import Atlas

BASE = HERE.parent/'v35/generated'
OUT = HERE/'generated'

# Uneltele de contur vin din V35.
sys.path.append(str(HERE.parent/'v35'))
