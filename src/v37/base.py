"""Cititorul V18 și căile reviziei curente."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
for name in ('v18', 'v26', 'v35', 'v36'):          # atlas, literele FONT, contururi, plafoniera
    sys.path.append(str(HERE.parent/name))
from atlas import Atlas

BASE = HERE.parent/'v36/generated'
LINER = HERE.parent/'v35/generated/W201_V35.html'   # căptușeala netăiată, reperul plafonierei
OUT = HERE/'generated'
