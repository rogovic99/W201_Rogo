# W201 Atlas 3D

Mercedes Benz 190 D 2.5 din 1989 • 201.126 • OM602.911 • volan pe stânga • cutie manuală cu cinci trepte • ABS și ASD • fără climatizare.

[Atlas interactiv V61](https://w201-atlas.vercel.app) · [Descrierea V61](docs/V61.md) · [Codul V61](src/v61) · [Indexul pieselor](docs/Surse.csv) · [Greșeli cunoscute](docs/GRESELI.md)

**V61** este versiunea curentă și include 1.355 de poziții, 214 ansambluri și 9.916.970 de triunghiuri. Geometria este o reconstrucție vizuală cu dimensiuni parțial estimate. Folosește Chrome sau Edge cu WebGL 2 pentru atlas.

De la V17 încoace, depozitul păstrează codul, nu și fișierele generate. Acestea se reconstruiesc local în `src/vN/generated`, exclus din Git ([comenzile](#colaborare)). Ultima versiune cu fișiere gata făcute în depozit este V16: [atlas](releases/v16/W201_V16.html) · [Blender](releases/v16/W201_V16.blend) · [iPhone](releases/v16/W201_V16.usdz) · [inventar](releases/v16/Geometrie_V16.csv). Descarcă-le înainte de a le deschide. Pe iPhone, USDZ se deschide din Fișiere.

Randări din livrările V13, V14 și V16:

| Motor | Tren de rulare |
| --- | --- |
| ![Distribuție](releases/v13/Distributie_V13.jpg) | ![Suspensie](releases/v16/SuspensieFata_V16.jpg) |
| ![Injecție](releases/v14/Injectie_V14.jpg) | ![Rulment](releases/v16/Rulment_V16.jpg) |

[V19 · Rafinări exterioare](docs/V19.md) pornește din V18. Pentru atlasul local cu interfața actuală rulează `python tools/ui.py`.

[V20 · Capotă, faruri și traversă](docs/V20.md) include verificarea deschiderii și randările frontale.

[V21 · Ștergător și rosturi](docs/V21.md) reface ștergătorul și corectează suprapunerile și golurile de la exterior.

[V22 · Scaune față](docs/V22.md) reface șezuturile, spătarele și tetierele.

[V23 · Bord, volan și consolă](docs/V23.md) adaptează interiorul după fotografia mașinii.

[V24 · Profilul bordului și consola cu patru geamuri electrice](docs/V24.md) revizuiește poziția comenzilor și geometria planșei.

[V25 · Volan, manetă, contact și schimbător](docs/V25.md) include detalii verificate în prim-plan.

[V26 · Instrumente diesel, ventilație, încălzire, radio digital și volan](docs/V26.md) include nouă vederi de control.

[V27 · Instrumente de 190 D 2.5 și spițele volanului](docs/V27.md) detaliază reperele fotografice și estimările.

[V28 · Scaune față și cotieră după fotografii de 190 D](docs/V28.md) revizuiește 19 componente.

[V29 · Bancheta spate](docs/V29.md) reface perna, spătarul, cadrul și prinderile după fotografii din mai multe unghiuri.

[V30 · Centurile spate](docs/V30.md) adaugă rulouri, ghidaje, chingi și închizătoare adaptate banchetei V29. Cele opt randări includ vederi de ansamblu și detalii ale pieselor izolate.

[V31 · Centurile față](docs/V31.md) reface cele zece componente după fotografii de piese demontate și de interioare W201.

[V32 · Trecerile centurilor prin montanții B](docs/V32.md) adaugă fantele chingilor, locașurile pivoților și plăcile de reglaj pe ambele părți.

[V33 · Ornamentele montanților B și glisorul centurii](docs/V33.md) reface ornamentul lung, capacul de prag și glisorul după piese demontate, inclusiv un capac de pe un 190 D.

[V34 · Baza montanților B, pragurile și relieful materialelor](docs/V34.md) lărgește montanții și pragurile după proporțiile din fotografii, reface ornamentele de prag și adaugă granulația plasticului și țesătura centurii.

[V35 · Fețele de uși](docs/V35.md) reface panourile, cotierele, mânerele, buzunarele și comutatoarele după piese demontate, inclusiv un panou și un mâner albastre.

[V36 · Plafonul](docs/V36.md) reface traversa din față, parasolarele, plafonierele, oglinda și mânerele după piese demontate, multe de pe un 190 D cu interior albastru.

[V37 · Comenzile de la bord](docs/V37.md) reface comutatorul de lumini, contactul, carcasa coloanei, comenzile de încălzire și scrumiera după fotografii și adaugă martorii roșii ai plafonierei.

[V38 · Montanții, spătarul și centurile spate](docs/V38.md) reface ornamentele montanților A și C, trece centurile spate prin fantele lor, coboară spătarul la nivelul poliței și duce căptușeala până la lunetă.

[V39 · Deschiderile ușilor](docs/V39.md) reface flanșele, bordura textilă albastră și chederele ușilor pe contururi continue, fără treptele din V8.

[V40 · Polița spate și scrumiera](docs/V40.md) reface polița cu trusa și difuzoarele, scrumiera spate și capacul de sub bord după piese demontate.

[V41 · Torpedoul, cotiera, covorașele și pedalele](docs/V41.md) reface torpedoul cu tot cu cutie și mecanism, articulația cotierei, covorașele și pedalierul după piese demontate.

[V42 · Exteriorul](docs/V42.md) reface barele, pragurile, aripile față, grila, mânerele, banda decorativă, stopurile, capacele de roți, oglinzile și carenajele după desenul de fabrică și fotografii.

[V43 · Încălzirea și ventilația](docs/V43.md) reface unitatea de încălzire, ventilatorul, circuitul de apă, conductele de aer, spatele comenzilor și căptușelile consolei după piese demontate.

[V44 · Finisajul barelor](docs/V44.md) trece spoilerul din față și fusta din spate din negru în culoarea panourilor Sacco. Neagră rămâne numai banda de protecție.

[V45 · Compartimentul motor](docs/V45.md) așază motorul înclinat cu 15° spre dreapta, cu chiulasa, distribuția și fuliile după manualul de reparații, și reface servofrâna, pompa, unitatea ABS, cutia de siguranțe, releul de bujii, pereții despărțitori, turnurile amortizoarelor față, lonjeroanele, bateria, capacul motorului, fața motorului, pompa și rezervorul hidraulicii ASD, vasul de expansiune, rezervorul spălătorului, conductele de injecție, mecanismul accelerației, galeria de admisie, supapa EGR, filtrul de motorină, filtrul de ulei, cablajele, alternatorul, pompa de servodirecție, suporții motorului, conducta de încălzire, radiatorul, traversa din față, chederul și admisia filtrului de aer, după piese demontate și fotografii, inclusiv ale mașinii proprietarului.

[V46 · Mecanismele ușilor, capotei și portbagajului, direcția, bordul, consola, peretele despărțitor și pedalele](docs/V46.md) reface macaralele geamurilor, balamalele, opritoarele, broaștele, tijele, tabla interioară a ușilor și a capacului portbagajului, montantul B, balamalele, încuietorile, direcția, de la volan la bielete, planșa de bord, ceasurile, consola centrală, peretele despărțitor, podeaua picioarelor și pedalele, după piese demontate și planșele EPC.

[V47 · Farurile, semnalizatoarele, masca, stopurile, lămpile de număr și claxoanele](docs/V47.md) reface lămpile cu tot cu interior, masca și baghetele ei, locașul semnalizatoarelor din aripi și claxoanele, după piese demontate, două mașini fotografiate și planșele EPC.

[V48 · Piesele ascunse](docs/V48.md) reface puntea spate cu brațe, cadru și diferențial, evacuarea, scuturile termice, podeaua văzută de jos, lonjeroanele din spate, locașul roții de rezervă, conductele, frâna de mână până la saboți, rezervorul, volanta cu două mase, ambreiajul, cutia de viteze cu schimbătorul, spatele motorului, electromotorul și puntea față cu fuzete, brațe și traversă, și așază toate roțile la ET 49, după o mașină fotografiată de dedesubt, piese demontate și planșele EPC.

[V49 · Greșelile din listă, reparate](docs/V49.md) mută lonjeroanele din față și direcția la locul lor, reface senzorul și mufa ABS, filtrul de motorină, pompa de servodirecție, mecanismul accelerației, montantul C, ornamentele broaștelor, bagheta cromată și piesele de sub bord și de pe tunel. Scutul termic al galeriei de evacuare a fost scos la cererea proprietarului. Lista ține evidența a ce este reparat și ce rămâne: [GRESELI.md](docs/GRESELI.md).

[V50 · Aripile din față, geamurile și panourile ușilor](docs/V50.md) netezește aripile din față, coboară geamurile și macaralele în uși, ridică tapițeria ușilor până la linia geamului și pune lateralele spătarului din spate, după un 190 D din 1992 și planșele EPC.

[V51 · Închiderea centralizată și punctele rămase](docs/V51.md) adaugă pompa de vid, elementele, furtunurile și cablajul închiderii centralizate, maneta capotei, contactele ușilor și aerisirea portbagajului. Repară elementul filtrului de aer, panourile de lângă broaște, marginile aripilor, șuruburile consolei și ornamentul din spatele portbagajului.

[V52 · Panoul de climatizare din bord](docs/V52.md) reface banda ventilatorului dintr-o singură bucată, comutatorul de recirculare și buza ramei din jurul inelelor. Închide golurile prin care se vedea suportul alb și coboară radioul sub butoane.

[V54 · Panoul de climatizare fără recirculare](docs/V54.md) scoate comutatorul de recirculare, pe care mașina proprietarului nu îl are, și întinde banda ventilatorului până la capăt.

[V55 · Sticla farurilor turnată dintr-o bucată](docs/V55.md) face striațiile parte din geam, ca pe farul real, iar modul Fotorealist refractă lumina prin ele.

[V56 · Piesele care lipseau](docs/V56.md) adaugă 55 de poziții: ungerea motorului, întinzătorul distribuției, interiorul cutiei, inscripțiile, traversele scaunelor, scurgerile, dopurile, izolațiile și etichetele. Corectează baia de ulei, lanțul de distribuție, arborii cutiei și filtrul de aer.

[V57 · Traversa din spate, bancheta și stemele](docs/V57.md) reface traversa și podeaua de sub banchetă, mută bancheta la locul ei și corectează medalionul cu email de pe grilă, stelele, antena, oglinzile și gura de alimentare.

[V58 · Piesele vechi, refăcute](docs/V58.md) reface 59 de poziții rămase ca blocuri simple: izolația capotei, traversa bordului, coșurile scaunelor, armăturile barelor, flanșa rezervorului, priza de diagnoză, lampa portbagajului, conectoare și prinderi.

[V59 · Pasajele roților, tunelul, toba și partea din față](docs/V59.md) pune câte o căptușeală întreagă în fiecare pasaj, cu garnitura și piulițele ei, reface suportul arcului și scoate două poziții care arătau aceleași piese a doua oară. Coboară tunelul cu cardanul, urcă toba centrală și armătura barei din față, mută claxoanele lângă montantul din mijloc și prinde radiatorul cu cleme. În portbagaj, căptușeala devine o singură piesă turnată, iar lampa și triunghiul ajung în capac. Platforma din stânga urcă la nivelul capacului roții, cu cricul lângă ea. La motor, cureaua urmează traseul din manual, cu întinzătorul refăcut.

[V60 · Piesele care mai lipseau](docs/V60.md) adaugă 29 de poziții: termostatul de motorină cu capac, schimbător și furtunuri, garniturile și tampoanele capotei, foliile, plăcile și burdufurile ușilor, ornamentul de sub parbriz, cablul lunetei încălzite, supapa roții de rezervă, cheia și cutiile de rezervă.

[V61 · Bancheta, baza parbrizului și panoul din spate](docs/V61.md) duce perna banchetei până sub spătar, adaugă flanșa pe care este lipit parbrizul și scoate dopurile de sub stopuri, pe care mașina proprietarului nu le are.

## Linkuri directe și motorul în mișcare

Bara de adrese urmează piesa aleasă, de exemplu `#piesa=motor-om602-911/piston-1`. În fișa piesei, butonul cu lanț copiază linkul ei; Mai mult → Copiază linkul vederii păstrează și camera, secțiunea, piesele ascunse și restul stării. Numele din link vin din numele pieselor, deci o redenumire strică linkurile vechi.

Afișare → Motor în mișcare rotește mecanismul OM602.911 după cotele din model: cursă de 84 mm, biele de 149 mm, ordinea 1-2-4-5-3 și lanțul de 126 de zale. Fazele supapelor sunt cele din manualul 602 (05.10-215); cursa lor este estimată. Calculul este în [motor.js](tools/web/ui/motor.js), legătura cu modelul în [motion.js](tools/web/ui/motion.js), iar verificarea în [tests/motor.mjs](tests/motor.mjs).

Butoanele de turație sunt Lent, Ralanti (750 rot/min, valoare aproximativă), 1.500, 2.800 (cuplul maxim) și 4.600 (puterea maximă, după [arhiva Mercedes-Benz](https://mercedes-benz-publicarchive.com/marsClassic/en/instance/ko/190-D-25.xhtml?oid=5517)). Între ralanti și 4.600, cursorul alege orice turație, iar motorul se turează treptat. Sunet, oprit la început, dă drumul la bătăi: câte una la fiecare aprindere în mișcarea lentă și sunet continuu de la ralanti în sus. Peste ralanti, imaginea accelerează mai puțin decât sunetul, altfel pistoanele ar părea că stau. Se poate asculta din habitaclu sau de lângă motor. Sunetul este prelucrat din [diesel mercedes 190 D](https://freesound.org/people/ninebilly/sounds/173011/) (ninebilly, Freesound, CC0), un motor cu patru cilindri: ralantiul de [sunet.py](tools/sunet.py), rearanjat la cinci, iar turațiile de [turatii.py](tools/turatii.py), din turările reale. Nu este o înregistrare a unui OM602, iar habitaclul este un filtru făcut după înregistrări din alte mașini. Redarea este în [sound.js](tools/web/ui/sound.js).

## Colaborare

Citește [AGENTS.md](AGENTS.md), [jurnalul](docs/PROGRES.md), [metoda](docs/MODELARE.md) și [sursele](docs/SURSE.md). Instrucțiunile pentru Claude sunt în [CLAUDE.md](CLAUDE.md). Păstrează repo-ul privat. Modelul și datele EPC pot include identificatorul vehiculului.

Din rădăcina proiectului poți verifica livrările V13–V16 și reconstrui V61. Ai nevoie de Python 3.12 sau mai nou și de Node 20 sau mai nou, fără Blender. `tools/publish.py` reconstruiește pe rând versiunile V17–V61 care lipsesc, apoi face `site/`. Atlasul `W201_V61.html` și inventarul `Geometrie_V61.csv` apar în `src/v61/generated`.

```sh
python -m pip install -r requirements.txt
python tests/current.py
python tools/publish.py
python src/v61/check.py
```

Fișierele USDZ și Blender se fac separat, cu `usd.py` și `studio.py` din fiecare versiune, în ordine de la V17, fiindcă fiecare pornește de la fișierul versiunii precedente. Pentru V61, când fișierele V60 există deja în `src/v60/generated`:

```sh
python src/v61/usd.py
python tools/iphone.py   # varianta ușoară, pentru telefon
blender -b src/v60/generated/W201_V60.blend --disable-autoexec --python-exit-code 1 -P src/v61/studio.py
blender -b src/v61/generated/W201_V61.blend --disable-autoexec --python-exit-code 1 -P src/v61/check_blender.py
```

Reconstrucția V16 din V15, cu `python src/v16/rebuild.py`, a fost testată cu Python 3.12 și Blender 4.3.2. De la V17 încoace, jurnalul menționează Blender 5.3.1.

[Motor V13](docs/V13.md) · [Injecție V14](docs/V14.md) · [Accesorii V15](docs/V15.md) · [Tren de rulare V16](docs/V16.md) · [Sacco și bare V17](docs/V17.md) · [Evacuare și exterior V18](docs/V18.md)

## Pagina web

Atlasul este publicat la [w201-atlas.vercel.app](https://w201-atlas.vercel.app). Ramura `main` de pe GitHub este sursa site-ului:

1. Lucrezi local pe o ramură, dai push și deschizi un pull request. [Fluxul de publicare](.github/workflows/publicare.yml) construiește și verifică atlasul, fără să publice.
2. După integrarea în `main`, același flux construiește cea mai nouă versiune, trimite la Vercel doar `site/` și compară pagina online cu rezultatul.

Între publicări, GitHub păstrează ultimele două versiuni construite și reface numai ce are codul schimbat. Fiecare atlas are lângă el o amprentă a codului din care provine, iar `tools/publish.py` o verifică. Dacă nu s-a publicat nimic timp de șapte zile, GitHub șterge ce a păstrat, iar prima publicare durează din nou circa zece minute, fiindcă pornește de la V17.

Modificările care ating numai documentația nu republică site-ul. Publicarea poate fi repornită din GitHub, la Actions → Publicare atlas → Run workflow. Cu altă ramură decât `main` aleasă acolo, fluxul face o previzualizare la o adresă separată, scrisă în rezumatul rulării, iar site-ul rămâne neschimbat. Fluxul are nevoie de secretul `VERCEL_TOKEN`, creat de proprietar. Nu conecta depozitul din Vercel prin „Connect Git Repository”: ar publica toate fișierele lui.

`python tools/publish.py` face același `site/` pe calculatorul tău, pentru control. Folderul nu intră în Git. Scriptul comprimă modelul pentru web și îl pune într-un fișier separat, care rămâne în browser până la versiunea următoare. Sunetele motorului, galeria și planșele EPC sunt și ele fișiere separate, descărcate doar când sunt folosite. De aceea `site/index.html` nu mai merge deschis direct din folder: pornește `python -m http.server -d site` și intră pe `http://localhost:8000`. Atlasul făcut de `tools/ui.py` rămâne un singur fișier. Tot acum pune interfața din `tools/web/ui` (React și Base UI), prin `tools/ui.py`; atlasele din releases și generated o păstrează pe cea veche. Formele se verifică vârf cu vârf față de atlas, iar livrările rămân neschimbate. Totalul din `site/` trebuie să fie sub 100 MB, limita planului Vercel Hobby. Atlasul necomprimat din generated poate fi mai mare, pentru că nu se încarcă. Ai nevoie de Node 20 sau mai nou și de pachetele din requirements.txt. Dacă GitHub Actions nu este disponibil, publicarea manuală se face cu `npx vercel@latest deploy site --project w201-atlas --prod`.

Proprietarul a aprobat ca datele din atlas să fie publice, dar nu și restul depozitului. Pagina nu apare în motoarele de căutare decât cu `--indexare`.

## Arhiva și instrumentele pentru V12

Secțiunea următoare descrie vechiul flux V12. Pentru lucrul curent folosește src/v61 și [comenzile de mai sus](#colaborare).

## Structură

| Director | Rol |
| --- | --- |
| releases/v13–v16 | Livrările V13–V16: atlas, Blender, USDZ, inventar și randări |
| releases/v12 | Livrare V12 și șase randări |
| releases/v9 | Baza de reconstrucție completă |
| releases/v10 și v11 | Tabele de control și randări pentru reconstrucția incrementală |
| src/common | Citirea atlasului și scrierea noilor primitive |
| src/v10, v11, v12 | Geometrie, atlas, USD, Blender, verificări |
| src/v13–v61 | Câte un director pentru fiecare versiune, cu geometria, reconstrucția și verificările ei |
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

* Pentru interfață, editează `tools/web/ui` și rulează `python tools/ui.py`. Rezultatul este build/W201_VN.html, cu cea mai nouă versiune. Vezi [Pagina web](#pagina-web).
* Pentru codul 3D compilat din V12, editează viewer/head.html, viewer/body.html sau JSON din viewer și rulează `python tools/viewer.py pack`. Rezultatul este build/atlas.html. Păstrează notificările de licență.
* Pentru geometria V12 extrage datele cu `python tools/viewer.py extract`. În build/assets găsești W201_V12.glb, datele EPC, HDRI brut, texturi și JSON. Folosește [metoda](docs/MODELARE.md) și [regulile comune](AGENTS.md). O modificare doar în Blender nu ajunge automat în atlas sau în USDZ.
* Pentru regenerare istorică editează doar într-o copie de lucru. Rezultatele apar în build/replay. Schimbările din viewer nu se aplică automat acestui flux.
* Pentru istoricul anterior V9 vezi [proveniența](docs/SURSE.md). Livrările vechi sunt păstrate și în afara directorului repo, în ZIP.

[Raport de verificare](docs/VERIFICARE.md) · [Surse pe componente](docs/Surse.csv) · [Atribuiri](NOTICE.md)
