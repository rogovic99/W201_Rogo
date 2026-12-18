# W201 Atlas 3D

Mercedes Benz 190 D 2.5 din 1989 • 201.126 • OM602.911 • volan pe stânga • cutie manuală cu cinci trepte • ABS și ASD • fără climatizare.

[Atlas V12](releases/v12/W201_V12.html) · [Galerie offline](Galerie.html) · [Blender](releases/v12/W201_V12.blend) · [iPhone](releases/v12/W201_V12.usdz) · [Inventar](releases/v12/Geometrie_V12.csv)

V12 include 182 de ansambluri în registru, 1.081 de intrări pentru componente și 1.981.090 de triunghiuri. Dintre componente, 214 au fost revizuite în V9 până la V12. O intrare poate grupa mai multe elemente, de exemplu șuruburile unei flanșe. O revizie geometrică nu înseamnă validare dimensională.

## Deschidere

Descarcă local fișierele complete înainte de utilizare. Pentru o clonă viitoare, instalează Git LFS și rulează `git lfs pull` dacă fișierele mari sunt doar pointeri. Deschide HTML în Chrome sau Edge cu WebGL 2. Pe iPhone deschide USDZ în Fișiere. Pentru lucru în Blender folosește scenele 01 până la 25. Subansamblurile V12 au și fișiere USDZ individuale în releases/v12.

## Structură

| Director | Rol |
| --- | --- |
| releases/v12 | Livrare curentă și șase randări |
| releases/v9 | Baza de reconstrucție completă |
| releases/v10 și v11 | Tabele de control și randări pentru reconstrucția incrementală |
| src/common | Citirea atlasului și scrierea noilor primitive |
| src/v10, v11, v12 | Geometrie, atlas, USD, Blender, verificări |
| viewer | Interfața extrasă, lista componentelor, informațiile mașinii și dimensiunile |
| references | 191 de planșe, texturi, galerie, desene și pachetul EPC inițial |
| legacy | Codul inițial și V3 recuperat din arhive |
| docs | Metodă, surse și limitări. Fișierul pentru Claude din legacy descrie V3 |
| tools și tests | Reconstrucție, extragere, împachetare și control |

## Reproducere locală

Comenzi din rădăcina acestui director. Mediul de test a folosit Python 3.12 și Blender 4.3.2 pe Linux. În PowerShell poți folosi `.venv\\Scripts\\python.exe` direct în loc de `python` după crearea mediului.

```sh
python -m venv .venv
# Linux sau macOS
source .venv/bin/activate
# Windows PowerShell, în loc de comanda anterioară
# .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python tests/check.py
python tools/viewer.py extract
python tools/viewer.py pack
python tools/build.py --usd --blender blender
```

Dacă Blender nu este în PATH, folosește calea absolută între ghilimele după `--blender`. Pentru atlas și tabel fără Blender și USD rulează `python tools/build.py`. Pentru a opri procesul după V10 sau V11 adaugă `--to 10` sau `--to 11`. Cu `--render` și `--blender` se refac și randările, inclusiv probele intermediare. Implicit se reutilizează JPEG din livrări. Rulează o singură reconstrucție per copie de lucru. Directorul build/replay este temporar și se suprascrie. Planifică aproximativ 2 GB liberi pentru lucru.

## Alegerea fluxului

* Pentru interfață, editează viewer/head.html, viewer/body.html sau JSON din viewer. Rulează `python tools/viewer.py pack`. Rezultatul este build/atlas.html. Codul JavaScript recuperat este deja compilat. Păstrează notificările de licență.
* Pentru geometrie nouă extrage datele cu `python tools/viewer.py extract`. În build/assets găsești W201_V12.glb, datele EPC, HDRI brut, texturi și JSON. Folosește [metoda](docs/MODELARE.md) și [regulile comune](AGENTS.md). O modificare doar în Blender nu ajunge automat în atlas sau în USDZ.
* Pentru regenerare istorică editează doar într-o copie de lucru. Rezultatele apar în build/replay. Schimbările din viewer nu se aplică automat acestui flux.
* Pentru istoricul anterior V9 vezi [proveniența](docs/SURSE.md). Livrările vechi sunt păstrate și în afara directorului repo, în ZIP.

[Raport de verificare](docs/VERIFICARE.md) · [Surse pe componente](docs/Surse.csv) · [Atribuiri](NOTICE.md)
