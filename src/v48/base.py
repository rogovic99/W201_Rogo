"""Cititorul V18 și căile reviziei curente."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
for v in ('v18', 'v26', 'v36', 'v35', 'v40', 'v41', 'v43', 'v45', 'v46', 'v47'):   # atlas, compactare, contururi, plăci, forme, canale, unelte
    sys.path.append(str(HERE.parent/v))
from atlas import Atlas

BASE = HERE.parent/'v47/generated'
OUT = HERE/'generated'
