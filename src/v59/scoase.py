"""Poziții scoase din model fiindcă arătau a doua oară o piesă existentă.

1098, „Carcase roți față (aripi interioare)”: forma ei era căptușeala de plastic 88/015:41, adică aceeași piesă ca 558 și 563. Codurile ei EPC,
62/030:5, 8 și 11, sunt pasajele de tablă, modelate la 64, 65, 69 și 70.
1167, „Suport arc (dom pe lonjeron)”: are același cod ca 67 și 72, 62/030:44. Cupa și aripile sunt o singură presă.
Nodurile rămân în glTF fără geometrie, ca la V49 și V54.
"""
from base import module

IDS = (1098, 1167)
_scoase = module('scoase', 'v49', 'scoase_v49')
_scoase.IDS = IDS
remove = _scoase.remove
