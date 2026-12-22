"""Cititorul V18 și căile reviziei curente."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
for v in ('v18', 'v26', 'v36', 'v35', 'v40', 'v41'):       # atlas și corpuri, compactare, contururi, plăci, forme
    sys.path.append(str(HERE.parent/v))
from atlas import Atlas

BASE = HERE.parent/'v43/generated'
OUT = HERE/'generated'
