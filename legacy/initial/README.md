# W 201 • Atlas 3D

Studiu independent al modelului 190 D 2.5 din 1989, tip 201.126, cu motor aspirat OM602.911 și cutie manuală. Caroserie albastră, jante cu 15 orificii și volan pe stânga. Ampatamentul folosit este 2,665 m. Geometria este construită procedural, inclusiv piesele mecanice. Modelul nu reproduce un exemplar individual.

## Explorare

Deschide W201.html local într‑un browser recent cu WebGL 2. Tot modelul este inclus. Conexiunea este necesară doar pentru fișele externe de catalog.

* Trage pentru rotire, folosește rotița pentru zoom și butonul din dreapta pentru deplasare.
* Alege o piesă prin clic sau căutare. Dublu clic izolează piesa. Esc resetează scena.
* Încearcă „baie de ulei”, „piston 3” sau „2018802757”. Comanda Centrează estompează piesele din jur.
* Folosește Capotă, Motor, Pistoane și Dedesubt pentru vederi dedicate. Glisorul separă ansamblurile pe direcții ilustrative.

## Fișiere

W201.blend conține colecțiile Blender și câte un obiect pentru fiecare reper. W201.glb oferă geometria și materialele pentru import în alte aplicații. Funcțiile interactive și corespondențele OEM se găsesc în vizualizator. W201.png este randarea de studio.

## Reconstrucție

Lucrează pe o copie a directorului. Reconstrucția scrie din nou fișierele generate. Scripturile au fost testate cu Blender 5.3.1. Din directorul proiectului rulează comenzile de mai jos, cu executabilul Blender disponibil în PATH.

```
blender -b --factory-startup --python-exit-code 1 --python model.py
python pack.py
blender -b --factory-startup W201.blend --python-exit-code 1 --python studio.py
```

model.py încarcă modulele geometrice și export.py. Acesta generează modelul Blender, GLB și datele pentru browser. pack.py combină datele cu index.html. Pentru mai mult de 200 de repere trebuie extins parametrul state din shader, iar pentru peste 255 trebuie adaptate și identificatoarele binare și selecția.

## Limite și referințe

Proporțiile, traseele, numărul pieselor și detaliile interioare sunt aproximative. Unele suprafețe sunt deschise și unele componente se intersectează. Modelul servește orientării vizuale. Nu îl folosi pentru fabricare, măsurători, stabilirea compatibilității sau ordinea operațiilor de service.

Pentru 21 de repere există referințe OEM în interfață, uneori cu mai multe variante sau cu același cod pentru piese repetate. Codurile se verifică separat după VIN, dotări și seria de fabricație.

* [Catalog 201.126 și scheme](https://solocatalog.com/catalogue/mercedes/190-d-2-5-201-126-15c)
* [Date tehnice W201](https://eva2.compu85.net/w201/Resources/201Create/PDF/10002.pdf)
* [Broșură 190 D](https://www.conradantiquario.de/content/automobiles/mercedes/mercedes-190d-1990.html)
