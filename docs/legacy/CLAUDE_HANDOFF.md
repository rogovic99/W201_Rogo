# W201 Atlas 3D · Handoff pentru Claude

## Prompt de pornire

> Continuă W201 Atlas V3 în directorul extras, pe o copie de lucru. Obiectivul este un atlas 3D offline pentru Mercedes 190 D 2.5 standard, facelift 1989, cu buget zero. Începe prin a rula verificarea dimensională și a inspecta vizual modelul din profil, din față, din spate și de sus. Păstrează cele nouă cote verificate. Compară cu planșa numai reperele comune versiunilor. Îmbunătățește îmbinările panourilor, forma geamurilor și ansamblurile selectabile, apoi verifică legăturile EPC. Modifică sursele, regenerează livrabilele, testează fluxurile și raportează concis în română ce ai verificat, ce este estimat și ce a rămas. Păstrează funcționarea fără server, servicii plătite sau conturi.

## Obiectiv și surse

Modelul reprezintă tipul de serie 201.126, cu motor diesel aspirat OM602.911 cu cinci cilindri, cutie manuală cu cinci trepte și volan pe stânga. Nu reproduce uzura sau modificările unui exemplar individual. Scopul este identificarea vizuală și explorarea ansamblurilor. Geometria procedurală nu are precizie de fabricație. Pot exista suprafețe deschise, intersecții și poziții aproximative. Dezasamblarea vizuală nu indică pașii de intervenție în service.

