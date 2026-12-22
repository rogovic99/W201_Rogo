"""Cititorul V18 și căile reviziei curente."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.append(str(HERE.parent/'v18'))             # atlas
sys.path.append(str(HERE.parent/'v36'))             # compactare
sys.path.append(str(HERE.parent/'v35'))             # contururi
from atlas import Atlas

BASE = HERE.parent/'v38/generated'
OUT = HERE/'generated'
