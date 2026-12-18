# Jurnal de predare

## V17 • 18 decembrie 2026

Codex • codex/sacco • bază V16 (9d09d45) • ID-uri rezervate 137–144 • [prima etapă V17](V17.md), în lucru.

Am adaptat suporturile și inserțiile bandourilor laterale la suprafețele V16. Planșa 69/060 indică pozițiile EPC. Toate cotele sunt estimate. Codul și testele sunt în src/v17, referințele în docs/Surse.csv și docs/SURSE.md, iar atlasul, inventarul, Blender, USDZ și două randări în src/v17/generated. Livrările anterioare rămân intacte.

Au trecut tests/current.py (V13–V16), check.py (1.250 poziții, 182 ansambluri, 2.502.202 triunghiuri, indici, orientare, gabarite, simetrie și contact) și test_mobile.py în Chrome la 430 × 932. USDZ redeschis fără dependențe lipsă. Blender 5.3.1 redeschis cu 43.446 triunghiuri pe cele opt obiecte. Am inspectat randările scenelor 51 și 52. Rămân de verificat pe mașină varianta, prinderile și traseul exact. Pragul este încă inclus în bandoul ușii față. Fără probă pe iPhone.

## V16 • 18 decembrie 2026

Versiunea de lucru este V16. Codex și Claude pornesc de la aceeași stare pe main. Folosiți ramuri de tip codex/ansamblu și claude/ansamblu și notați ID-urile rezervate înainte de editare. Nu există rezervări inițiale. Exteriorul și panourile Sacco sunt o propunere pentru V17.

| Etapă | Noi | Revizuite | Surse și teste |
| --- | ---: | ---: | --- |
| Motor | 63 | 6 | [V13](V13.md) |
| Injecție | 42 | 11 | [V14](V14.md) |
| Accesorii | 16 | 17 | [V15](V15.md) |
| Tren de rulare | 48 | 44 | [V16](V16.md) |

Fiecare etapă conține identificatorii în parts.json și inventarul în releases. Pentru noile noduri, ID-urile merg de la 1238 la 1406. Vezi și [indexul](Surse.csv).

## V12 • 18 decembrie 2026

Punctul de plecare al arhivei a fost V12. Propunerea pentru etapa următoare este OM602.911, începând cu blocul motor, chiulasa, arborele cotit, pistoanele, distribuția și baia de ulei. Proprietarul preferă acuratețea geometrică și acceptă folosirea fotografiilor externe.

| Versiune | Componente revizuite în etapă | Obiectiv |
| --- | ---: | --- |
| V9 | 40 | Admisie, injecție și alte repere |
| V10 | 54 | Frâne, arcuri și amortizoare |
| V11 | 54 | Brațe, fuzete și direcție |
| V12 | 66 | Cutie, cardan, ASD, planetare |

## Format pentru o intrare nouă

Data, autorul, versiunea de pornire, ramura, ansamblul, ID-urile rezervate, starea, sursele, cotele confirmate, ipotezele, fișierele modificate, rezultatele verificărilor și ce rămâne deschis.