* [Omologarea elvețiană ASTRA 1M2212](https://opendata.astra.admin.ch/ivzod/2000-Typengenehmigungen_TG_TARGA/2310-pdf-Drucke_TG_1985-1995/2312-deutsch/1M2212_D.pdf) dă cotele principale și intervalele de ecartament pentru 190 D 2.5. Folosește valorile de serie din tabelul principal.
* [Fișa Mercedes Clubs pentru tipul 201.126 după septembrie 1988](https://service.mercedesclubs.de/index.php?catid=401&id=702%3A190d25kat&view=article) precizează ecartamentele nominale. Versiunea standard are anvelope 185/65 R15. Valorile Sportline diferă.
* **Referința principală este standard.gif**, planșa comună care include explicit 190 D 2.5. În viewer apasă **Cote** și reglează opacitatea. Axele sunt la 465 și 1476 px, solul la 1563 px. Pentru fiecare pixel (u, v) din profil folosește X = −1,456 + (u − 465) × 2,665 / 1011 și Z = (1563 − v) × 2,665 / 1011 în metri. Desenul indică 1390 mm înălțime și ecartamente de 1437 și 1418 mm. Modelul păstrează înălțimea specifică tipului și ecartamentele nominale din tabel. Păstrează diferențele vizibile în suprapunere.
* Referința secundară, `blueprint.gif`, este etichetat **190 E 2.5‑16**. Are ampatament comun, dar lungime 4.430 mm, consolă față 750 mm, lățime 1.706 mm și înălțime 1.361 mm. Aliniază separat vederea laterală pe centrele roților. Păstrează scara prin raportul 2.665 mm împărțit la distanța dintre axe în pixeli. Verifică montanții, geamurile, muchiile și liniile panourilor. Evită copierea eleronului, a pragurilor sportive sau a barelor specifice acestei variante.
* Arhiva `EPC_W201.zip` conține datele extrase din catalogul epc.mba. Păstrează arhiva întreagă la rădăcina proiectului pentru reconstrucție. Înainte de publicare verifică drepturile asupra desenelor și elimină identificatorii personali din copii sau legături.

## Repere dimensionale de păstrat

| Mărime | Țintă în mm |
| :--- | ---: |
| Lungime | 4.448 |
| Lățime fără oglinzi | 1.690 |
| Lățime cu oglinzi din planșa standard | 1.851 |
| Înălțime | 1.375 |
| Ampatament | 2.665 |
| Consolă față | 768 |
| Consolă spate | 1.015 |
| Ecartament față | 1.441 |
| Ecartament spate | 1.421 |

Coordonatele de modelare sunt în metri. X crește de la bot spre portbagaj, Y negativ este stânga mașinii, Z pozitiv este în sus. În modelul final, extremitățile sunt la X ±2,224 m, centrele punților la X −1,456 m și +1,209 m. Planul solului este Z = 0. GLB folosește axa Y verticală. La compararea caroseriei cu imaginile, folosește proiecția ortografică și păstrează o captură pentru fiecare vedere.

## Cum reconstruiești

Deschide `W201_V3.html` în Edge sau Chrome cu WebGL 2 pentru inspecția inițială. Este un fișier autonom. Pentru regenerare, folosește Blender 5.3.1 și Python 3, din directorul extras. Comenzile PowerShell presupun că executabilele sunt în PATH. Oprește secvența la orice eroare. Generarea rescrie exporturile și dezactivează versiunile de rezervă Blender în procesul de export.

```powershell
python -X utf8 check.py
blender -b --factory-startup --python-exit-code 1 --python model.py
python -X utf8 check.py
python -X utf8 pack.py
blender -b --factory-startup W201.blend --python-exit-code 1 --python studio.py
```

Dacă Blender nu este în PATH, înlocuiește `blender` cu `& 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'`. Pentru modificări exclusiv de interfață, rulează doar `pack.py` dacă `scene.js` este deja generat. Deschide apoi din nou fișierul HTML rezultat.

| Fișier | Responsabilitate |
| :--- | :--- |
| `model.py` | Inițializare Blender, primitive, registrul de grupe și piese. Rulează modulele în ordine, în același spațiu de nume. |
| `body.py` | Panouri, geamuri, profile, faruri, stopuri, oglinzi și grilă. |
| `chassis.py` | Roți, suspensie, frâne, motor, alimentare, transmisie și evacuare. |
| `interior.py`, `detail.py`, `bay.py` | Habitaclu, elemente electrice, direcție, detalii mecanice și compartiment motor. |
| `refine.py` | Piese suplimentare, corecții locale și transformarea `project(k, co)` după evaluarea geometriei. |
| `blueprint.py` | Funcția `shape` aplică transformarea din refine.py și ajustează profilul, montanții, barele și blocurile optice. |
| `export.py` | Aplică ajustările finale prin `final(k, v)`, reunește geometria după numele piesei și scrie `W201.blend`, `W201.glb` și `scene.js`. |
| `index.html`, `pack.py` | Șablonul WebGL 2 și împachetarea datelor 3D și EPC în `W201_V3.html`. |
| `check.py` | Măsoară GLB prin limitele geometriei și translațiile nodurilor. |
| `studio.py` | Cameră, lumini, transparență și randare Cycles în `W201.png`. |

### Contractul dintre geometrie și interfață

* `group()` alege colecția. `part()` definește numele unic și deplasarea pentru vederea explodată. Fiecare componentă se reunește după denumire. Verifică variabila globală `key` după schimbarea piesei curente. Schimbările făcute exclusiv în Blender se pierd la regenerarea procedurală.
* Denumirile sunt folosite la clasificare, selecție, mișcare și asocierea schemelor. Dacă redenumești un obiect, verifică și `refine.py`, `pack.py`, `index.html` și `check.py`. Indicele piesei depinde de ordinea din registru.
* `scene.js` conține lista de repere și triunghiurile comprimate gzip, codificate Base64. Fiecare vârf ocupă 16 octeți, în ordine little endian. Poziția începe la 0, trei int16 în unități de 0,1 mm. Normala începe la 6, trei int8 normalizate. RGB începe la 9, trei uint8. ID este uint16 la 12, materialul uint8 la 14, ultimul octet este rezervat. Formatul Python este `<hhhbbbBBBHBB`.
* Starea pieselor este transmisă shaderului prin textură. La selecție testează explicit și ID peste 255. Verifică funcționarea capacului motorului, a ușilor, transparenței și izolării după orice modificare a pivoturilor.
* `check.py` presupune noduri fără rotații, scalări sau ierarhii suplimentare. Dacă introduci astfel de transformări, actualizează verificarea pentru coordonatele globale. Toleranța numerică internă de 0,12 mm privește exclusiv cele nouă cote. Exportul ajustează anvelopa dimensională, deci trecerea testului nu garantează contururi sau piese fidele.

## EPC și nivelul de încredere

V3 are 260 de obiecte în 12 grupe. Asocierea inițială din `pack.py` trimite 221 de obiecte către 74 de subgrupe distincte. Celelalte 39 nu au corespondent direct în această mapare. Recitește rezultatul împachetării după fiecare schimbare.

**O legătură cu o subgrupă nu confirmă codul OEM al piesei.** Funcția `match()` clasifică după nume și folosește poziția în `Catalog.json`. Ordinea fișierului contează. Valoarea −1 indică lipsa legăturii. Unele liste se aplică mai multor planșe. Catalogul include și alte configurații. Verifică poziția, partea, condițiile de echipare și limitele de serie înainte să marchezi un cod drept confirmat. Păstrează variantele distincte.

Exportul are 44 de grupe, 158 de subgrupe, 191 de imagini, dintre care trei goale, și 3.900 de coduri distincte cu prefix A sau N. Catalogul începe la grupa 24. Piesele interne OM602.911 sunt aproximări și necesită documentație suplimentară. Nu extrapola piesele motorului pe benzină din desenul de referință.

## Ordinea recomandată a următoarelor intervenții

1. Compară toate cele patru proiecții cu desenul. Inspectează în special racordurile dintre aripă, semnalizator și bară, decupajul ușii spate, muchia capotei și contactul roților cu solul. Verifică dacă scaunele, parasolarele sau ornamentele intersectează geamurile.
2. Verifică cinematic fiecare ușă cu geamul, mânerul, oglinda și panoul interior. Păstrează separat balamalele fixe și mobile. Controlează deschiderea capotei simultan cu dezasamblarea.
3. Stabilizează asocierile EPC prin identificatori persistenți pentru grupă, subgrupă și fișier. Începe cu grila, farurile, barele și suporturile motorului. Adaugă poziția din desen și sursa pentru fiecare cod verificat.
4. Caută separat catalogul motorului aspirat 602.911. Înainte de detalierea injecției sau distribuției, compară montajul cu fotografii și secțiuni tehnice. Marchează explicit ce rămâne aproximativ.

La predare verifică cele nouă cote, concordanța obiectelor GLB cu registrul, încărcarea HTML fără rețea, căutarea după nume și cod, deschiderea planșei corespunzătoare, resetarea selecției, izolarea, vizualizarea de dedesubt și glisorul la ambele capete. Livrează sursele reproductibile, exporturile și o listă scurtă a limitelor rămase.
