"""Cititorul V18 și căile reviziei curente."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.append(str(HERE.parent/'v18'))
from atlas import Atlas

BASE = HERE.parent/'v31/generated'
OUT = HERE/'generated'

# Profile și gravură comune celor două generații de centuri.
sys.path.append(str(HERE.parent/'v30'))
