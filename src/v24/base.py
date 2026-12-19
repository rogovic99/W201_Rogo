"""Cititorul V18 și căile reviziei curente."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.append(str(HERE.parent/'v18'))
from atlas import Atlas

BASE = HERE.parent/'v23/generated'
OUT = HERE/'generated'

sys.path.append(str(HERE.parent/'v23'))
