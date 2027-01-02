# Jurnal de predare

## Încărcarea pe telefon, etapa 3 • 2 ianuarie 2027

Claude • claude/elegant-pascal-gchh8n • de la da43182 (main după PR 41). Fără ID-uri rezervate, geometria nu se schimbă. Proprietarul a confirmat că etapa 1 se încarcă mai repede pe telefon și a cerut etapa 3 înaintea etapei 2. S-au schimbat tools/web/etape.mjs (nou), optimize.mjs, incarcare.js, tools/ui.py, tools/publish.py, viewer.js, StateChips.jsx, Toolbar.jsx și style.css din tools/web/ui, plus tests/publish.py.

- Modelul vine în șase fișiere: 15,2 + 4,6 + 4,6 + 3,5 + 3,9 + 2,7 MB. Primul ajunge pentru prima imagine, deci prima vizită așteaptă circa 19 MB în loc de 38.
- etape.mjs privește mașina din 17 direcții și alege ce acoperă 99,8% din imagine, și prin geamuri. Nu ține cont de numele grupelor.
- Primul fișier are toate piesele, cu nume, materiale și gabarit exact; celor ascunse le lipsește numai forma. Lista, căutarea și catalogul merg de la început.
- Restul vine în fundal, motorul primul, cu procentul afișat sus. O piesă cerută prea devreme, un link direct, Fotorealist, exportul GLB și motorul în mișcare așteaptă modelul întreg. Dacă descărcarea se oprește, apare un buton de reîncercare.
- Reparată o scăpare din etapa 1: pe telefon, ecranul de încărcare prelua stilul barei de jos (aceeași clasă, `bar`).
- Verificarea vârf cu vârf din optimize.mjs durează 25 s în loc de peste 100, cu aceleași rezultate.

V60 în Chromium la 430 × 932, cu randare software, față de site-ul publicat: cu primul fișier singur, patru vederi exterioare diferă vizibil în cel mult 0,2% din pixeli (0,01% în vederea de pornire); cu modelul întreg, șase vederi sunt identice la pixel. Exportul GLB al motorului este identic la octet. Au mai fost probate descărcarea oprită și reluată, a doua vizită, căutarea unei piese ascunse, linkul direct, motorul în mișcare și Fotorealist. Au trecut testele current, publish, ui și motor și tools/publish.py local. Netestat: telefon real și placă grafică reală.

Până sosește restul, cu capota ridicată sau de dedesubt se văd goluri. Rămâne etapa 2.

## Încărcarea pe telefon, etapa 1 • 30 decembrie 2026

Claude • claude/elegant-pascal-gchh8n • de la eb2e0a6 (V60 în main). Fără ID-uri rezervate, geometria nu se schimbă. La cererea proprietarului: pagina se încărca greu pe telefon. S-au schimbat tools/publish.py, tools/ui.py, tools/web/incarcare.js (nou), sound.js, viewer.js, style.css și build.mjs din tools/web/ui, tests/publish.py și publicare.yml.

- Modelul este un fișier separat, păstrat în browser până la versiunea următoare. Descărcarea arată progresul și continuă de unde s-a întrerupt. Pagina în sine are circa 4 MB comprimată.
- Sunetele motorului se descarcă la prima pornire a sunetului.
- După 60 s fără progres apare un mesaj, nu o eroare falsă.
- Normalele și coordonatele de textură rămân compacte. Se convertesc numai pentru Fotorealist și exportul GLB.
- Materialele se compilează și piesele ajung pe placa grafică pe rând, înainte de prima imagine.

V60, veche față de nouă, în Chromium la 430 × 932, cu randare software: cel mai lung blocaj până la prima imagine 8,2 → 2,4 s, date trimise plăcii grafice 260 → 229 MB. Timpul total de pornire nu a scăzut (10,7 și 11,5 s). Cinci vederi diferă cu cel mult 1 din 255 pe canal. Pe V16, exportul GLB al volanului este identic la octet, iar Fotorealist pornește ca înainte. Au fost probate și trei întreruperi ale descărcării, a doua vizită (modelul nu se mai descarcă) și sunetul. site/ are 54,5 MB din 100, față de 66,5.

Au trecut testele current, publish, ui, motor și check, src/v60/check.py și tools/publish.py local. Netestat: telefon real, iPhone și placă grafică reală.

Petele negre de pe uși, văzute la probă de la distanța de pornire pe telefon, sunt reparate la cererea proprietarului (punctul 78 din docs/GRESELI.md). Plăcile amortizoare (1518) stau corect, la circa 2 mm în spatele tablei. Planul apropiat al camerei era însă fix la 6 mm, iar de la 18,5 m adâncimea se rotunjea la circa 3,4 mm. În tools/ui.py, planul se depărtează acum odată cu camera, până la 30 cm. Geometria nu s-a schimbat. Opt vederi au fost comparate înainte și după: petele lipsesc pe toate patru ușile, iar de aproape și din interior imaginea este aceeași.

Rămân etapa 2 (model mai ușor pe telefon, abatere de cel mult 0,1 mm, cu piesa aleasă la detaliul complet) și etapa 3 (încărcare pe rând: exterior, interior, motor). Greutatea normalelor din tools/iphone.mjs (0,0015) este prea mică față de cea recomandată de meshoptimizer (circa 1), deci varianta USDZ ușoară poate avea reflexii deformate; nu a fost schimbată.

## V60 • piesele care mai lipseau • 28 decembrie 2026

Claude • claude/exciting-cerf-kagfew • pornită din V59 unită în main. ID-uri noi: 1501–1505, 1507–1509, 1511, 1512, 1514–1518, 1520, 1521, 1523, 1524, 1526–1530 și 1532–1536; numerele sărite între 1506 și 1537 sunt nodurile de ansamblu. ID-uri schimbate: 147, 468, 670, 751, 757, 763, 769, 914 și 1424; la 773 s-au completat numai reperele EPC. Module: termostat.py, capota.py, fata60.py, usi60.py, luneta.py, parbriz.py și marunte60.py din src/v60. Sursele și estimările sunt în docs/V60.md. Punctele 73–76 din docs/GRESELI.md sunt noi; 75 și 76 rămân deschise. Următorul ID liber este 1538.

Proprietarul a păstrat lumina din fața mașinii în Fotorealist (punctul 46).

Au trecut src/v60/check.py (1.355 de poziții, 9.912.146 de triunghiuri, 1.317 noduri identice cu V59), check_blender.py pe scena echivalentă, făcută din atlasul V59 (66 de contacte noi, fiecare cu motiv), tools/publish.py local și testele current, publish, ui, check și motor. Scenele 506–522 au fost randate. site/ are 66,5 MB din 100. În Chromium am deschis din link direct termostatul de motorină și ornamentul de sub parbriz, fără erori de pagină. Netestat: iPhone și mașina.

La cererea proprietarului am refăcut lanțul USDZ de la V16 la V60 și am adăugat tools/iphone.py, care face varianta ușoară pentru telefon (2.813.232 de triunghiuri, 87 MB, față de 9.912.146 și 231 MB). usd.py din V60 scrie acum toate grupurile pe un singur reper; 13 grupuri rămăseseră alături din versiunile vechi (punctul 77 din docs/GRESELI.md). Fișierele USDZ nu intră în Git.

## V59 • verificarea piesă cu piesă • 28 decembrie 2026

Claude • claude/v59-pasaje-tunel • a unsprezecea parte din V59. ID-uri schimbate: 67, 72 și 550–553. Fără ID-uri noi. Module: portbagaj.py și suport_arc.py. Scenele 454–505 au fost randate din nou și comparate cu fotografiile; rezultatul pe puncte este în docs/V59.md. Cutia de pe pasajul roții din portbagaj și urechea suportului de arc au fost refăcute, iar punctele 8, 63, 64, 65, 68 și 69 au trecut de la „reparat” la „reparat parțial”.

Au trecut src/v59/check.py (1.326 de poziții, 9.762.108 de triunghiuri), check_blender.py pe scena echivalentă, tools/publish.py local și testele current, publish, ui, check și motor. În Chromium am deschis izolat câte o piesă din grupurile schimbate și motorul în mișcare. usd.py nu a rulat, fiindcă lipsește USDZ V58. Netestat: iPhone și mașina.

## V59 • camele, jantele și capacele de roată • 28 decembrie 2026

Claude • claude/v59-pasaje-tunel • a zecea parte din V59, după unirea cu main (PR 37, sunetul motorului). ID-uri schimbate: 13–16, 327, 328, 331, 332, 335, 336, 339, 340, 720, 723, 725, 728, 730, 733, 735, 738, 1013–1015, 1272 și 1276–1295. Fără ID-uri noi. Module: came.py, janta.py și capac.py din src/v59. Sursele sunt în docs/V59.md. Punctele 71 și 72 din docs/GRESELI.md sunt noi și închise.

Viewerul (motor.js, motion.js) citește din model unghiul fiecărei came și ordinea supapelor. La V59 nu mai rotește camele la încărcare; la modelele vechi le rotește ca înainte. Fazele din viewer sunt acum cele din manual.

Au trecut src/v59/check.py (1.326 de poziții, 9.734.524 de triunghiuri, 1.173 de noduri identice cu V58), check_blender.py pe scena echivalentă, tools/publish.py local și testele current, publish, ui, check și motor. site/ are 65,7 MB din 100. studio.py a randat numai scenele noi 498–505. usd.py nu a fost rulat, fiindcă USDZ V58 nu există în mediul de lucru. Pagina a fost deschisă în Chromium, cu motorul pornit.

Punctul 46: în Fotorealist, o lumină în fața mașinii (tools/web/ui/lumina.js), pusă într-un commit separat. Schimbă toate imaginile din acest mod; proprietarul nu a confirmat încă dacă o vrea.

Căutate din nou, fără o sursă bună: consola servopompei, baia OM602.911 din lateral, elementul 1421 montat, locul piesei 25376 și caroseria goală pentru 787, 791, 1104 și 1108.

## V59 • cureaua, întinzătorul și lumina farurilor • 28 decembrie 2026

Claude • claude/v59-pasaje-tunel • a noua parte din V59. ID-uri schimbate: 801, 808, 809, 967, 1343 și 1344. Fără ID-uri noi. Modul: curea.py din src/v59. Sursele sunt în docs/V59.md. Cureaua nu mai trece cu ambele fețe peste fulia pompei de apă. La punctul 46 din docs/GRESELI.md am exclus sticla și plasticul; cauza cea mai probabilă este lumina studioului. Piesele 619, 635 și 637 nu s-au schimbat. Proprietarul nu are fotografii de sub mașină, deci punctele 6 și 70 rămân neconfirmate.

Au trecut src/v59/check.py (1.326 de poziții, 9.511.022 de triunghiuri, 1.217 noduri identice cu V58), tools/publish.py local și testele current, publish, ui, check și motor. În Chromium, pagina se încarcă fără erori, iar motorul se deschide din link direct, cu cureaua și rola văzute din față. site/ are 62,5 MB din 100. studio.py a salvat scena echivalentă, făcută din atlasul V58, și a randat numai scenele noi 494–497; randările mai vechi nu au fost refăcute. check_blender.py (cincisprezece contacte noi, fiecare cu motiv) a trecut pe aceeași scenă; usd.py nu a fost rulat, fiindcă USDZ V58 nu există în mediul de lucru. Întinzătorul a fost pus lângă desenul P13-2075 și lângă fotografiile brațului. Fără test pe mașină sau pe iPhone; tests/mobile.py verifică numai V12 și nu a fost rulat.

Cureaua este cu 96 mm mai scurtă decât cea de catalog, iar brațul mai subțire decât cel real. Ambele țin de locul fuliilor și al capacului, estimate în V45.

## V59 • levierele și barele direcției, fundul băii de ulei • 28 decembrie 2026

Claude • claude/v59-pasaje-tunel • a opta parte din V59. ID-uri schimbate: 170–172, 174–183, 385, 794 și 1406. Fără ID-uri noi. Punctele 2 și 3 din docs/GRESELI.md sunt închise; punctul 6 rămâne deschis, cu 18 mm în loc de 25; punctul 70 este nou. Module: parghii.py și baie.py din src/v59. Sursele sunt în docs/V59.md.

Camera fotografiei 04_1 a fost reconstituită din nou și arată că levierele erau greșite, nu locul casetei. Explicația veche, că electromotorul dieselului ocupă locul, nu se susține: manualul dă același loc pentru motoarele 102 și 602.

Au trecut src/v59/check.py (1.326 de poziții, 9.505.552 de triunghiuri, 1.223 de noduri identice cu V58), tools/publish.py local și testele current, publish, ui, check și motor. În Chromium, pagina se încarcă fără erori, iar caseta se deschide din link direct. site/ are 62,4 MB din 100. studio.py a salvat scena echivalentă, făcută din atlasul V58, și a randat numai scenele noi 491–493; randările mai vechi în care apare baia nu au fost refăcute. check_blender.py a trecut pe aceeași scenă; usd.py nu a fost rulat, fiindcă USDZ V58 nu există în mediul de lucru. Modelul a fost suprapus peste fotografia 04_1. Fără test pe mașină sau pe iPhone; tests/mobile.py verifică numai V12 și nu a fost rulat.

## V59 • suporții filtrului de aer și foaia din față a pasajelor • 28 decembrie 2026

Claude • claude/v59-pasaje-tunel • a șaptea parte din V59. ID-uri schimbate: 64, 69 și 658. Fără ID-uri noi. Punctele 68 și 69 din docs/GRESELI.md sunt închise. Module: suport_filtru.py și prag.py din src/v59. Sursele sunt în docs/V59.md.

Au trecut src/v59/check.py (1.326 de poziții, 9.506.126 de triunghiuri, 1.239 de noduri identice cu V58), tools/publish.py local și testele current, publish, ui, check și motor. În Chromium, pagina V59 se încarcă fără erori, iar suporții și pasajul se deschid din link direct. site/ are 62,4 MB din 100. studio.py a salvat scena echivalentă, făcută din atlasul V58, și a randat numai cele cinci imagini în care apar piesele schimbate; celelalte 32 sunt cele din partea anterioară. check_blender.py (paisprezece contacte noi, fiecare cu motiv) a trecut pe aceeași scenă; usd.py nu a fost rulat, fiindcă USDZ V58 nu există în mediul de lucru. Suporții au fost puși lângă fotografiile 25283 din unghiuri apropiate. Pentru 64 și 69 nu există fotografie a locului gol. Fără test pe mașină sau pe iPhone; tests/mobile.py verifică numai V12 și nu a fost rulat.

Montajul suporților este dedus, iar cotele sunt estimate. Piesa 25376 nu este modelată, fiindcă locul ei nu este confirmat.

## V59 • suporții motorului, raftul pasajului și masa ABS • 28 decembrie 2026

Claude • claude/v59-pasaje-tunel • a șasea parte din V59. ID-uri schimbate: 65, 70, 1116, 1117, 1197, apoi 558, 559, 563 și 564, din aceeași versiune. Fără ID-uri noi. Punctele 8, 63 și 64 din docs/GRESELI.md sunt închise; punctele 68, suporții filtrului de aer, și 69, îmbinarea tablelor pasajului, sunt noi și deschise. Module: suport_motor.py și raft.py din src/v59. Sursele sunt în docs/V59.md. Corectură față de V45: 25376 nu este suportul motorului, ci o piesă din grupa filtrului de aer.

Au trecut src/v59/check.py (1.326 de poziții, 9.469.832 de triunghiuri, 1.242 de noduri identice cu V58), tools/publish.py local și testele current, publish, ui, check și motor. În Chromium, pagina V59 se încarcă fără erori, iar suporții, scutul și masa ABS se deschid din link direct. site/ are 62,4 MB din 100. studio.py, cu cele treizeci și patru de randări, și check_blender.py (treisprezece contacte noi, fiecare cu motiv) au trecut pe scena echivalentă făcută din atlasul V58; usd.py nu a fost rulat, fiindcă USDZ V58 nu există în mediul de lucru. Brațul din dreapta și scutul au fost puse lângă fotografii din unghiuri apropiate. Fără test pe mașină sau pe iPhone; tests/mobile.py verifică numai V12 și nu a fost rulat.

Cotele sunt estimate din fotografii. Brațul din stânga și locul prinderii masei ABS nu au fotografie. Ce a rămas din listă este la sfârșitul documentului versiunii.

## V59 • podeaua portbagajului, cricul și triunghiul • 27 decembrie 2026

Claude • claude/v59-pasaje-tunel • a cincea parte din V59. ID-uri schimbate: 507–513, 549, 552, 553, 1114. Fără ID-uri noi. Punctul 66 din docs/GRESELI.md este închis. Punctul 67 este retras: piesa din stânga broaștei, luată drept element de închidere, este clema triunghiului 513. Modul: podea59.py din src/v59. Sursele sunt în docs/V59.md.

Au trecut src/v59/check.py (1.326 de poziții, 9.457.424 de triunghiuri, 1.247 de noduri identice cu V58), tools/publish.py local și testele current, publish, ui, check și motor. În Chromium, pagina V59 se încarcă fără erori, iar podeaua, cricul și triunghiul se deschid din link direct. site/ are 62,3 MB din 100. studio.py, cu cele douăzeci și nouă de randări, și check_blender.py (unsprezece contacte noi, fiecare cu motiv) au trecut pe scena echivalentă făcută din atlasul V58; usd.py nu a fost rulat, fiindcă USDZ V58 nu există în mediul de lucru. Podeaua, cricul și triunghiul au fost puse lângă fotografii din unghiuri apropiate. Fără test pe mașină sau pe iPhone; tests/mobile.py verifică numai V12 și nu a fost rulat.

Cotele sunt estimate din fotografii, iar locul cheii, al husei și al sculelor mici este ales unde au loc. Ce a rămas din listă este la sfârșitul documentului versiunii.

## V59 • căptușeala și lampa portbagajului • 27 decembrie 2026

Claude • claude/v59-pasaje-tunel • a patra parte din V59. ID-uri schimbate: 279, 324, 549–554. Fără ID-uri noi. Punctul 65 din docs/GRESELI.md este închis; punctele 66 (înălțimea capacului roții de rezervă) și 67 (partea elementului de închidere) sunt noi și deschise. Module: portbagaj.py și lampa.py din src/v59. Sursele sunt în docs/V59.md.

Au trecut src/v59/check.py (1.326 de poziții, 9.431.066 de triunghiuri, 1.255 de noduri identice cu V58), tools/publish.py local și testele current, publish, ui, check și motor. În Chromium, pagina V59 se încarcă fără erori, iar căptușeala și lampa se deschid din link direct. site/ are 62,2 MB din 100. studio.py, cu cele douăzeci și trei de randări, și check_blender.py au trecut pe scena echivalentă făcută din atlasul V58; usd.py nu a fost rulat, fiindcă USDZ V58 nu există în mediul de lucru. Căptușeala și lampa au fost puse lângă fotografii din unghiuri apropiate. Fără test pe mașină sau pe iPhone; tests/mobile.py verifică numai V12 și nu a fost rulat.

Cotele sunt estimate din fotografii, iar căptușeala este comprimată pe lungime după caroseria din model. Ce a rămas din listă este la sfârșitul documentului versiunii.

## V59 • traversa bordului și prinderea coloanei • 27 decembrie 2026

Claude • claude/v59-pasaje-tunel • a treia parte din V59. ID-uri schimbate: 270, 363, 429, 430, 449, 451, 1176–1182. Fără ID-uri noi. Punctul 61 din docs/GRESELI.md este închis; punctul 65, căptușeala portbagajului, este nou și deschis. Modul: bord.py din src/v59. Sursele sunt în docs/V59.md.

Au trecut src/v59/check.py (1.326 de poziții, 9.327.524 de triunghiuri, 1.263 de noduri identice cu V58), tools/publish.py local și testele current, publish, ui, check și motor. În Chromium, pagina V59 se încarcă fără erori, iar suportul coloanei se deschide din link direct. site/ are 61,5 MB din 100. studio.py, cu cele șaptesprezece randări, și check_blender.py (opt contacte noi, fiecare cu motiv) au trecut pe scena echivalentă făcută din atlasul V58; usd.py nu a fost rulat, fiindcă USDZ V58 nu există în mediul de lucru. Traversa, șaua, suportul și contrafișa au fost puse lângă fotografii din unghiuri apropiate. Fără test pe mașină sau pe iPhone; tests/mobile.py verifică numai V12 și nu a fost rulat.

Cotele sunt estimate din fotografii. Suportul coloanei nu are fotografie montat, iar tijele 26 au numai planșa. Ce a rămas din listă este la sfârșitul documentului versiunii.

## V59 • tunelul, toba, armătura barei, claxoanele și radiatorul • 27 decembrie 2026

Claude • claude/v59-pasaje-tunel • a doua parte din V59, peste cea de mai jos. ID-uri schimbate: 20–27, 68, 73, 407, 415, 426, 427, 486, 488, 660, 663, 664, 667, 771–773, 973, 974, 1041–1043, 1101, 1120–1125, 1141, 1142, 1146, 1147, 1170, 1173, 1191, 1236, 1464. Fără ID-uri noi. Punctele 55, 56, 59 și 60 din docs/GRESELI.md sunt închise. Module: tunel.py, toba.py și fata.py din src/v59. Sursele sunt în docs/V59.md.

Au trecut src/v59/check.py (1.326 de poziții, 9.320.863 de triunghiuri, 1.276 de noduri identice cu V58), tools/publish.py local și testele current, publish, ui, check și motor. În Chromium, pagina V59 se încarcă fără erori, iar claxoanele și clemele radiatorului se deschid din link direct. site/ are 61,4 MB din 100. studio.py, cu cele douăsprezece randări, și check_blender.py (șase contacte noi, fiecare cu motiv) au trecut pe scena echivalentă făcută din atlasul V58, fiindcă fișierele Blender și USDZ V58 nu existau în mediul de lucru; usd.py nu a fost rulat. Armătura și clemele au fost puse lângă fotografii din unghiuri apropiate. Fără test pe mașină sau pe iPhone; tests/mobile.py verifică numai V12 și nu a fost rulat.

Cotele sunt estimate din fotografii. Ce a rămas din listă este la sfârșitul documentului versiunii.

## V59 • pasajele roților din față și suporturile arcurilor • 27 decembrie 2026

Claude • claude/v59-pasaje-tunel • bază V58. ID-uri schimbate: 67, 72, 558, 559, 563, 564. Scoase: 1098 și 1167, care arătau aceleași piese a doua oară. Fără ID-uri noi; numerele libere continuă de la 1501. Din punctul 57 al listei din docs/GRESELI.md rămân 787, 791, 1104 și 1108; punctul 58 este închis. Sursele sunt în docs/V59.md și docs/Surse.csv. Cod în src/v59. Inventar local Geometrie_V59.csv.

Au trecut src/v59/check.py (1.326 de poziții, 8.860.850 de triunghiuri, 1.320 de noduri identice cu V58), tools/publish.py local și testele current, publish, ui, check și motor. În Chromium, pagina V59 se încarcă fără erori, iar căptușeala și suportul arcului se deschid din link direct. site/ are 59,5 MB din 100. Fișierele Blender și USDZ V58 nu existau în mediul de lucru: studio.py, cu cele șase randări, și check_blender.py (patru contacte noi, fiecare cu motiv) au trecut pe o scenă echivalentă făcută din atlasul V58, iar usd.py nu a fost rulat. tests/mobile.py nu a fost rulat; verifică numai V12.

Toate cotele sunt estimate din fotografii; diferențele față de ele sunt în docs/V59.md. Fără test pe mașină sau pe iPhone. Ce a rămas din lista pentru V59 este la sfârșitul documentului versiunii.

## Viewer • sunetul motorului la mai multe turații și din habitaclu • 27 decembrie 2026

Claude • claude/admiring-thompson-ayajao • bază V57, fără ID-uri rezervate și fără modificări de geometrie. Proprietarul a cerut și alte turații în afară de ralanti și a acceptat să nu fie versiune nouă. Panoul Motor în mișcare are butoanele Lent, Ralanti, 1.500, 2.800 și 4.600, iar cursorul alege orice turație între 750 și 4.600. Motorul se turează treptat, iar sunetul îl urmează. Cu sunetul pornit se alege Din habitaclu (implicit) sau De lângă motor. Cod în tools/turatii.py, tools/web/ui (revs.js și turatii.wav noi, sound.js, motion.js, viewer.js, Toolbar.jsx, style.css) și tests/motor.mjs.

Prima variantă făcea turațiile din bătăile ralantiului puse mai des; proprietarul a spus că sună robotic și că în habitaclu se aude complet diferit. A fost înlocuită. Sursa ralantiului există și pe Freesound, [173011](https://freesound.org/people/ninebilly/sounds/173011/), cu licența CC0, și conține turări reale între circa 32 și 105 aprinderi pe secundă. turatii.py scoate din ele șase bucle de câte 6 s, din bucăți întregi de 0,3–0,5 s. La cinci cilindri, 105 aprinderi pe secundă înseamnă circa 2.500 rot/min; peste atât, aceleași turări sunt redate mai repede, cu timbrul readus la cel înregistrat. Motorul înregistrat are patru cilindri. Ralantiul de lângă motor are aceeași buclă ca înainte.

Pentru habitaclu, filtrul din sound.js urmează diferența de spectru dintre înregistrarea de afară și interioare la ralanti; cele din mers au fost numai comparate: Freesound [437457](https://freesound.org/s/437457/), [241720](https://freesound.org/s/241720/), [521768](https://freesound.org/s/521768/) (CC0), [89948](https://freesound.org/s/89948/) și [210582](https://freesound.org/s/210582/) (CC BY 3.0). Au fost numai măsurate, nu sunt în depozit. Niciuna nu este confirmată ca W201: una este un Mercedes de model neprecizat, celelalte sunt alte mașini. Proprietarul a precizat apoi că în habitaclu e mult mai silențios și că motorul turat se simte mai neted. Habitaclul este acum cu circa 12–22 dBA mai încet decât lângă motor (înainte 4–9), iar bătăile se topesc odată cu turația. Tremurul auzit între trepte venea din bucle care nu mergeau exact la pas; turatii.py le ține acum pe ritmul aprinderilor, iar variația sub 250 Hz la 2.800 rot/min a scăzut de la 32% la 5%. Reflexiile, volumul, netezirea și ritmul de turare sunt estimate. Nu se aud drumul, vântul sau transmisia.

Puterea maximă la 4.600 rot/min și zona cuplului maxim sunt din [arhiva Mercedes-Benz](https://mercedes-benz-publicarchive.com/marsClassic/en/instance/ko/190-D-25.xhtml?oid=5517), citită prin rezultatul căutării. Turația la care taie regulatorul nu a fost găsită pentru OM602. Peste ralanti, imaginea accelerează de circa opt ori mai puțin decât sunetul, altfel pistoanele ar părea că stau sau că merg invers.

Au trecut tests/motor.mjs, tests/ui.py pe V16–V57, tests/publish.py, tests/current.py, src/v57/check.py și tools/publish.py local. În Chromium, pe pagina V57, la 1280 × 800 și 390 × 844, am înregistrat ieșirea audio în ambele moduri: ritmul corespunde turației, nu sunt goluri sau vârfuri tăiate, iar la pauză este liniște. Desenarea 3D a fost oprită în timpul acestor probe, deci mișcarea la turații mari nu a fost privită. Proprietarul a ascultat mostrele și le-a acceptat. Fără test pe iPhone.

V58 a intrat în main între timp, fără să atingă aceleași fișiere în afară de README.md și acest jurnal. După îmbinare au trecut din nou testele current, publish, ui și motor, src/v58/check.py și proba de sunet pe pagina V58, la 1280 × 800.

## V58 • piesele vechi, refăcute • 27 decembrie 2026

Claude • claude/exciting-cerf-kagfew • bază V57. Numai ID-uri vechi, 59 schimbate: 22, 43, 82, 84, 85, 212–214, 274, 276, 278–282, 285, 350, 419, 547, 550, 551, 553, 554, 560, 561, 565, 566, 718, 723, 728, 733, 738, 973, 989, 990, 993–995, 998, 1018, 1030, 1109, 1120, 1122–1125, 1127, 1129–1132, 1174, 1176–1180, 1221. Din punctul 57 al listei din docs/GRESELI.md rămân 67, 559, 563, 564, 787, 791, 1104 și 1108; din punctul 58 rămâne 67–1474. Sursele sunt în docs/V58.md și docs/Surse.csv. Cod în src/v58. Inventar local Geometrie_V58.csv.

Au trecut src/v58/check.py (1.328 de poziții, 8.681.122 de triunghiuri, 1.269 de noduri identice cu V57), tools/publish.py local și testele current, publish, ui, check și motor. În Chromium, pagina V58 se încarcă fără erori, iar izolația capotei se deschide din link direct. site/ are 58,6 MB din 100. Fișierele Blender și USDZ V57 nu existau în mediul de lucru: studio.py fără randări și check_blender.py (35 de contacte noi, fiecare cu motiv) au trecut pe o scenă echivalentă făcută din atlasul V57, iar usd.py nu a fost rulat. tests/mobile.py nu a fost rulat; verifică numai V12.

Toate cotele sunt estimate, iar aproape jumătate din poziții au numai planșa, fără fotografie. Traversa bordului și armătura barei din față sunt adaptate la piesele vecine și diferă de fotografii (docs/V58.md). Fără test pe mașină sau pe iPhone. Dotările neconfirmate de proprietar nu au fost adăugate.

## V57 • traversa din spate, bancheta și stemele • 26 decembrie 2026

Claude • claude/v57-traversa-piese-vechi • bază V56. Numai ID-uri vechi, 58 schimbate: 12, 23–26, 78, 131–134, 322, 324, 410, 418, 420, 421, 424, 663, 665–667, 709, 714, 771–773, 775, 777, 783, 785, 852–854, 856–858, 874, 958, 960, 961, 1003, 1004, 1103, 1185–1188, 1191, 1200, 1201, 1413, 1414, 1424–1426, 1464, 1472, 1481. Punctul 52 din docs/GRESELI.md este reparat. Proprietarul a cerut separat atenție la medalionul mic de pe grilă: are acum email albastru, text, lauri și mărgele, după piesa demontată A 201 880 00 88. Din cele 105 poziții neschimbate de la V12 sau mai devreme, 15 au fost refăcute, 31 lăsate așa și 59 rămân de refăcut (punctul 57). Sursele sunt în docs/V57.md și docs/Surse.csv. Cod în src/v57. Inventar local Geometrie_V57.csv.

Au trecut src/v57/check.py (1.328 de poziții, 8.415.673 de triunghiuri, 1.270 de noduri identice cu V56), tools/publish.py local și testele current, publish, ui, check și motor. În Chromium, pagina V57 se încarcă fără erori, iar medalionul, steaua și steaua de pe capac au fost privite de aproape. site/ are 57,2 MB din 100. Fișierele Blender și USDZ V56 nu existau în mediul de lucru: studio.py și check_blender.py (29 de contacte noi, fiecare cu motiv) au trecut pe o scenă echivalentă făcută din atlasul V56, iar usd.py nu a fost rulat aici. Sesiunea V56 a raportat că usd.py, studio.py și check_blender.py au trecut pe fișierele reale. La semnalul ei, check_blender.py compară acum toate cele 1.328 de noduri, iar punctul 58 a fost adăugat în docs/GRESELI.md. tests/mobile.py nu a fost rulat; verifică numai V12.

Aproape toate cotele sunt estimate din fotografii; bancheta are ±25 mm. Culoarea medalionului este cea de pe un 190 E fotografiat, nu a fost confirmată pe mașina proprietarului. Rămân deschise punctele 55, 56 și 57. Fără test pe mașină sau pe iPhone. Dotările neconfirmate de proprietar nu au fost adăugate.

## V56 • piesele care lipseau • 26 decembrie 2026

Claude • claude/optimistic-pasteur-ifaqx3 • bază V55. Lucrat ca V53 pe baza V52 și așezat peste V54 și V55, care au intrat primele în main; niciuna nu atinge aceleași ID-uri. Numărul V53 rămâne nefolosit. Sunt 55 de poziții noi, cu ID-uri între 1435 și 1500, unde intră și nodurile de ansamblu. ID schimbate: 299, 307, 470, 473, 486, 488, 515, 518–521, 528–540, 653–657, 771, 773–774, 776, 793–795, 801–802, 810–814, 816–818, 824, 960–961, 967–968, 985, 1024, 1036, 1082, 1099, 1116, 1239–1240, 1271, 1296–1300, 1310, 1316, 1322, 1328–1342, 1347, 1407–1408. Proprietarul a aprobat lista pieselor care lipseau. S-au adăugat ungerea motorului, întinzătorul și șinele distribuției, interiorul cutiei, inscripțiile, traversele scaunelor, scurgerile, dopurile, izolațiile și etichetele. Au fost reparate punctele 38, 39 și 47–51 din docs/GRESELI.md; punctul 52, traversa din fața banchetei, rămâne deschis. Sursele fiecărei piese sunt în docs/V56.md și docs/Surse.csv. Planșele 01–22 au fost citite pe catcar.info și nu sunt în depozit. Cod în src/v56. Inventar local Geometrie_V56.csv.

Pagina are lanțul de distribuție de 126 de zale, iar Motor în mișcare mișcă și piesele noi: lanțul și pinionul pompei de ulei, variatorul, penele și siguranțele bolțurilor (motor.js, motion.js, tests/motor.mjs).

Au trecut src/v56/check.py (1.328 de poziții, 8.249.056 de triunghiuri, 1.187 de noduri identice cu V55), usd.py, check_blender.py după redeschidere (116 contacte noi, fiecare cu motiv), tools/publish.py local și testele current, publish, ui, check și motor. Arborele, bielele și pistoanele trec la cel puțin 1,8 mm de piesele din carter. Randările de comparație au fost făcute înainte de mutarea peste V55, cu aceeași geometrie; scena V56 a fost refăcută fără randări. În Chromium, pagina V56 se încarcă fără erori, pompa de ulei se găsește și se izolează, iar mecanismul a fost privit la 200°, iar farul din V55 a rămas la locul lui. Abateri maxime după compresie de 0,0323 mm și 0,081° la normale. site/ are 56,5 MB din 100. tests/mobile.py nu a fost rulat; verifică numai V12.

Aproape toate cotele noi sunt estimate. Pentru interiorul cutiei, izolații, scurgeri și cele mai multe dopuri nu am găsit fotografii utile, numai planșe. Fără test pe mașină sau pe iPhone. Dotările opționale neconfirmate de proprietar nu au fost adăugate.

## V55 • sticla farurilor turnată dintr-o bucată • 26 decembrie 2026

Claude • claude/friendly-shannon-6ddphe • bază V54. ID schimbate 619 și 635. Proprietarul a cerut ca striațiile să se vadă în Fotorealist. Sticla este acum un singur corp închis, cu spatele striat, iar Fotorealist o tratează ca volum și refractă lumina prin ea. V53 rămâne numărul lucrării paralele. Surse: EPC 82/180, farurile demontate 53875 și 10506 (Classic Mercedes Parts), 190 E 2.5-16 Evolution I (The MB Market). Cod în src/v55, detalii în docs/V55.md. Inventar local Geometrie_V55.csv.

Au trecut src/v55/check.py (1.273 poziții, 7.981.933 triunghiuri, 1.271 noduri identice cu V54), usd.py, check_blender.py după redeschidere, tools/publish.py local și testele current, publish, ui și check. tests/mobile.py nu a fost rulat; verifică numai V12. În modul obișnuit, farul a fost pus lângă cel din V54 și arată la fel. site/ are 55,1 MB din 100. În Fotorealist, la 260 de treceri, farul a fost pus lângă fotografia Evolution I: striațiile se văd, dar fundalul din jurul reflectoarelor rămâne mai închis (punctul 46 din docs/GRESELI.md). Adâncimile, pantele și grosimea sunt estimate. Fără test pe mașină, pe iPhone sau pe o placă video reală.

## Viewer • sticla farurilor în modul Fotorealist • 26 decembrie 2026

Claude • claude/friendly-shannon-6ddphe • bază V54, fără modificări de geometrie, materiale sau ID-uri. Proprietarul a văzut că în Fotorealist farurile par acoperite cu folie întunecată. Materialul „Sticlă far” are culoarea 0,37 · 0,42 · 0,46 și opacitatea 15%. Modul normal folosea opacitatea, dar Fotorealist o ignora și înmulțea lumina cu toată culoarea la fiecare suprafață, dus și întors. Acum sticla colorează lumina numai cât acoperă în modul normal. Corecția este o înlocuire în tools/ui.py și schimbă, pe lângă sticla farului, sticla becurilor și dispersorul semnalizatorului. Geamurile verzi foloseau deja altă culoare și au rămas la fel.

Am randat V54 în Chromium din unghiul capturii, înainte și după: luminozitatea medie a farului trece de la circa 65 la 122 din 255, iar capota și semnalizatorul diferă în limita zgomotului. Mai multe treceri prin sticlă sau șanțuri de prismă transparente nu au schimbat vizibil rezultatul, deci nu au fost adăugate. Randarea a fost pusă lângă un 190 E 2.5-16 Evolution I (The MB Market) din unghi apropiat și văzută lângă farul demontat 53875 (Classic Mercedes Parts). Pe fotografii, sticla striată împrăștie lumina și pare mai deschisă și lăptoasă; în Fotorealist striațiile aproape că nu se văd (punctul 45 din docs/GRESELI.md). Au trecut tests/ui.py pe V16–V54, tests/publish.py și tests/current.py. Randările au fost făcute numai cu partea din față a mașinii, fără placă grafică reală și fără test pe iPhone.

## V54 • panoul de climatizare fără recirculare • 26 decembrie 2026

Claude • claude/project-thread-o89hlu • bază V52. ID scos 499, ID schimbate 441 și 500. Proprietarul a confirmat că mașina lui nu are buton de recirculare. Banda ventilatorului merge acum până la capătul din stânga, comutatorul a ieșit din model ca scutul 822 în V49, iar mufa lui a ieșit din 500. V53 este lucrat în paralel în altă sesiune; cine ajunge al doilea în main se așază peste celălalt. Surse: confirmarea proprietarului, rama demontată 201 680 05 50 (benzwerk) și fotografia 0023 a unui 190 D 1992 (Anglia Car Auctions). Cod în src/v54, detalii în docs/V54.md. Inventar local Geometrie_V54.csv.

Au trecut src/v54/check.py (1.273 poziții, 7.902.369 triunghiuri, 1.271 noduri identice cu V52), usd.py, check_blender.py după redeschidere, tools/publish.py local și testele current, publish, ui și check. tests/mobile.py nu a fost rulat; verifică numai V12. Panoul a fost privit de aproape în Chromium, fără erori, iar randarea a fost pusă lângă fotografia 0023. site/ are 54,8 MB din 100. Cotele rămân estimate. Fără test pe mașină sau pe iPhone.

## Viewer • sunetul motorului și ralanti • 26 decembrie 2026

Claude • claude/project-thread-btskl1 • bază V50, fără ID-uri rezervate și fără modificări de geometrie. La cererea proprietarului, panoul Motor în mișcare are două butoane: Ralanti (750 rot/min) și Sunet, oprit la început. Sub 120 rot/min, fiecare aprindere are bătaia ei; la ralanti se aude o buclă de 3,84 s. La ralanti, timpii cilindrilor și unghiul nu se mai afișează, fiindcă s-ar schimba prea repede. Cod în tools/sunet.py, tools/web/ui (sound.js, ralanti.wav, motion.js, viewer.js, Toolbar.jsx, style.css, build.mjs) și tests/motor.mjs.

Sursa este „diesel mercedes 190 D” (ninebilly, prin freesound_community pe Pixabay, licența Pixabay Content), adusă de proprietar. Ritmul ei, 32 de aprinderi pe secundă cu un tipar repetat la patru, arată un motor cu patru cilindri la circa 960 rot/min, deci nu OM602. Prima variantă lua câte cinci aprinderi la rând, iar proprietarul a auzit bătăi inegale: în înregistrare, două din patru sunt mai tari, deci cădeau la două și trei aprinderi distanță. Bucla folosește acum numai bătăile tari, aliniate și egalizate, câte una pentru fiecare cilindru. Între 1,5 și 9 kHz, abaterea vârfurilor a scăzut de la 22% la 12%, iar ritmul fals de la 18,75 Hz de la 0,73 la 0,02 din cel al aprinderilor. Originalul nu este în depozit, fiindcă licența nu permite redistribuirea lui ca atare. Turația de 750 rot/min este aproximativă, după [un forum](https://www.peachparts.com/shopforum/diesel-discussion/77254-once-all-how-adjust-idle-601-a-print.html), nu dintr-un manual.

Au trecut tests/motor.mjs, tests/ui.py pe V16–V50, tests/publish.py și tests/current.py. În Chromium, la 1280 × 800 și 390 × 844, am înregistrat ieșirea audio: la ralanti 31,2–31,3 aprinderi pe secundă, fără goluri, iar la pauză și cu sunetul oprit, liniște. Autorul nu poate asculta, deci timbrul rămâne de judecat de proprietar. Fără test pe iPhone.

## V52 • panoul de climatizare din bord • 26 decembrie 2026

Claude • claude/project-thread-o89hlu • bază V51 (claude/optimistic-pasteur-ifaqx3, 628f854). ID 439, 440, 441, 442, 480, 499, 500, 978; niciunul nu este schimbat de V51. Proprietarul a arătat panoul într-o captură. Banda ventilatorului era făcută din două plăci decalate, una din rama V46 și una din comenzile V37, iar inelele micșorate lăsau să se vadă suportul alb 438. Acum banda este o singură placă, inelele stau în pâlnii rotunjite, comutatorul de recirculare are formă nouă, iar radioul este cu 8 mm mai jos. Sunt punctele 40–42 din docs/GRESELI.md. Surse: rama demontată 201 680 05 50 (benzwerk), rama albastră cu suportul 201 683 02 75 (Truly Prestigious Parts), un 190 E 1990 (Bilweb Auctions), un 190 D 1992 (Anglia Car Auctions) și planșele 68/300, 82/045 și 83/150. Cod în src/v52, detalii în docs/V52.md. Inventar local Geometrie_V52.csv.

Au trecut src/v52/check.py (1.274 poziții, 7.904.333 triunghiuri, 1.266 noduri identice cu V51), usd.py, check_blender.py după redeschidere, tools/publish.py local și testele current, publish, ui și check. tests/mobile.py nu a fost rulat; verifică numai V12. Abateri maxime după compresie de 0,0323 mm și 0,081° la normale. Pagina V52 se încarcă în Chromium fără erori, iar panoul a fost privit de aproape cu numai interiorul afișat. Prima privire a arătat încă puțin alb la capătul benzii și lângă clapetă, nevăzut de controale; l-am închis și am adăugat un control pentru el. Randarea a fost pusă lângă fotografia Bilweb. site/ are 54,5 MB din 100.

Cotele sunt estimate. Banda stă cu circa 4 mm mai jos decât în fotografii, din cauza buzei bordului. Recircularea fără aer condiționat este dedusă din planșe, nu dintr-o fotografie. Fără test pe mașină sau pe iPhone.

## V51 • închiderea centralizată, maneta capotei, contactele ușilor și punctele rămase • 26 decembrie 2026

Claude • claude/optimistic-pasteur-ifaqx3 • bază V50. ID noi 1413–1426, 1428, 1429, 1431, 1432 și 1434, cu nodurile de ansamblu 1427, 1430 și 1433. ID schimbate 76–79, 105, 110, 112, 117, 123, 129, 300, 308, 487, 489, 556, 654, 656, 657, 789, 790, 875, 881, 887, 893, 1114, 1200–1203. Proprietarul a confirmat că mașina are închidere centralizată și a aprobat completarea sistemului, a trei ansambluri mici care lipseau și a punctelor 28–32 din docs/GRESELI.md. Punctul 28 nu era o greșeală. Lucrul a mai găsit ornamentul 556 montat cu susul în jos, acum refăcut (punctul 37), carcasa filtrului de aer prea mică (38) și o fantă în montantul C (39); ultimele două sunt deschise. Surse: planșele 35/045, 68/300, 69/045, 72/030, 73/030, 80/045, 82/045, 82/585, 83/165 și 88/120, piese demontate de la Classic Mercedes Parts, elementul de filtru MB00168 de la Mecatechnic și un 190 E 2.5-16 Evolution I (The MB Market). Cod în src/v51, detalii în docs/V51.md. Inventar local Geometrie_V51.csv.

Au trecut src/v51/check.py (1.274 poziții, 7.888.663 triunghiuri, 1.226 noduri identice cu V50), usd.py, check_blender.py după redeschidere, tools/publish.py local și testele current, publish, ui și check. Playwright pentru Python lipsește din mediu, așa că pașii din tests/mobile.py au fost rulați din Node, pe V12, și au trecut. Pagina V51 se încarcă fără erori, iar căutarea și izolarea pompei de vid funcționează. Randările au fost puse lângă nouă fotografii de piese și trei de broaște. Controalele au prins două trasee greșite înainte de predare: un furtun trecea prin gâtul rezervorului, iar cablul prin pedala de accelerație. Atlasul are 184,3 MB, iar site/ 54,5 MB din 100.

Cotele pieselor noi și traseele furtunurilor sunt estimate. Cutia pompei și elementele de la portbagaj și de la clapeta rezervorului au ca fotografie piese de pe alte modele Mercedes. Fără test pe mașină sau pe iPhone. Urmează propunerea pentru V52: piesele care lipsesc încă.

## Viewer • linkuri directe și motorul în mișcare • 26 decembrie 2026

Claude • claude/project-thread-btskl1 • bază V50, fără ID-uri rezervate și fără modificări de geometrie. La cererea proprietarului, după comparația cu proiecte asemănătoare. Bara de adrese urmează piesa aleasă, iar fișa piesei și meniul Mai mult copiază linkul piesei sau al vederii. Afișare → Motor în mișcare rotește arborele cotit, pistoanele, bielele, distribuția, supapele, volanta, ambreiajul, ventilatorul și fuliile, în trei vederi: mecanism, transparent și în mașină. Cod în tools/web/ui (link.js, motor.js, motion.js, viewer.js, Toolbar.jsx, PartSheet.jsx, App.jsx, StateChips.jsx, style.css) și patru înlocuiri în tools/ui.py.

Cotele vin din src/v13/geometry.py, src/v45/engine.py și src/v45/drive.py. Fazele supapelor (vârful la 104° după PMS la admisie și la 111,5° înainte de PMS la evacuare) sunt estimate: pagina din manual nu a putut fi citită. Camele modelului au unghiuri întâmplătoare din V13, așa că atlasul le rotește cât merge motorul și le pune la loc la oprire. Ventilatorul se rotește odată cu fulia, fără alunecarea cuplajului vâscos, iar sensul pompei de apă este presupus. Rola întinzătorului, elementele pompei de injecție și pompa ASD stau pe loc.

Au trecut tests/motor.mjs (nou, pornit și de tests/ui.py), tests/ui.py pe V16–V50, tests/publish.py, tests/current.py și tools/publish.py. În Chromium, pe pagina comprimată, am măsurat piesele la șase unghiuri: manetoanele și bolțurile sunt la locul calculat, supapele închise stau pe scaun, iar camele ating tacheții cu cel mult 0,02 mm abatere. La oprire, sumele coordonatelor sunt identice cu cele ale modelului pornit fără mișcare, pentru șase piese controlate. Linkurile au fost verificate dus-întors, inclusiv cu o piesă inexistentă. Interfața a fost văzută la 1280 × 800 și 390 × 844. Fără test pe un iPhone sau pe o placă grafică reală, deci fluiditatea nu este măsurată.

## Publicare • GitHub păstrează versiunile construite • 26 decembrie 2026

Claude • claude/quirky-heisenberg-fner6c • de la 407d8c6 (main după PR 28). Fără ID-uri rezervate, geometria nu se schimbă. Publicarea dura 10–12 minute, fiindcă GitHub reconstruia la fiecare rulare toate versiunile de la V17. Acum tools/publish.py pune lângă fiecare atlas o amprentă a codului din care provine, împreună cu versiunile dinaintea lui, și pornește de la cea mai nouă versiune cu amprenta bună. Fluxul de publicare păstrează între rulări ultimele două versiuni și paginile fără model ale celorlalte, pentru tests/ui.py. Salvează numai după ce trec verificările.

Am simulat rulările într-o copie curată a depozitului. Construcția completă a durat 584 s, cea fără schimbări 88 s, iar cea cu V50 modificat 173 s. În toate trei, atlasul V50 și site/index.html au fost identice la octet. Au trecut tests/publish.py, cu cazuri noi pentru amprente, tests/ui.py pe V16–V50, tests/current.py și src/v50/check.py. Salvarea și aducerea versiunilor pe GitHub se pot verifica numai în rulările de acolo. Ce păstrează un PR nu este disponibil în main, deci prima publicare după integrare este încă una completă. În prima rulare a PR-ului, construcția completă a durat aproape 13 minute, așa că limita jobului a trecut de la 20 la 40 de minute.

## V50 • aripile din față, geamurile și panourile ușilor, lateralele banchetei • 26 decembrie 2026

Claude • claude/quirky-heisenberg-fner6c • bază V49. ID 76, 77, 134, 250, 256, 261, 266, 275, 697, 698, 700, 701, 703, 704, 706, 707, 747, 753, 760, 766, 875, 879, 881, 885, 887, 890, 893, 896, 1098, 1200–1203. Proprietarul a arătat în trei capturi piese ale macaralei care ieșeau prin ușă, aripi din față care păreau lovite și panouri de ușă terminate sub geam. Sunt punctele 33–36 din docs/GRESELI.md. Aripile au o singură suprafață netedă. Geamurile coboară în uși, cu profilul și șinele lor, iar macaralele stau sub linia ușii. Panourile urcă până la geam, iar spătarul din spate are laterale până la garnitură. Surse: fotografiile 0010, 0013, 0014, 0017, 0019 și 0025–0027 ale unui 190 D 1992 (Anglia Car Auctions) și planșele 72/045, 72/060, 72/200, 73/045, 73/060, 73/075, 88/015 și 92/015. Cod în src/v50, detalii în docs/V50.md. Inventar local Geometrie_V50.csv.

Au trecut src/v50/check.py (1.255 poziții, 7.605.657 triunghiuri, 1.222 noduri identice cu V49), usd.py, check_blender.py după redeschidere, tools/publish.py local și testele current, publish, ui și check. Playwright pentru Python lipsea din mediu, așa că pașii din tests/mobile.py au fost rulați din Node, pe V12, și au trecut. Abateri maxime după compresie de 0,0323 mm și 0,081° la normale. Pagina locală se încarcă fără erori, iar izolarea unei componente din panoul ușii din spate funcționează. Randările au fost puse lângă fotografiile 0010, 0014 și 0026. Atlasul are 179,8 MB, iar site/ 53,5 MB din 100.

Rămân deschise punctele 28, 29, 31 și 32, plus o parte din 30: fâșia de tablă de sub broasca din spate și cantul de lângă broasca din față. Cât coboară geamul în ușă, profilul lui, suportul din spate și bombarea lateralelor sunt estimate. Fără test pe mașină sau pe iPhone.

## Viewer • câmp vizual reglabil • 25 decembrie 2026

Claude • claude/project-thread-o9ura3 • bază V49, fără modificări de geometrie sau ID-uri. La cererea proprietarului, meniul Vederi are un glisor „Câmp vizual (FOV)”, între 20° și 100°, pe verticală. Valoarea inițială rămâne 32°. Camera stă pe loc când se schimbă câmpul. O etichetă arată valoarea aleasă și o anulează, iar Resetează revine la 32°. Zona de umbră crește odată cu câmpul vizual, printr-o înlocuire nouă în tools/ui.py. Cod în tools/web/ui (viewer.js, Toolbar.jsx, StateChips.jsx).

Au trecut tests/ui.py pe V16–V49, tests/publish.py și tests/current.py. Am verificat pagina V49 în Chromium la 1200 × 750 și 390 × 844: glisorul din tastatură și prin clic, eticheta și vederea Interior la 32° și 75°, iar la 1200 × 750 și Resetează și exteriorul la 90°. Fără test pe iPhone și fără probă în modul Fotorealist.

## Documentație • AGENTS.md și README.md aduse la V49 • 25 decembrie 2026

Claude • claude/project-thread-s325ku • de la c9d2ed5 (main după integrarea V49). Niciun ID modificat; modelul și codul au rămas neschimbate. Versiunea, cifrele și căile din cele două fișiere sunt acum cele ale V49, iar regulile de lucru sunt aceleași. README.md spune și că fișierele generate de la V17 încoace nu sunt în Git. CLAUDE.md trimite acum la docs/Surse.csv pentru ID-uri, în locul inventarului V16.

Am reconstruit V17–V49 cu tools/publish.py. Au trecut src/v49/check.py (1.255 poziții, 7.443.354 triunghiuri) și tests/current.py. Registrul atlasului are 188 de ansambluri, iar docs/Surse.csv are aceleași 1.255 de ID-uri ca inventarul. Linkurile locale din cele două fișiere duc la fișiere din depozit. Nu am rulat comenzile Blender și USDZ.

## V49 • greșelile din listă, reparate • 25 decembrie 2026

Claude • claude/intelligent-faraday-b7krqk • bază V48. ID 5, 68, 73, 74, 110, 117, 123, 129, 139, 140, 143, 144, 153, 155, 156, 164, 168–183, 210, 248, 254, 260, 265, 289, 290, 299, 304, 307, 312, 353, 356, 383–401, 433–436, 453, 454, 457, 458, 463, 464, 466–470, 473, 475, 486, 488, 542, 568, 651, 771, 774, 776, 778, 821, 875, 881, 887, 893, 925, 926, 957, 968, 1046, 1072–1076, 1100, 1116, 1123, 1125, 1134–1136, 1164–1166, 1168, 1196, 1230, 1328, 1354–1356, 1405, 1406. La cererea proprietarului am adunat greșelile cunoscute în docs/GRESELI.md și le-am reparat. Din primele 23 de puncte, 17 sunt reparate, 4 reparate parțial (caseta de direcție, bara centrală, bara stabilizatoare, suportul motorului), iar două nu erau greșeli (mânerele ușilor, după fotografie, și antena cu steaua de deasupra grilei, după proprietar). Scutul termic 822 a fost scos din model la cererea proprietarului; rămân 1.255 de poziții, cu aceleași ID-uri. Lucrul a scos la iveală încă nouă, dintre care patru sunt reparate. Surse: fotografiile de dedesubt și de interior ale unui 190 E 2.5-16 Evolution I (The MB Market), un 190 D 1992 (Anglia Car Auctions), catalogul Mann pentru filtrul WK 817/3 x, două fotografii nepublicate ale proprietarului și planșele 24/015, 30/015, 32/060, 42/090, 46/030, 46/060, 46/075, 46/120, 47/045, 54/075, 54/675, 62/030, 68/300, 72/030, 73/030 și 83/165. Cod în src/v49, detalii în docs/V49.md. Inventar local Geometrie_V49.csv.

Au trecut src/v49/check.py (1.255 poziții, 7.443.354 triunghiuri, 1.131 noduri identice cu V48), usd.py, check_blender.py după redeschidere, tools/publish.py local și cele cinci teste din tests; tests/mobile.py verifică V12. Abateri maxime după compresie de 0,0323 mm și 0,081° la normale. Pagina locală se încarcă fără erori de cod. Randările au scos la iveală defecte pe care controalele numerice nu le văd, iar fotografiile au fost puse lângă randări. Atlasul are 176,9 MB, iar site/ 52,9 MB din 100.

Rămân deschise suportul din față al diferențialului 293 (pe mașină are fixare pe ambele părți), elementul 654, care iese prin fața carcasei filtrului de aer, panourile ușilor, care nu ajung până la cant lângă broască, șuruburile de sus ale consolei (487, 489) și fanta dintre aripa din spate și montantul C. Cotele sunt estimate, cu excepția filtrului. Fără test pe mașină sau pe iPhone.

## V48 • piesele ascunse: puntea spate, evacuarea, podeaua, conductele, rezervorul, ambreiajul și electromotorul • 25 decembrie 2026

Claude • claude/eager-cray-96m0ol • bază V47. ID 8–10, 52–56, 58–62, 159–161, 216–230, 232–246, 287, 292–296, 457–465, 475–478, 507–509, 515, 516, 568, 570, 571, 573, 579, 601–605, 607–611, 613–617, 663, 665–667, 730, 731, 735, 736, 771–773, 777, 828, 942, 943, 945–947, 949, 950, 952–954, 956–961, 988, 991, 992, 995–997, 999–1002, 1013–1015, 1047–1050, 1103, 1105, 1107, 1111–1114, 1141–1144, 1146, 1147, 1191, 1230, 1232, 1236, 1364–1372, 1378–1386, 1390–1393, 1395, 1399–1402, 1404. Piesele de sub mașină înlocuiesc volumele simple din V8–V12. Pozițiile vin din șase fotografii făcute de dedesubt, cu camera reconstituită. S-au corectat și locuri greșite: roata din spate era cu 111 mm prea spre interior (acum ET 49), etrierul din spate stătea în fața punții, toba din mijloc era cu aproape 900 mm prea în față, iar electromotorul nu ajungea la coroana volantei. Surse: un 190 E 2.5-16 Evolution I și un 190 D 2.5 1986 de la The MB Market, piese demontate de la Classic Mercedes Parts și planșele 25/015, 32/105, 32/165, 35/015, 35/045, 35/075, 40/015, 42/045, 42/090, 42/130, 47/015, 47/045, 49/285, 49/300, 54/030, 61/015 și 61/045. Cod în src/v48, surse și ipoteze în docs/V48.md, docs/SURSE.md și docs/Surse.csv. Inventar local Geometrie_V48.csv.

Au trecut src/v48/check.py (1.256 poziții, 6.870.088 triunghiuri, 1.075 noduri identice cu V47), usd.py, check_blender.py după redeschidere, tools/publish.py local și cele cinci teste din tests; tests/mobile.py verifică V12. Abateri maxime după compresie de 0,0323 mm și 0,065° la normale. Lanțurile USDZ și Blender au fost refăcute de la V17. Pagina locală se încarcă fără erori de cod, iar izolarea brațelor din spate funcționează. Atlasul are 165,9 MB, iar site/ 49,9 MB din 100. Cotele sunt estimate, cu excepția ET 49 și a discului din spate. Fără test pe mașină sau pe iPhone.

Rămân deschise puntea față, cu bara stabilizatoare și roțile din față, care au aceeași greșeală de adâncime, carcasa cutiei 717.412, mecanismul schimbătorului și senzorul ABS din spate. Volanta fotografiată este de la un motor pe benzină, iar tabla 828 nu are fotografie.

Ce nu era sigur, 25 decembrie 2026: la cererea proprietarului am căutat surse de diesel pentru punctele rămase deschise. V48 schimbă în total 226 de noduri. S-au adăugat 27–30, 80, 81, 517–540, 569, 572, 574, 575, 670, 778, 793, 794, 826, 926, 1041, 1042, 1118, 1233 și 1238. Manualul motorului 602 arată că 602.91 cu cutie manuală are din 09/88 volantă cu două mase și că între motor și cutie nu există tablă: 828 este capacul din spate al blocului, cu simeringul arborelui cotit. Am refăcut volanta, clopotul, spatele blocului și al băii pe același contur și aceleași găuri, furca, rulmentul și cilindrul receptor, care stă pe dreapta. Cutia a coborât pe axa motorului. Suportul roții din spate este măsurat din fotografia pieselor demontate de pe un 190 D, iar cablurile frânei de mână trec prin gaura lui. Diferențialul urmează trei fotografii ale aceleiași punți și desenul variantei cu ASD din planșa 35/015. Senzorul de presiune a uleiului s-a mutat la filtru. Cod nou: flansa.py și bloc.py.

Au trecut src/v48/check.py (1.256 poziții, 6.959.767 triunghiuri, 1.030 noduri identice cu V47), usd.py, check_blender.py după redeschidere, tools/publish.py local și cele cinci teste din tests; tests/mobile.py verifică V12. Abateri maxime după compresie de 0,0323 mm și 0,065° la normale. Atlasul are 167,8 MB, iar site/ 50,4 MB din 100. Rămân estimate numărul de dinți ai volantei, interiorul carterului din spatele blocului, adâncimea suportului roții, lungimea nasului punții cu ASD și locul senzorului de presiune. Rămân deschise, pe lângă cele de mai sus, pârghiile de schimbare, care trebuie mutate pe stânga cutiei, lungimea carcasei cutiei și mecanismul saboților frânei de mână. Fără test pe mașină sau pe iPhone.

Ce știam că este greșit, 25 decembrie 2026: la cererea proprietarului am corectat și locurile notate mai sus ca rămase deschise. V48 schimbă în total 345 de noduri. S-au adăugat 17–21, 34–38, 44–48, 155–157, 174–181, 349, 351, 354, 357, 453, 454, 474, 481, 483, 484, 486, 488, 583–590, 592–599, 660, 673–683, 685–695, 720, 721, 725, 726, 774, 776, 928, 1043, 1052–1056, 1062–1066, 1164–1166, 1182, 1183, 1234, 1359–1363, 1373–1377, 1387–1389, 1394, 1396–1398 și 1403. Cutia este coaxială cu motorul, are 510 mm și pârghiile pe stânga, legate prin tije de schimbătorul de sub consolă. Saboții frânei de mână au încuietoare, rolă de reglaj și arcuri, iar egalizatorul stă în tunel. Roțile din față sunt la ET 49, cu fuzete, brațe, scuturi, amortizoare și traversă refăcute. Bara stabilizatoare din față și suporturile ei erau cu 110–190 mm prea în față. Patru căptușeli ale consolei au acum țesătura mochetei. Surse noi: fuzeta 201 330 21 20 de la mbspecialist.com, setul de saboți de la rpm-depot.de, piesele 54061, 54156, 54180 și 54211, plus planșele 24/015, 26/030, 26/530, 26/560, 26/590, 32/015, 32/060, 33/030, 41/015, 42/030, 46/120 și 62/030. Cod nou: cutie.py, frana.py și fata.py.

Au trecut src/v48/check.py (1.256 poziții, 7.183.687 triunghiuri, 911 noduri identice cu V47), usd.py, check_blender.py după redeschidere, tools/publish.py local și cele cinci teste din tests; tests/mobile.py verifică V12. Abateri maxime după compresie de 0,0323 mm și 0,065° la normale. Pagina locală se încarcă și izolează ansamblurile. Puntea față a fost comparată cu fotografia din camera reconstituită. Atlasul are 171,7 MB, iar site/ 51,5 MB din 100. Rămân greșite ca loc lonjeroanele din față 68 și 73, caseta de direcție și pârghiile ei. Rămân estimate coordonatele punții față (±20 mm), adâncimile fuzetei, lungimea cutiei, lățimea tunelului și arcuirea din mijloc a barei stabilizatoare. Fără test pe mașină sau pe iPhone.

## V47 • farurile, semnalizatoarele, masca, stopurile, lămpile de număr și claxoanele • 25 decembrie 2026

Claude • claude/keen-dijkstra-pj2kbo • bază V46. ID 76, 77, 275, 277, 426, 427, 619–633, 635–649, 656, 709–713, 716, 744, 745, 874, 1084–1089, 1091–1096 și 1171. Lămpile înlocuiesc volumele simple din V8 și au interior complet: reflectoare, becuri, mufe, reglaje și capace. Masca se îngustează în jos și are baghetele la treimi, ca pe un 190 D din 1992. Dispersoarele stopurilor păstrează forma din V42 și primesc roșul din fotografii. Surse: 53875, 53874, 10506, 33678, 25223, 53876, 14564, 51487, 54169, 25353, 54563 și 54100 de la Classic Mercedes Parts, un 190 E 2.5-16 Evolution I de la The MB Market și un 190 D 1992 de la Anglia Car Auctions, plus planșele 54/090, 54/555, 82/180, 82/225 și 88/135. Cod în src/v47, surse și ipoteze în docs/V47.md, docs/SURSE.md și docs/Surse.csv. Inventar local Geometrie_V47.csv.

Au trecut src/v47/check.py (1.256 poziții, 6.174.423 triunghiuri, 1.197 noduri identice cu V46), usd.py, check_blender.py după redeschidere, tools/publish.py local și cele cinci teste din tests; tests/mobile.py verifică V12. Abateri maxime după compresie de 0,0323 mm și 0,065° la normale. Lanțurile USDZ și Blender au fost refăcute de la V17. Pagina locală se încarcă fără erori, iar căutarea și izolarea farului stâng funcționează. Am comparat zece fotografii cu randări din unghiuri apropiate. Atlasul are 149,1 MB, iar site/ 46,6 MB din 100. Rămân deschise cupa octogonală din mijlocul stopului, prismele fine și inscripțiile dispersorului, traseul firelor din far, forma gâtului admisiei lângă far și cutele capacului portbagajului. Cotele sunt estimate. Fără test pe mașină sau pe iPhone.

Diferențele rămase, 25 decembrie 2026: V47 schimbă în total 62 de noduri. S-au adăugat 324, 78 și 79. La cererea proprietarului am refăcut dispersorul stopului cu prisme și inscripții, cupa octogonală din mijloc, mufa cu cinci pini, spatele semnalizatorului și firele din far. Tubul de admisie este din nou rotund, cablajul 427 ocolește pasajul roții din dreapta, iar garnitura farului nu mai intră în semnalizator. Cutele capotei portbagajului veneau de la rama interioară, care ieșea prin tablă cu până la 5 mm. Proprietarul a spus că farurile sunt la fel pe toate modelele și că mașina lui nu are ștergătoare de far. Cod nou: taillens.py și bootlid.py. Au trecut src/v47/check.py (1.256 poziții, 6.458.627 triunghiuri, 1.194 noduri identice cu V46), usd.py, check_blender.py după redeschidere, tools/publish.py local și cele cinci teste din tests; tests/mobile.py verifică V12. Abateri maxime după compresie de 0,0323 mm și 0,065° la normale. Atlasul are 157,9 MB, iar site/ 47,6 MB din 100. Rămân estimate traseul tubului de admisie din spatele farului, traseul cablajului 427 și adâncimile lămpilor. Fără test pe mașină sau pe iPhone.

## V46 • mecanismele ușilor, capotei și portbagajului, direcția, bordul, consola, peretele despărțitor și pedalele • 24 decembrie 2026

Claude • claude/epic-gauss-aag1ly • bază V45. ID 87–92, 94, 97–102, 106–110, 113–117, 119–122, 125–128, 248–258, 260–263, 265–268, 275, 302, 304, 310, 312, 323, 556, 747–751, 753–757, 759–763, 765–769, 875–879, 881–885, 887–891, 893–897, 974, 1010, 1101, 1170, 1173, 1200–1203, 1223 și 1224. Macaralele, balamalele, opritoarele, broaștele, tijele, ochii și încuietorile înlocuiesc volumele simple din V8. Ușile au tablă interioară cu goluri, iar panourile stau mai spre habitaclu sub linia mânerului, ca să încapă macaraua. Surse: 54166, 54140, 53971, 53849, 42765, 36622, 42763, 53846, 53848, 42892, 33616, 42854, 42980, 33789, 42835, 42840, 54023, 42824 și 53933, plus planșele 72/015, 72/030, 72/045, 73/015, 73/030, 73/045, 75/015, 75/030 și 88/120. Cod în src/v46, surse și ipoteze în docs/V46.md, docs/SURSE.md și docs/Surse.csv. Inventar local Geometrie_V46.csv.

Au trecut src/v46/check.py (1.256 poziții, 5.045.455 triunghiuri, 1.149 noduri identice cu V45), usd.py, check_blender.py după redeschidere, tools/publish.py local, tests/check.py, tests/current.py, tests/publish.py, tests/ui.py și tests/mobile.py, care verifică V12. Abateri maxime după compresie de 0,0323 mm și 0,063° la normale. Lanțurile USDZ și Blender au fost refăcute de la V17. Pagina locală se încarcă fără erori, iar izolarea macaralei a fost verificată. Am comparat fotografiile cu randări din unghiuri apropiate. Atlasul are 121,9 MB, iar site/ are 40,6 MB din 100. Rămân deschise garniturile care trec prin dreptul balamalelor, golurile estimate din tabla interioară, capacele de plastic ale balamalelor portbagajului și mișcarea mecanismelor. Cotele sunt estimate. Fără test pe mașină sau pe iPhone.

Continuare, 24 decembrie 2026: V46 schimbă în total 113 noduri. S-au adăugat 103, 324, 512, 513, 555 și 988. Tabla interioară a ușilor este refăcută după ușile fără panou 42971, 38749, 25228 și 42972, iar macaralele stau pe prinderile vizibile în ele. Placa broaștei urmează conturul din 54532. Capacul portbagajului are rama interioară din 54186 și 25230, balamalele sunt mutate cu circa 160 mm în față, iar tampoanele și garnitura sunt noi. Garnitura ușii din față nu mai trece prin balamale. Cod nou: inner.py. Au trecut din nou src/v46/check.py (1.256 poziții, 5.185.861 triunghiuri, 1.143 noduri identice cu V45), usd.py, check_blender.py după redeschidere, tools/publish.py local și cele cinci teste din tests. Atlasul are 124,9 MB, iar site/ 41,5 MB din 100. Rămân deschise garnitura ușii din spate, care trece prin balamale, lățimea plăcii broaștei, capacele de plastic ale balamalelor portbagajului și mișcarea mecanismelor.

Montantul B, 24 decembrie 2026: V46 schimbă în total 121 de noduri. S-au adăugat 308, 300, 129, 123, 403, 404, 411 și 412. Partea de jos a montantului are flanșe, față teșită, nas pentru balamale și prag sub ochi, după planșa 63/015 și un 190 E Evolution I de la The MB Market. Garnitura ușii din spate nu mai trece prin balamale sau opritor. Ochiul din față este înclinat pe montant, iar broasca îl prinde. Cod nou: post.py. Au trecut src/v46/check.py (1.256 poziții, 5.205.643 triunghiuri, 1.135 noduri identice cu V45), usd.py, check_blender.py după redeschidere, tools/publish.py local și cele cinci teste din tests. Pagina locală se încarcă fără erori. Atlasul are 125,2 MB, iar site/ 41,6 MB din 100. Rămân deschise lățimea plăcii broaștei, capacele de plastic ale balamalelor portbagajului și mișcarea mecanismelor. Cotele sunt estimate.

Broaștele și ochii, 24 decembrie 2026: V46 schimbă în total 127 de noduri. S-au adăugat 299, 303, 307, 311, 861 și 866. Broaștele sunt refăcute la lățimea întreagă, după 54532 și 53848, iar tabla ușilor, panourile și garniturile s-au mutat ca să încapă. Ochii 252, 258, 263 și 268 sunt refăcuți după 42892, cu limba conică și șuruburi argintii Torx. Stau pe fața din față a montanților B și C, cum arată galeria Evolution I; unghiul de 45° și placa din spate de dinainte erau greșite. Golul mare din tabla ușii din față este din nou la locul din fotografii. Capacul 201 805 01 41 (53932, 42926) aparține închiderii centralizate, planșa 80/045, nu balamalelor, cum scrie mai sus. Nu este desenat, pentru că atlasul nu are acest sistem. Au trecut src/v46/check.py (1.256 poziții, 5.486.386 triunghiuri, 1.129 noduri identice cu V45), usd.py, check_blender.py după redeschidere, tools/publish.py local și cele cinci teste din tests. Atlasul are 133,9 MB, iar site/ 42,4 MB din 100. Rămân deschise adâncitura de sub ochiul din spate, grosimea motorului macaralei și mișcarea mecanismelor. Cotele sunt estimate. Fără test pe mașină sau pe iPhone.

Direcția, 24 decembrie 2026: V46 schimbă în total 202 noduri. S-au adăugat 68, 73, 168–183, 203, 273, 349, 351, 352, 354, 355, 357, 359, 360, 385–394, 397, 398, 400, 429–436, 468–470, 475, 524, 778, 794, 925, 926, 1164, 1165, 1209–1219, 1221, 1230, 1405 și 1406. Caseta, legăturile, traversa, coloana, carcasa ei și contactul sunt refăcute după 54200, 54548, 38767, 42852, 53957, 53958, 38794, 38765, 54080, StarWiki și vederea de jos a unui Evolution I. Coloana ajunge acum la casetă, iar volanul stă la locul din desenul de fabrică. Traseele din jur sunt mutate, iar fundul din spate al băii de ulei este ridicat, ca bara centrală să treacă la bracare. Cod nou: steering.py, column.py și routes.py. Au trecut src/v46/check.py (1.256 poziții, 5.667.721 triunghiuri, 1.054 noduri identice cu V45), usd.py, check_blender.py după redeschidere, tools/publish.py local (43,4 din 100 MB) și cele cinci teste din tests. Pagina locală se încarcă fără erori. Rămân deschise bordul, cu circa 55 mm prea în față, care împinge contactul și urechile coloanei, apoi peretele despărțitor în dreptul coloanei și traseele estimate. Nu s-a testat pe mașină sau pe iPhone.

Bordul și consola, 24 decembrie 2026: V46 schimbă în total 299 de noduri. S-au adăugat 80, 81, 185–201, 204–211, 270–272, 438–446, 448, 449, 451, 452, 480–489, 491–500, 502, 521, 660–664, 771, 773, 928, 978–980, 1043, 1044, 1149–1162, 1181, 1182, 1189, 1191 și 1220. Planșa de bord, ceasurile, torpedoul, rama comenzilor, consola tunelului și scrumiera urmează 54686, 53769, 42649, 42664, 53840, 36532 și 53948, interioarele unui Evolution I și ale două W201 de la Anglia Car Auctions și planșele 42/130, 54/585, 68/180, 68/210, 68/300, 82/045, 83/150 și 83/165. Contactul, coloana și volanul au locul din fotografii; limita de 45–80 mm notată mai sus nu mai este valabilă. Tunelul este mai îngust sub consolă, dar rămâne lat unde se prind catarămile centurilor. Cod nou: dash.py, console.py și behind.py. Au trecut src/v46/check.py (1.256 poziții, 5.854.720 triunghiuri, 957 noduri identice cu V45), usd.py, check_blender.py după redeschidere, tools/publish.py local (44,8 MB din 100) și cele cinci teste din tests. Pagina locală se încarcă fără erori. Am suprapus modelul peste fotografiile de interior. Rămân estimate traseele din spatele bordului, adâncimea tăvilor, înălțimea tunelului și poziția peretelui despărțitor. Fără test pe mașină sau pe iPhone.

Peretele despărțitor, podeaua picioarelor și pedalele, 24 decembrie 2026: V46 schimbă în total 332 de noduri. S-au adăugat 65, 70, 453, 454, 490, 774, 776, 779–781, 916–923, 927, 930, 931, 956, 957, 960, 961, 968, 1046, 1050, 1081, 1118, 1198, 1233 și 1234. Panoul central are bosajul adânc pentru servofrână, pedale și coloană, iar cutiile pentru picioare au podea înclinată. Mochetele, covorașele, căptușelile consolei, canalele de aer, pedalierul și unitatea ABS sunt refăcute după 30668, 42698, 42693, 42942, 43022, 43023, 42646, 42647, 53854, 53856, 54063, 54064, 36544 și 42736, același Evolution I și planșele 24/015, 29/015, 29/030, 30/015, 49/285, 54/075, 62/045, 62/105, 68/055, 68/085, 68/300, 68/480 și 83/165. Unitatea ABS stă acum în spatele turnului din stânga, cum arată planșa. Cod nou: footwell.py, firewall.py, footpedals.py și absunit.py. Au trecut src/v46/check.py (1.256 poziții, 5.935.751 triunghiuri, 924 noduri identice cu V45), usd.py, check_blender.py după redeschidere, tools/publish.py local (45,1 MB din 100) și cele cinci teste din tests. Pagina locală se încarcă fără erori. Rămân estimate forma peretelui, pentru care nu am găsit o fotografie a caroseriei dezgolite, capacele, trecerile prin perete și locul unității ABS. Fără test pe mașină sau pe iPhone.

## V45 • compartimentul motor: frâne, ABS, siguranțe, turnuri, baterie, galerii • 23 decembrie 2026

Claude • claude/serene-cerf-npsgz7 • bază V44. ID 288, 472, 473, 475, 542–546, 653–656, 658, 932, 933, 983–985, 1078–1081 și 1192–1197, apoi 34, 36–40, 44, 46–50, 64–66, 69–71, 1055–1061, 1065–1071, 1387–1389 și 1396–1398, apoi 163–166, 427, 798 și 799, apoi 651, 657, 800, 820 și 821, apoi 1006–1010 și 1204–1207, apoi 286, 801, 803, 816, 967, 968, 975, 986, 1082, 1343, 1344 și 1348. Apoi 284, 287, 289, 384, 814, 824, 825 și 1356. Apoi 797, 800, 806, 816–818, 823, 972, 1134–1138, 1310, 1316, 1322 și 1328. Apoi 0–5, 383, 395, 400, 669, 802, 827, 930, 1116, 1117, 1350, 1353 și 1354. Apoi 64, 69, 72, 73, 95, 925–929, 931, 971, 974, 1098, 1101, 1167, 1170 și 1171, apoi 93 și 969, forma nodurilor 1101 și 1171, iar la urmă 1273, cu 798, 800, 932 și 933 refăcute, și spatele farurilor (621, 627, 629, 637, 643 și 645). Pozițiile 1411 (pompa hidraulică ASD) și 1412 (rezervorul ei) sunt noi. Servofrâna, pompa, rezervorul, unitatea ABS, cutia de siguranțe și releul de bujii înlocuiesc volumele vechi și stau ca în fotografii. Conductele și cablajele lor au capete noi, iar conductele de frână trec în fascicul pe lângă turn, prinse în blocuri de cauciuc. Peretele și chederul din stânga ocolesc servofrâna și cutia de siguranțe. Filtrul de aer este mai scurt. La observația proprietarului, turnurile amortizoarelor sunt mai rotunjite și cu circa 32 mm mai spre motor și 60 mm mai spre spate, unite cu un umăr larg al pasajului roții. După două fotografii trimise de proprietar, bateria stă transversal, peretele și chederul din dreapta trec în diagonală pe lângă turn, tubul de admisie este lung și gofrat, capacul motorului are nervuri, stea și prag, capacul filtrului are pene, iar eticheta servofrânei este galbenă. Galeria de admisie are cinci tuburi separate în S și capsulă de vacuum, galeria de evacuare are supapa EGR, filtrul de motorină are cap turnat, iar furtunul radiatorului trece prin fața filtrelor. Vasul de expansiune și rezervorul spălătorului urmează piesele W201. Capacul motorului are brațul în L, pompa de vacuum stă pe carcasa distribuției, iar termostatul a trecut în stânga. Conductele de injecție merg în fascicul pe un suport perforat, returul este din furtun textil crem, mecanismul accelerației stă pe galerie, joja turcoaz a trecut în față, iar ventilatorul are nouă pale și carcasă dreptunghiulară. Peretele negru acoperă ventilatorul încălzirii, iar conducta de încălzire ajunge la pompa de apă. Alternatorul, pompa de servodirecție și suporții motorului urmează piese demontate. Surse: fotografiile proprietarului, 54198, 42738, 42720, 25372, 25376, 25327, 28496, 32521, 25361, 25363, 25391, 42986, 53871, 53873, 25388, 26816, 51651, 33273, 53925, 25357, 25247, 41579 și 45715, un 190 D 1992, un 190 D 2.5 Turbo 1987 și planșele 42/060, 42/090, 29/030, 54/330, 54/045, 54/030, 62/030, 32/015, 24/015, 46/060, 68/055, 83/180, 50/015 și 62/060. Cod în src/v45, surse și ipoteze în docs/V45.md, docs/SURSE.md și docs/Surse.csv. Inventar local Geometrie_V45.csv.

Au trecut src/v45/check.py (1.256 poziții, 4.417.075 triunghiuri, 938 de noduri identice cu V44), usd.py, check_blender.py după redeschidere, tools/publish.py local, tests/check.py, tests/current.py, tests/publish.py, tests/ui.py și tests/mobile.py, care verifică V12. Abateri maxime după compresie de 0,0323 mm și 0,063° la normale. Lanțurile USDZ și Blender au fost refăcute de la V17, cu modulul bpy în locul aplicației Blender. Pagina locală se încarcă fără erori. Am comparat douăzeci și cinci de fotografii cu randări din unghiuri apropiate. Atlasul are 110,6 MB; limita se aplică acum pe site/, care are loc. Cablajele, aerisirea carterului, filtrul de ulei și rezervorul servodirecției stau ca în fotografii, iar aluminiul și zincul au culori mate. La cererea proprietarului, planșele EPC sunt căutate pentru fiecare piesă. Radiatorul are placă de aluminiu vizibilă, chederul trece peste mijloc, iar unitatea ABS stă la înălțimea triangulată din cele două fotografii. Capacul motorului este refăcut ca fâșie îngustă, cu bușonul îngropat. Turnurile și amortizoarele au trecut cu 60 mm spre spate, iar vasul de expansiune și rezervorul spălătorului le urmează. Tuburile galeriei urcă în arc. Filtrul de motorină are capul jumătate pătrat, cu inscripție și cablajul înfășurat în jurul lui, iar termostatul, capătul capacului și furtunul radiatorului au trecut în locurile triangulate. Vasul de expansiune, rezervorul spălătorului, rezervorul ASD și cele trei furtunuri dintre ele urmează acum fotografiile. Arcul vopsit din spatele farurilor a fost înlocuit cu panoul lat de pe mașină. Abaterile măsurate și ce rămâne din ele sunt în docs/V45.md. Servofrâna, pompa și rezervorul trapezoidal au trecut cu 112 mm spre față, filtrul de aer are circa 440 mm și colțul tăiat, iar furtunul galben are supapa în linie. Peretele despărțitor a rămas pe loc; un dom de tablă estimat îl leagă de servofrână. Rămân deschise și furtunul 670, conectorii și petele de pe materiale. Cotele sunt estimate. Fără test pe mașină sau pe iPhone.

Continuare, 24 decembrie 2026: motorul este acum înclinat cu 15° spre dreapta, după lucrarea 18.10-005 din manualul de reparații. V45 schimbă în total 318 noduri. S-au adăugat 6, 68, 73, 155, 290, 468, 470, 558, 670, 793, 794, 796, 804–813, 815, 819, 822, 826, 828, 976, 1139, 1230, 1231, 1238–1342, 1345–1347, 1349, 1351, 1352, 1355, 1357, 1358 și farurile 621–629 și 637–645. Chiulasa, axul cu came, injectoarele, distribuția și fuliile urmează desenele din manual. Piesele de pe motor se rotesc împreună, iar traseele spre caroserie au fost reașezate și nu mai trec prin piese rigide. Lonjeroanele au primit podeaua care lipsea, bateria are un locaș mai jos, iar carcasele farurilor sunt mai scurte. Cod nou: engine.py, head.py, drive.py, tilt.py, rails.py și fit.py. Înclinarea în lungul mașinii nu este documentată, deci nu este modelată.

## Publicare • limita de 100 MB mutată pe site/ • 23 decembrie 2026

Claude • claude/wizardly-goldberg-u4b0hu • de la 5881357 (main după PR 19). Fără ID-uri rezervate, geometria nu se schimbă. `tools/publish.py` verifica mărimea atlasului necomprimat, care nu ajunge pe Vercel. Acum `weigh` adună toate fișierele din `site/`, fără `.vercel`, și oprește publicarea la 100 MB, limita planului Hobby folosit de proprietar. V44 încarcă 34,9 MB din 100, deci V45 nu mai trebuie să elibereze loc, cum scrie la V43. La densitatea actuală ar încăpea de 4–5 ori mai multe triunghiuri, dar memoria telefonului poate fi limita reală și nu a fost măsurată.

Au trecut tools/publish.py local, cu lanțul refăcut de la V17, src/v44/check.py, tests/current.py, tests/publish.py și tests/ui.py. Pagina rezultată este identică octet cu octet cu cea online. Testul nou respinge un `site/` peste limită și acceptă un atlas brut mai mare. Fără test pe iPhone. Etapa propusă: modelul separat de pagină, împărțit pe ansambluri, cu două niveluri de detaliu.

## V44 • finisajul barelor • 22 decembrie 2026

Claude • claude/determined-ptolemy-6518ys • bază V43. ID 149 și 153. Proprietarul a semnalat că barele nu sunt complet negre. V42 trecuse greșit pe negru spoilerul din față și fusta din spate. Acum au materialul 22, al panourilor Sacco, iar neagră rămâne numai banda, plus inserția din spatele fantelor. Forma este neschimbată. Surse: indicația proprietarului, un 190 E 1989 și un 190 D 1992, Anglia Car Auctions. Cod în src/v44, surse și limite în docs/V44.md, docs/SURSE.md și docs/Surse.csv. Inventar local Geometrie_V44.csv.

Au trecut src/v44/check.py (1.254 poziții, 3.960.734 triunghiuri, 1.252 noduri identice cu V43), usd.py, check_blender.py după redeschidere, tools/publish.py local, tests/check.py, tests/current.py, tests/publish.py, tests/ui.py și tests/mobile.py, care verifică V12. Lanțurile USDZ și Blender au fost refăcute de la V17. Pagina locală se încarcă fără erori. Am comparat patru unghiuri cu fotografiile exemplarului din 1989. Atlasul are 99,6 MB (95,0 MiB), ca V43. Nuanța panourilor rămâne o aproximație vizuală. Fără test pe mașină sau pe iPhone.

## V43 • încălzirea și ventilația, conductele de aer și căptușelile consolei • 22 decembrie 2026

Claude • claude/admiring-ride-n5rxfq • bază V42. ID 80, 83, 203, 270, 362–381, 443–446, 448–455, 475, 480, 486–489, 493, 669–671, 771, 773, 774, 776, 925, 929, 930, 1189 și 1221. Unitatea de încălzire, ventilatorul, robinetul de apă, furtunurile, conductele de aer, spatele comenzilor și căptușelile din mochetă ale consolei înlocuiesc volumele din V8. Vecinii au decupaje și trasee mutate. Surse: 53893, 42657, 38862, 36477, 53892, 53953, 53866, 25196, 36574, 25192, 30611, 25139, 33584, 33580, 25136, 33581, 33582, 25261, 25262 și 42647, plus planșele 83/045, 83/150, 83/165, 83/180, 68/300 și 62/120. Cod în src/v43, surse și ipoteze în docs/V43.md, docs/SURSE.md și docs/Surse.csv. Inventar local Geometrie_V43.csv.

Au trecut src/v43/check.py (1.254 poziții, 3.960.734 triunghiuri, 1.199 noduri identice cu V42), usd.py, check_blender.py după redeschidere, tools/publish.py local, tests/check.py, tests/current.py, tests/publish.py, tests/ui.py și tests/mobile.py, care verifică V12. Abateri maxime după compresie de 0,0323 mm și 0,063° la normale. Pagina locală se încarcă fără erori. Am comparat zece fotografii cu randări din unghiuri apropiate. Atlasul are 99,6 MB (95,0 MiB), iar limita de publicare este 100 MiB, deci următoarea versiune trebuie să elibereze loc. Rămân deschise picioarele de aer prea scurte, cotul conductei stângi, grosimea conductelor de sub covor și capătul din spate al căptușelilor. Cotele sunt estimate. Fără test pe mașină sau pe iPhone.

## V42 • exteriorul: barele, pragurile, aripile, grila, mânerele și oglinzile • 22 decembrie 2026

Claude • claude/relaxed-darwin-gjx335 • bază V41. ID 76–79, 137–144, 148–150, 153, 326, 327, 330, 331, 334, 335, 338, 339, 709, 710, 836–838, 840–842, 844–846, 848–850, 852, 853, 856, 857, 874, 957, 1084, 1091, 1098, 1099, 1120, 1121, 1127–1129, 1131, 1172, 1200–1203, 1407 și 1408. Barele, spoilerul și fusta urmează desenul cotat de fabrică. Aripile ajung în planul ușii și nu mai au pete. Pragul este continuu, cu capace de cric. Grila are lamele, iar mânerele sunt negre, cu bloc separat și butuc metalic. Banda din două linii urcă sub muchia curbată a ușilor și continuă pe portbagaj. Barele au linie cromată și partea de jos închisă la culoare. Locașurile mânerelor sunt rotunjite, stopurile au cinci trepte și catadioptru aprins, lamelele grilei sunt gri, iar capacele de roți gri mat. Pasajele față au carenaje întregi. Surse: șase fotografii ale mașinii proprietarului (în afara depozitului), desenul din references, un 190 D 1992, un 190 E 1991, 54218, 14716, 42976, 30900 și 54563. Cod în src/v42, surse și ipoteze în docs/V42.md, docs/SURSE.md și docs/Surse.csv. Inventar local Geometrie_V42.csv.

Au trecut src/v42/check.py (1.254 poziții, 3.796.425 triunghiuri, 1.193 noduri identice cu V41), usd.py, check_blender.py după redeschidere, tools/publish.py local, tests/check.py, tests/current.py, tests/publish.py, tests/ui.py și tests/mobile.py, care verifică V12. Abateri maxime după compresie de 0,0323 mm și 0,059° la normale. Pagina locală se încarcă fără erori. Am comparat nouă unghiuri cu fotografiile și proiecțiile cu desenul. Atlasul are 96,5 MB. Rămân deschise fusta din spate mai puțin înclinată din cauza roții de rezervă, poziția mânerelor cu 13–19 mm mai sus decât în desen și tabla pasajelor față în culoarea caroseriei. Fără test pe mașină sau pe iPhone.

## V41 • torpedoul, articulația cotierei, covorașele și pedalierul • 22 decembrie 2026

Claude • claude/tender-planck-n3cw0x • bază V40. ID 203, 503–505, 774–777, 916–923 și 1149–1162. Fața torpedoului era desenată în planșa 203. A trecut în piesele torpedoului, iar planșa are acum o deschidere. Capacul, cutia, lampa și comutatorul urmează piese demontate. Articulația cotierei are ax, tambur, arcuri și pârghie. Covorașele se mulează pe podea și au bordură. Pedalierul are suport turnat, brațe din platbandă, cauciucuri cu nervuri și pompa de ambreiaj în habitaclu. Surse: 25168, 42676, 14727, 33875, 31562, 54048, 54049, 42698, 33710, 30668, 26828, 31129, 30616, 31780, 42693, 25178, un Evolution I, instrucțiunile W201 e.V. și planșele 68/210, 91/195, 68/085, 29/015, 29/030, 30/015, 82/045, 82/165. Cod în src/v41, surse și ipoteze în docs/V41.md, docs/SURSE.md și docs/Surse.csv. Inventar local Geometrie_V41.csv.

Au trecut src/v41/check.py (1.254 poziții, 3.814.807 triunghiuri, 1.224 noduri identice cu V40), usd.py, check_blender.py după redeschidere, tools/publish.py local, tests/check.py, tests/current.py, tests/publish.py, tests/ui.py și, pentru prima dată, tests/mobile.py, care verifică V12. Abateri maxime după compresie de 0,0322 mm și 0,059° la normale. Pagina locală se încarcă fără erori. Am pus opt randări lângă fotografii din unghiuri apropiate. Cotele sunt estimate. Atlasul are 94,4 MB. Rămân din V8, printre altele, 482, 486–491, 778–781, 1018, 1024, 1030, 1036, 213 și conducta 475, care trece peste mochetă. Fără test pe mașină sau pe iPhone.

## V40 • polița spate, scrumiera și capacul de sub bord • 22 decembrie 2026

Claude • claude/festive-planck-6cr0kd • bază V39. ID 210, 485, 963, 964, 965 și 981, plus textura la 303 și 311. Polița este din mochetă, cu rulou, ramă neagră, zăvor și marginea curbată după lunetă. Trusa stă în tava ei, iar difuzoarele au grile cu nervuri fine. Scrumiera și capacul de sub bord urmează piese albastre demontate. Indicii care încap pe 16 biți sunt scriși așa. Cod în src/v40, surse și ipoteze în docs/V40.md, docs/SURSE.md și docs/Surse.csv. Inventar local Geometrie_V40.csv.

Au trecut src/v40/check.py (1.254 poziții, 3.762.107 triunghiuri, 1.246 noduri identice cu V39), usd.py, check_blender.py după redeschidere, tools/publish.py local, tests/check.py, tests/current.py, tests/publish.py și tests/ui.py. Abateri maxime după compresie de 0,0322 mm și 0,059° la normale. Pagina locală se încarcă fără erori. tests/mobile.py nu a rulat, lipsește modulul Playwright pentru Python. Cotele sunt estimate. Atlasul are 93,2 MB. Rămân din V8 interiorul torpedoului, articulația cotierei, covorașele, pedalele și conductele de aer.

## V39 • deschiderile ușilor • 21 decembrie 2026

Claude • claude/festive-planck-6cr0kd • bază V38. ID 110, 117, 123, 129, 298, 299, 303, 304, 306, 307, 311, 312, 860, 861, 863, 865, 866, 868 și 938. Flanșele, bordurile și chederele ușilor urmează contururi continue. Bordura este textilă și albastră, ca pe un 190 D 1992. Ornamentele A, B și C intră sub ea, iar căptușeala se oprește pe flanșă. Surse: un Evolution I, un 190 D 1992 albastru, chedere demontate și planșele 63/015, 69/015, 72/015, 73/015. Cod în src/v39, surse și ipoteze în docs/V39.md, docs/SURSE.md și docs/Surse.csv. Inventar local Geometrie_V39.csv.

Au trecut src/v39/check.py (1.254 poziții, 3.714.515 triunghiuri, 1.235 noduri identice cu V38), usd.py, check_blender.py după redeschidere, tools/publish.py local, tests/check.py, tests/current.py, tests/publish.py și tests/ui.py. Abateri maxime după compresie de 0,0322 mm și 0,059° la normale. Am comparat montantul A cu fotografia. tests/mobile.py nu a rulat, lipsește modulul Playwright pentru Python. Cotele sunt estimate. Atlasul are 94,7 MB, aproape de limita de 100 MB. Urmează polița spate cu difuzoarele, scrumiera spate și capacele de sub bord.

## V38 • montanții, spătarul și centurile spate • 21 decembrie 2026

Claude • claude/festive-planck-6cr0kd • bază V37. ID 134, 408–410, 416–418, 860, 863–865, 868, 869 și 938. Ornamentele montanților A și C sunt refăcute. Chinga spate iese prin fanta panoului, iar ruloul stă sub poliță. Spătarul coboară cu 131 mm, la nivelul poliței. Căptușeala ajunge la lunetă. Surse: un Evolution I, un 190 D 1992 albastru, 25269, 42979 și planșele 69/015, 92/015, 97/045. Cod în src/v38, surse și ipoteze în docs/V38.md, docs/SURSE.md și docs/Surse.csv. Inventar local Geometrie_V38.csv.

Au trecut src/v38/check.py (1.254 poziții, 3.624.220 triunghiuri, 1.240 noduri identice cu V37), usd.py, check_blender.py după redeschidere, tools/publish.py local, tests/check.py, tests/current.py, tests/publish.py și tests/ui.py. Abateri maxime după compresie de 0,0322 mm și 0,059° la normale. Am comparat montanții A și C cu fotografiile. tests/mobile.py nu a rulat, lipsește modulul Playwright pentru Python. Cotele sunt estimate. Urmează chederele și ramele ușilor, care au încă trepte din V8.

## V37 • comenzile de la bord • 21 decembrie 2026

Claude • claude/festive-planck-6cr0kd • bază V36. ID 203, 206, 207, 209, 359, 360, 438–442, 492, 495, 496, 906 și 1218. Comutatorul de lumini, contactul, carcasa coloanei, comenzile de încălzire, scrumiera, bricheta și lamelele laterale ale consolei sunt refăcute după fotografii. Bordul are locașuri decupate. Plafoniera are martori roșii. Proprietarul i-a confirmat, la fel ca rotița 0–3 și fața de încălzire din plastic albastru. Surse: un 190 D 1992 albastru, un 190 E suedez, un Evolution I, 53939 și planșele 46/105, 54/450, 68/180, 68/300, 82/165, 83/150. Cod în src/v37, surse și ipoteze în docs/V37.md, docs/SURSE.md și docs/Surse.csv. Inventar local Geometrie_V37.csv.

Au trecut src/v37/check.py (1.254 poziții, 3.588.124 triunghiuri, 1.238 noduri identice cu V36), usd.py, check_blender.py după redeschidere, tools/publish.py local, tests/check.py, tests/current.py, tests/publish.py și tests/ui.py. Abateri maxime după compresie de 0,0322 mm și 0,059° la normale. Am comparat alăturat panoul de lumini și încălzirea cu fotografiile și am deschis pagina locală fără erori. tests/mobile.py nu a rulat, lipsește modulul Playwright pentru Python. Cotele sunt estimate. Rămân deschise fontul original al simbolurilor, lungimea lamelelor laterale și scrumiera spate, încă din V8.

## V36 • plafonul • 21 decembrie 2026

Claude • claude/festive-planck-6cr0kd • bază V35. ID 899–910 și 938–940. Traversa din față, parasolarele, plafonierele, oglinda și mânerele sunt refăcute după piese demontate. Căptușeala este tăiată la traversă și are ton gri și trei benzi cusute la arcuri. Proprietarul a confirmat plafonul gri, fără trapă. Mânerele din spate sunt mutate lângă montantul B. Atlasul nu mai păstrează geometria înlocuită în versiunile trecute și scade la 91,1 MB. Surse: 25204, 25205, 42680, 25252–25254, 25193, 53939, 38838, 51432, 51444, patru mașini fotografiate, dintre care una fără trapă, și planșele 69/015, 69/030, 82/165. Cod în src/v36, surse și ipoteze în docs/V36.md, docs/SURSE.md și docs/Surse.csv. Inventar local Geometrie_V36.csv.

Au trecut src/v36/check.py (1.254 poziții, 3.582.330 triunghiuri, 1.239 noduri identice cu V35), usd.py, check_blender.py după redeschidere, tools/publish.py local, tests/check.py, tests/current.py, tests/publish.py și tests/ui.py. Abateri maxime după compresie de 0,0322 mm și 0,059° la normale. Am comparat alăturat cinci piese cu fotografiile lor și am deschis pagina locală fără erori. tests/mobile.py nu a rulat, lipsește modulul Playwright pentru Python. Cotele și nuanța exactă de gri sunt estimate. Rămân deschise martorii roșii din plafonieră și contactele vechi ale căptușelii cu lonjeroanele. Fără test pe mașină sau pe iPhone.

## V35 • fețele de uși • 21 decembrie 2026

Claude • claude/festive-planck-6cr0kd • bază V34. ID 875–879, 881–885, 887–891 și 893–897. Panourile, cotierele, mânerele de tragere, ramele, buzunarele, butoanele și comutatoarele spate sunt refăcute. Proprietarul a pierdut o variantă locală făcută cu alt instrument. Capturile ei au fost doar listă de repere, iar formele vin din fotografii. Proprietarul a confirmat geamurile electrice în spate. Surse: 42673, 10355, 36620, 10323, 36589, trei mașini fotografiate și planșele 72/200, 72/030, 73/075, 73/030, 82/045. Cod în src/v35, surse și ipoteze în docs/V35.md, docs/SURSE.md și docs/Surse.csv. Inventar local Geometrie_V35.csv.

Au trecut src/v35/check.py (1.254 poziții, 3.472.023 triunghiuri, 1.234 noduri identice cu V34), usd.py, check_blender.py după redeschidere, tools/publish.py local, tests/check.py, tests/current.py, tests/publish.py și tests/ui.py. Abateri maxime după compresie de 0,0322 mm și 0,059° la normale. Am comparat alăturat ușa spate cu 42673 și ușa față cu un 190 E 1989 și am deschis pagina locală fără erori. tests/mobile.py nu a rulat, lipsește modulul Playwright pentru Python. Cotele sunt estimate. Rămân deschise ornamentul negru al broaștei, care nu este în inventar, și desenul mai mărunt al stofei din fotografii. Fără test pe mașină sau pe iPhone.

## V34 • baza montanților B, pragurile și relieful materialelor • 21 decembrie 2026

Claude • claude/festive-planck-6cr0kd • bază V33. ID 275, 300, 301, 303, 304, 308, 309, 311, 312, 404, 406, 412, 414, 771–773, 782–785, 861, 862, 866, 867 și 1189. Montanții se evazează spre prag, pragurile au perete interior, iar ornamentele de prag au treaptă striată și canal de cabluri. Ornamentele B au proporțiile din fotografii, 180 mm la rost și 300 mm la aripi, fără umărul retras din V33. Vizualizatorul și scenele Blender au relief de piele pe plasticul interior albastru și țesătură pe chingi. Surse: 14609, 31679, 38714, 38711, 30588, 39055 și planșele 63/015, 68/480. Cod în src/v34, surse și ipoteze în docs/V34.md, docs/SURSE.md și docs/Surse.csv. Inventar local Geometrie_V34.csv. AGENTS.md cere acum, la acordul proprietarului, comparația fotografie–model din același unghi.

Au trecut src/v34/check.py (1.254 poziții, 3.287.529 triunghiuri, 1.229 noduri identice cu V33), usd.py, check_blender.py după redeschidere, tools/publish.py local, tests/current.py, tests/publish.py și tests/ui.py. Abateri maxime după compresie de 0,0322 mm și 0,059° la normale. Am inspectat șase randări, am comparat capacul cu 30588 din față și am deschis pagina locală fără erori. Proprietarul nu are măsurători, deci lățimile rămân estimate din fotografii. Rămân deschise conturul ușilor față de montantul nou, contactul cablului de antenă la capetele canalului și relieful în USDZ și în modul Fotorealist. Fără test pe mașină sau pe iPhone.

## V33 • ornamentele montanților B și glisorul centurii • 21 decembrie 2026

Claude • claude/festive-planck-6cr0kd • bază V32, main f70f941. ID 404, 405, 412, 413, 861, 862, 864, 866, 867 și 869. Ornamentul lung coboară acum de la plafon la capacul de prag, capacul 201 692 01 22 are forma scundă cu aripi, iar glisorul are cupolă nervurată și buton. Ghidajul și chinga trec pe sub cupolă. Surse: 25335 (190 D), 30588, 38711, 39055 și planșa 69/015. Cod în src/v33, surse și ipoteze în docs/V33.md, docs/SURSE.md și docs/Surse.csv. Inventar local Geometrie_V33.csv.

Au trecut src/v33/check.py (1.254 poziții, 3.288.129 triunghiuri, 1.244 noduri identice cu V32), usd.py, check_blender.py după redeschidere, tools/publish.py local, tests/current.py, tests/publish.py și tests/ui.py. Abateri maxime după compresie de 0,0322 mm și 0,059° la normale. Am inspectat cele șase randări și am rulat lanțul Blender și USDZ V17–V32 cu bpy 5.3.1. Rămân deschise lățimea reală a montantului (structura V8 este mai îngustă decât piesele fotografiate), umărul retras de lângă ancoră și poziția glisorului. Fără fotografie a montajului complet, măsurători pe mașină sau test pe iPhone.

## V32 • trecerile centurilor prin montanții B • 20 decembrie 2026

Codex • codex/interior-v28 • bază V31 c5e32d3. Am decupat fețele interioare 300 și 308, am refăcut secțiunile în U ale ornamentelor 861 și 866 și am înlocuit ramele față de pe 864 și 869, păstrând inelele spate. Repere din 63/015, 69/015 și 97/015, ornamentele 38711 și 42653 și setul 39055. Generator în src/v32/pillars.py, surse și ipoteze în docs/V32.md, docs/SURSE.md și docs/Surse.csv. Inventar local Geometrie_V32.csv.

Verificări locale V31 și V32, inclusiv 1.248 noduri identice din 1.254, 3.271.085 triunghiuri, probe prin raze, contacte pe ambele părți și autointersecții ale chingilor și ornamentelor în Blender. Am verificat șase randări și am redeschis USDZ. Compresia web are abateri maxime de 0,0322 mm și 0,059° la normale. Testele interfeței V16–V32 au trecut. Profilurile ascunse și cotele sunt estimări. Model static, fără test pe mașină sau pe iPhone.

## V31 • centurile față • 20 decembrie 2026

Codex • codex/interior-v28 • bază V30 4c7d988. ID 403–407 și 411–415. Am refăcut rulourile, traseele continue prin ghidaje și limbi, ancorele și închizătoarele cu glisiere. Am adaptat colivia la ornamentul inferior și am retras ancora de lângă cablul antenei. Repere din planșele 97/015 și 91/165, Cannstatt 39055, 30709 și 30884, piese dreapta și interioare W201 din 1990. Cod în src/v31, surse și estimări în docs/V31.md, docs/SURSE.md și docs/Surse.csv. Inventar local Geometrie_V31.csv.

Verificările V30 și V31 au trecut. 1.254 poziții, 3.262.717 triunghiuri, 1.244 noduri păstrate. Am verificat cele nouă randări, continuitatea, prinderile, simetria și autointersecțiile chingilor în Blender. Am redeschis USDZ și am verificat interfața V16–V31 și compresia web cu abateri maxime de 0,0322 mm și 0,059° la normale. Montantul și ornamentul V30 păstrează suprafețe continue la ieșirea chingii și pivot. Cablajul doar la șofer este o ipoteză. Model static, fără măsurători pe mașină, teste funcționale sau verificare pe iPhone. Livrări locale, fără publicare.

## V30 • centurile spate • 20 decembrie 2026

Codex • codex/interior-v28 • bază V29 4254380. Am refăcut rulourile, ghidajele, chingile și închizătoarele pentru ID 408–410, 416–418 și 420–421 după planșa 97/045, fotografiile Cannstatt 10383, 10384, 33833 și 42805 și montajele din 190 E 1989 și 190 D 1992. Am corectat pliul chingii centrale lângă cataramă. Cod în src/v30, surse și ipoteze în docs/V30.md, docs/SURSE.md și docs/Surse.csv, inventar local Geometrie_V30.csv.

Au trecut verificările V29 și V30, inclusiv simetria, prinderile, separarea de vecini și controlul autointersecțiilor pe fiecare porțiune de chingă în Blender. Am inspectat opt randări de montaj și piese izolate și am redeschis USDZ. Atlasul web păstrează 1.254 poziții și 3.203.557 triunghiuri, cu abateri maxime după compresie de 0,0322 mm și 0,059° la normale. Testele interfeței V16–V30 au trecut. Model static cu dimensiuni estimate, fără verificare pe mașină, probe funcționale sau test pe iPhone. Livrări locale, fără publicare.

## V29 • bancheta spate • 20 decembrie 2026

Codex • codex/interior-v28 • bază V28 6fc06b3. ID 131–135, planșa 92/015, Cannstatt 25269 și 42979, 190 E 1989 și 190 D 1992. Am modelat perna, spătarul, cadrul ajurat, clemele, ghidajele de cataramă și consolele. Fără cotieră și tetiere spate, după configurația din atlas. Cote estimate, echipare și suport intern neconfirmate. Cod în src/v29, surse și ipoteze în docs/V29.md, docs/SURSE.md și docs/Surse.csv, inventar local Geometrie_V29.csv.

Au trecut verificările V28 și V29, controlul Blender după redeschidere, USDZ, tools/publish.py local și tests/ui.py. 1.254 poziții, 1.249 păstrate identic, 3.177.827 triunghiuri. Abatere maximă după compresie 0,0322 mm și 0,058° la normale. Am inspectat opt randări și am verificat volumele, canalele, contactele, pasajele roților, separarea de centuri, podea, lunetă, poliță și rezervor. Fără test pe mașină sau iPhone. Fișierele generate rămân locale.

## V28 • corectură de formă după scaunul fizic • 20 decembrie 2026

Codex • codex/interior-v28 • continuare după 578054c, reconstrucție din V27. Prima trecere lăsa tapițeria V22 neschimbată. Cele nouă vederi Cannstatt și galeriile Anglia Car Auctions au ghidat refacerea șezuturilor 1017/1029, spătarelor 1019/1031, tetierelor 1022/1034 și cotierei 502. Am adaptat panourile, plasele, ghidajele și apărătorile laterale. Celelalte ID-uri rămân cele din intrarea de mai jos. Surse și cote estimate în docs/V28.md, docs/SURSE.md și docs/Surse.csv. Geometrie în src/v28/upholstery.py și seats.py, integrare în rebuild.py, studio.py, check.py și check_blender.py. Inventar local Geometrie_V28.csv.

Am inspectat 11 randări. Au trecut controlul atlasului, al volumelor închise ale tapițeriei scaunelor, al contactelor în Blender, USDZ, tools/publish.py local și tests/ui.py. 19 componente revizuite, 1.235 păstrate identic, 3.158.695 triunghiuri. Abatere maximă după compresie 0,0322 mm și 0,058° la normale. Varianta exactă a tapițeriei și comenzilor nu este confirmată. Fără măsurare fizică sau test pe iPhone.

## V28 • scaune față • 20 decembrie 2026

Codex • codex/interior-v28 • bază V27 integrată, adb6b5b. Am refăcut panourile, plasele, ghidajele, manetele, capacele și rozetele 1020–1021, 1023, 1025–1027, 1032–1033, 1035, 1037–1039. Planșe 91/030, 91/090 și 91/165, spătar de 190 E, secțiuni V22 și axe V27. Cote estimate în docs/V28.md. Cod în src/v28, inventar local Geometrie_V28.csv, referințe în docs/Surse.csv și docs/SURSE.md.

Au trecut tests/current.py, verificările V27 și V28, controlul Blender 5.3.1 după redeschidere, exportul USDZ, tools/publish.py local, tests/publish.py și tests/ui.py. Am inspectat șase randări. Contactele cu suporturile, panourile, spătarele și tetierele sunt verificate bilateral prin BVH. Din 1.254 de componente, 1.242 sunt identice cu V27. Total 3.147.965 triunghiuri. Abaterea maximă după compresia web este 0,0322 mm și 0,058° la normale. Fișierele generate rămân locale. Fără verificare fizică, cinematică sau pe iPhone.

## V27 • corectură publicare • 19 decembrie 2026

Claude • claude/nice-newton-691dov • bază codex/instrumente-v27 b14d927. Verificarea „atlas” a PR 12 se oprea în tools/web/optimize.mjs cu `texturi.22`: furnirul consolei din src/v23/wood.py, folosit de materialul piesei 481, era singura textură înglobată ca URI data:, iar gltfpack o muta într-un bufferView. Acum imaginea intră în Rt.imgs, ca texturile moștenite, iar glTF o cere ca w201img/22. Geometria, ID-urile și materialele rămân aceleași.

Au trecut tools/publish.py --rebuild (1.254 piese, 3.082.853 triunghiuri, abatere maximă 0,0322 mm și 0,058° la normale), tests/current.py, tests/publish.py, tests/ui.py și src/v23–v27/check.py. Pagina din site/ s-a încărcat în Chromium fără erori de textură. Nu am regenerat Blender sau USDZ, care încarcă Furnir.png separat. Fără probă pe iPhone.

## V27 • instrumente și volan • 19 decembrie 2026

Codex • codex/instrumente-v27 • bază V26 21da270. În src/v27, instruments.py modelează 185 și 187–192, iar spokes.py modelează 1209 și 1213. [Surse și estimări](V27.md) și [inventar de surse](Surse.csv). base.py și rebuild.py generează atlasul și Geometrie_V27.csv cu 1.254 poziții, 3.082.853 triunghiuri și 1.245 de noduri păstrate din V26. studio.py adaugă scenele 129–135.

Verificate vizual cele șapte randări. Au trecut src/v26/check.py, src/v27/check.py, src/v27/check_blender.py, src/v27/usd.py, tests/current.py, tests/ui.py și tests/publish.py. Controlul spițelor include ambele capete. Fără probă fizică, browser interactiv sau iPhone. Fișierele generate rămân locale.

## V26 • bord și volan • 19 decembrie 2026

Codex • codex/bord-v26 • bază V25 a26b7d4. În src/v26, gauges.py actualizează 185 și 187–192, air.py actualizează 211, 438–441 și 493, audio.py modelează 978, steering.py remodelează 1209. marks.py generează marcajele. [Fotografii și cote estimate](V26.md) și [inventar de surse](Surse.csv). base.py și rebuild.py generează Geometrie_V26.csv și atlasul cu 1.254 poziții, 3.073.723 triunghiuri și 1.239 de noduri păstrate din V25. studio.py adaugă scenele 120–128.

Verificate vizual cele nouă randări. Au trecut src/v25/check.py, src/v26/check.py, src/v26/check_blender.py, src/v26/usd.py, tests/current.py, tests/ui.py și tests/publish.py. Fără probă fizică, browser interactiv sau iPhone. Fișierele generate rămân locale.

## V25 • comenzile șoferului • 19 decembrie 2026

Codex • codex/interior-v25 • bază V24 e1689b7. AGENTS.md cere explicit comparația cu fotografii reale și la rafinări. În src/v25, driver.py modelează perna 1213, emblema 1214, maneta 1215 și cilindrul 1218. shift.py modelează mânerul 1044. [Surse și estimări](V25.md) și [inventar](Surse.csv). base.py și rebuild.py generează atlasul și Geometrie_V25.csv cu 1.254 poziții, 2.993.549 triunghiuri și 1.249 de noduri păstrate din V24. studio.py adaugă scenele 114–119. usd.py elimină și geometriile vechi ale materialelor 151 și 152.

Verificate local toate cele șase randări, src/v24/check.py, src/v25/check.py, src/v25/check_blender.py, src/v25/usd.py, tests/current.py, tests/ui.py și tests/publish.py. Fără probă fizică, browser interactiv sau iPhone. Fișierele generate rămân locale.

## V24 • profilul bordului și placa schimbătorului • 19 decembrie 2026

Codex • codex/consola-v24 • bază V23 d161dc5. Planșă și comenzi în src/v24/fascia.py pentru 185, 203–205, 211, 480, 493, 498–500. Tunel în src/v24/tunnel.py pentru 481, 483, 484, 494, 497 și 979. Proprietarul confirmă patru geamuri electrice. [Comparații foto, estimări și reproducere](V24.md) și [inventar de surse](Surse.csv). În src/v24, base.py și rebuild.py generează atlasul și Geometrie_V24.csv cu 1.254 poziții, 2.970.101 triunghiuri și 1.238 de noduri păstrate din V23. Scenele 107–113 din studio.py includ placa izolată de manetă și profilul fără volan.

Au trecut src/v23/check.py, src/v24/check.py, src/v24/check_blender.py, src/v24/usd.py, tests/current.py, tests/ui.py și tests/publish.py. Verificare vizuală locală a celor șapte randări. Fără probă pe mașină, în browser sau pe iPhone. Fișierele generate rămân locale.

## V23 • bord, volan și consolă • 19 decembrie 2026

Codex • codex/bord-v23 • V22 din 01b8bc6. ID-uri 185, 203, 211, 438–441, 480, 481, 483, 484, 493, 494, 497, 500, 979, 1043, 1044, 1209 și 1213. Proprietarul confirmă lemnul doar pe placa schimbătorului și avariile jos. Fotografia privată a ghidat formele, fără a intra în proiect. Cotele rămân estimate. [Surse și limite](V23.md), [index](Surse.csv). În src/v23 se află dash.py, wheel.py, console.py, wood.py, details.py, shapes.py, base.py, rebuild.py, studio.py, usd.py și verificările. Inventarul Geometrie_V23.csv are 1.254 de poziții, 2.950.170 de triunghiuri și 1.234 de poziții identice cu V22.

Verificări locale cu tests/current.py, src/v22/check.py, src/v23/check.py, src/v23/check_blender.py, src/v23/usd.py, tests/ui.py și tests/publish.py. Scenele 97–106 includ volanul izolat și avariile de lângă schimbător. Pârghia traversează tunelul și mocheta fără decupaj în aceste piese. Interacțiunea în browser și afișarea pe iPhone nu au fost verificate. Nepublicat.

## V22 • interior, scaune față • 19 decembrie 2026

Codex • codex/interior-v22 • V21 din 757087f. Am refăcut pernele, spătarele și tetierele 1017, 1019, 1022, 1029, 1031, 1034 după EPC 91/030 și fotografii 190 D și 190 E. Cotele sunt estimate din secțiuni V21 și proporții fotografice. Vezi [V22](V22.md), docs/Surse.csv și src/v22 (seats.py, base.py, rebuild.py, studio.py, usd.py și verificările). Inventarul Geometrie_V22.csv are 1.254 de poziții, 2.807.650 de triunghiuri și 1.248 de poziții identice cu V21.

Au trecut tests/current.py, src/v21/check.py, src/v22/check.py, src/v22/check_blender.py, src/v22/usd.py, tests/ui.py și tests/publish.py. Am inspectat scenele 93–96. Nu am măsurat mașina și nu am testat pe iPhone. Livrări locale, fără publicare.

## V21 • ștergător, rosturi și suprapuneri la exterior • 19 decembrie 2026

Claude • claude/v20-exterior-refinement-20df6a • de la c5cbfb4 (main după PR 10), bază V20. ID-uri rezervate: 110, 131, 132, 134, 149, 150, 298, 303, 342, 409, 410, 417, 418, 423, 741, 742, 772, 773, 788, 830–834, 913, 914, 1011, 1112, 1200–1203 și 1226–1228.

Proprietarul a cerut refacerea ștergătorului și verificarea restului exteriorului. În V20, axul ștergătorului trecea prin parbriz, iar mecanismul era în bord. Le-am refăcut după planșa 82/120 și fotografiile cu capota deschisă ale unui 190 E din 1991. Duzele sunt acum pe capotă. Am corectat și clapeta rezervorului, golul de la stâlpul C, fanta de sub geamuri, jgheaburile plafonului, colțul din dreapta al parbrizului, pasajele spate și peretele barei care trecea prin motor. Vezi [cotele, sursele și ce rămâne deschis](V21.md) și [indexul](Surse.csv). Cotele sunt estimate.

Cod în src/v21 (wiper.py, body.py, rebuild.py, usd.py, studio.py și controalele). Duzele rămân în ansamblul spălătorului, dar se ridică odată cu capota, printr-o modificare a codului de vizualizare din rebuild.py. Pentru asta am schimbat și un rând din tools/ui.py. Inventarul generat are 1.254 de poziții și 2.846.866 de triunghiuri; 1.219 poziții sunt identice cu V20.

Au trecut check.py, check_blender.py (capota în 131 de poziții), usd.py, tests/current.py, tests/publish.py, tests/ui.py și tools/publish.py (abatere maximă 0,0322 mm). Am inspectat scenele 85–92. În atlasul din site/, prin HTTP local, am verificat căutarea și izolarea brațului și mișcarea duzelor cu capota. Nu am verificat pe mașină sau pe iPhone. Nepublicat.

## V20 • capotă, faruri și traversă • 19 decembrie 2026

Codex pe `codex/traversa-v20`, pornind din 1656635 după integrarea V19. În src/v20/nose.py am corectat marginea capotei 348, cablul 95, garniturile 620/636, panoul 1101, întăriturile 1171 și prinderea 1173. Referințele reale, cotele și comenzile sunt în [V20](V20.md) și [Surse.csv](Surse.csv). Inventarul Geometrie_V20.csv are 1.254 poziții și 2.786.323 triunghiuri.

Au trecut tests/current.py, src/v19/check.py, src/v20/check.py, src/v20/check_blender.py, tests/ui.py, tests/publish.py, controlul USDZ și compresia locală. Am verificat cele patru randări și piesele izolate. La 131 de poziții ale capotei nu apar intersecții cu farurile și structura testată. Publicarea V20 pe w201-atlas.vercel.app se face prin fluxul GitHub după integrarea în main, cu verificarea paginii online față de fișierul construit.

## V19 • control înainte de publicare • 19 decembrie 2026

Codex pe `codex/exterior-v19`, după 922c566. În src/v19/pillar.py am degajat ornamentul 741 de cadru, aripi și plafon, am unit deflectoarele cu panoul și am decupat nervurile suportului. În mirrors.py am ajustat 852/853 și 856/857 după fotografiile Benzwerk, cu rost între capac și ramă. Referințele și cotele sunt în [V19](V19.md), SURSE.md și Surse.csv. Inventarul generat are 1.254 poziții și 2.782.147 triunghiuri. Testul check_blender.py controlează acum 741 față de toate celelalte 1.253 obiecte și între cele două materiale. Nicio intersecție detectată. Livrările anterioare rămân intacte. Publicare prin fluxul GitHub la integrarea în main.

## V19 • rafinări exterioare • 19 decembrie 2026

Codex pe `codex/exterior-v19`, din 4f9e2a3 cu V18 și interfața integrată. În `src/v19/`, front.py închide aripa 76 și corectează grila 709/715 și traversa 1101. mirrors.py diferențiază 852/853 și 856/857. pillar.py reface 741 și elimină din 740 două fâșii străine. bumper.py profilează 152/153. [Surse și cote](V19.md), [inventar de surse](Surse.csv) și Geometrie_V19.csv generat.

Au trecut tests/current.py, verificările V17 și V18, check.py și check_blender.py din V19, exportul USDZ, tests/ui.py și tests/publish.py. Verificate șase randări Blender, izolări și compresia locală. 1.254 poziții, 2.781.833 triunghiuri. Rămân contacte locale la îmbinări, descrise în V19.md. Fără publicare.

## Interfață nouă a viewerului • 19 decembrie 2026

Claude • claude/viewer-interface-improvement-d73ada • de la e4637f8 (main după PR 6). Fără ID-uri rezervate. Geometria, releases, src/v17 și src/v18 nu se schimbă.

Interfața este acum un strat separat, în `tools/web/ui` (React 19, Base UI 1.10, Lucide, esbuild). `tools/ui.py` o pune peste atlas la publicare, deci o primește orice versiune nouă. Atlasele din releases și generated păstrează interfața veche; pentru o copie locală cu cea nouă rulați `python tools/ui.py`, care scrie în `build/`. Vechile panouri rămân ascunse în pagină, pentru că codul compilat le caută după ID. Legătura cu modelul este `tools/web/ui/viewer.js`, iar cele zece înlocuiri din codul compilat sunt în `PATCHES` din `tools/ui.py`. Dacă o versiune schimbă textul căutat, publicarea se oprește și cere reverificare.

Ce se schimbă la folosire: un singur panou cu lista, fișa piesei doar la selecție, o bară de instrumente jos și etichete pentru starea activă. Căutarea acoperă și componentele, codurile OEM și denumirile EPC. O piesă aleasă din listă este adusă în cadru; capota se ridică, caroseria devine transparentă sau piesa se izolează dacă altfel nu se vede. Escape dă înapoi un singur pas. Pe telefon, lista și fișa sunt panouri trase de jos.

Am corectat și o greșeală veche: „Apropie” și „Doar componenta” duceau camera la 4,5 cm de orice piesă. Scena nu se mai redesenează în repaus (de la circa 165 de treceri pe secundă la 0, pe RTX 4060), iar Fotorealist nu mai reconstruiește scena la selecție (sub 0,5 s în loc de 7–8 s). Imaginea păstrată în repaus diferă de una redesenată cu cel mult 1 din 255. index.html crește cu circa 0,5 MB, la 17,5 MB pentru V18.

Au trecut tests/ui.py, tests/publish.py, tests/current.py și src/v17/check.py. În browser, la 1440 × 900, 1024 × 768 și 375 × 812, am verificat căutarea, selecția, izolarea, secțiunea, luminile, catalogul EPC, galeria, exporturile PNG și GLB și gesturile, simulate. Am ales pe rând din listă toate cele 184 de ansambluri; 21 sunt izolate automat pentru că sunt acoperite de alte piese. După integrarea V18 în ramură am refăcut construcția, testele și selecția celor 186 de ansambluri pe V18. Nu am testat pe un telefon real.

## V18 • evacuare, podea spate, geamuri și exterior • 19 decembrie 2026

Claude • claude/refine-3d-model-exterior-2ab20e • de la e4637f8 (main după PR 6), bază V17. ID-uri rezervate: 12–16, 78, 79, 153, 203, 204, 298, 306, 314, 316, 318, 320, 323, 408, 416, 507–511, 698, 701, 704, 707, 741, 910, 956–958, 960, 961, 1013–1015, 1049, 1050, 1103, 1111–1114, 1141–1144, 1200–1203, 1236 și cele noi, 1409 și 1410.

Proprietarul a semnalat că toba atârnă prea jos și că bara spate pare greșită. Desenul cotat și planșa 49/285 confirmă problema tobei: era transversală și cobora la 108 mm de sol. Acum stă pe lung, la 233 mm. Bara are înălțimea potrivită. Golul de sub ea venea din podeaua 1114, refăcută cu locaș pentru roata de rezervă și raft pentru tobă. Am refăcut și chederele, montanții geamurilor fixe, grila stâlpului C, antena și conturul anvelopelor. Triunghiurile de tablă atribuite greșit geamurilor au revenit la uși, iar piesele interioare care ieșeau prin caroserie sunt retrase. Vezi [cotele, sursele și ce rămâne deschis](V18.md) și [indexul](Surse.csv).

Cod în src/v18. V18 are 1.254 de poziții și 2.714.038 de triunghiuri; 1.198 de poziții sunt identice cu V17. Au trecut următoarele:

* tests/current.py și tests/publish.py;
* src/v18/check.py: integritate, poziția tobei față de desen, jocuri, roata de rezervă, fața barei, anvelope, uși și piese ascunse;
* usd.py, cu 28 de grupuri de materiale refăcute și redeschise;
* studio.py și check_blender.py, în Blender 5.3.1. Cele 12 piese verificate nu au intersecții în afara îmbinărilor;
* tools/publish.py: index.html are 17,0 MB, cu abatere maximă de 0,032 mm;
* atlasul din site/ prin HTTP local, la 1280 × 800 și 375 × 812: selecția tobei și a montantului merge, fără erori în consolă.

Am inspectat scenele Cycles 67–74. Nu am verificat pe mașină și nici pe iPhone. Nu am publicat V18.

## Publicare automată din GitHub • 19 decembrie 2026

Claude • claude/publicare-automata • de la ea1e3db (main după PR 5). Fără ID-uri rezervate, geometria nu se schimbă. La cererea proprietarului, `main` de pe GitHub este sursa site-ului. `.github/workflows/publicare.yml` construiește și verifică atlasul la fiecare pull request. După integrarea în `main` trimite la Vercel doar `site/` și compară pagina online cu rezultatul. Ia din Git numai codul, atlasele HTML și inventarele. Pentru V18 și următoarele, păstrați convenția `src/vN/rebuild.py`, `src/vN/check.py` și `src/vN/generated/W201_VN.html`.

Am rulat local construcția și verificările din flux pe o copie parțială, luată doar din Git: `tools/publish.py`, `src/v17/check.py`, `tests/current.py` și `tests/publish.py` au trecut, iar `site/` este identic octet cu octet cu pagina online. Fluxul nu a rulat încă pe GitHub, sub Linux, iar publicarea cere secretul `VERCEL_TOKEN`.

Am regenerat local Blender și USDZ pentru V17, care nu intră în Git. `check_blender.py` a trecut în Blender 5.3.1, fără intersecții cu 157 de vecini. USDZ are 2.549.442 de triunghiuri, gabaritul V16 și toate materialele legate.

## Pagina web • model comprimat și imagini separate • 19 decembrie 2026

Claude • claude/vercel-hosting-setup-72f3e6 • de la acc3dee. Fără ID-uri rezervate. Geometria sursă, releases, Blender și USDZ nu se schimbă; optimizarea se aplică doar în `site/`.

`tools/publish.py` comprimă modelul cu gltfpack 1.3.0 (meshopt, normale pe 12 biți) prin `tools/web/optimize.mjs`. Decodorul era deja în vizualizator. Randările devin WebP (calitate 85) cu miniaturi în `site/galerie`, iar planșele EPC rămân PNG identice în `site/epc`. Se înlocuiesc trei expresii în codul vizualizatorului; dacă acesta se schimbă, scriptul se oprește și cere reverificare. Sunt necesare Node 20+ și Pillow 12.3.0.

index.html scade de la 75,6 la 16,2 MB, iar prima încărcare, cu gzip, de la 53,5 la 10,4 MB. Cele 298 de imagini separate au 10,1 MB. La fiecare publicare se compară cu originalul nodurile, extras, materialele, triunghiurile și toate vârfurile folosite. Pentru V17: 1.409 noduri, 1.252 de piese, 2.549.442 de triunghiuri, abatere maximă 0,032 mm la poziție și 0,058° la normale. Publicarea se oprește peste 0,05 mm sau 0,5°.

A trecut tests/publish.py, care verifică și respingerea unui model cu un vârf mutat cu 1 mm. În browser am comparat cu originalul șase vederi (față, lateral, spate, motor, interior, dedesubt): cel mult 0,053% dintre pixeli diferă cu peste 32 din 255. Au mers galeria, catalogul EPC și exportul GLB, cu toate triunghiurile. La pornire nu se descarcă nicio imagine din galerie sau catalog. Nu am măsurat viteza pe telefon și nu am testat pe iPhone.

Publicat pe 19 decembrie 2026, la cererea proprietarului: https://w201-atlas.vercel.app (proiectul w201-atlas). Pagina online este identică cu site/index.html, transferul inițial este de 10,3 MB, toate cele 298 de imagini răspund, iar celelalte fișiere din depozit nu sunt accesibile.

## Publicare pe Vercel • verificare pe Windows • 19 decembrie 2026

Claude • claude/vercel-hosting-setup-72f3e6 • de la ce1da9c (main după PR 4), cu claude/elegant-einstein-ww9z8z integrată. Fără ID-uri rezervate, geometria nu se schimbă. `tools/publish.py` afișează corect diacriticele în consola Windows și păstrează `site/.vercel` la republicare. Proiectul Vercel propus se numește `w201-atlas`.

Au trecut tests/publish.py, src/v17/check.py (1.252 de poziții, 2.549.442 de triunghiuri) și tests/current.py. Pe Windows, tests/current.py are nevoie de `PYTHONUTF8=1` dacă ieșirea e redirecționată. Am deschis `site/` prin HTTP local, la 1024 × 768 și 375 × 812: selecția unei aripi și catalogul EPC merg, fără erori în consolă. Atlasul nu conține VIN în clar, adrese de e-mail, căi locale sau metadate EXIF/GPS, iar numărul de înmatriculare din randări este textul „190 D 2.5”. Nu am testat pe iPhone.

## V17 • garnitura bară–aripă și rostul de sub far • 19 decembrie 2026

Claude • claude/pensive-rubin-dq60uh • de la 5bcbf0b (main după PR 3). ID-uri rezervate 146 și 147. Pornesc de la capturile proprietarului din atlas. Garnitura 146 ieșea ca o plăcuță Sacco în afara colțului. Acum e o bandă de cauciuc în rostul dintre bară și aripă, de la far până la pasaj. Fâșia 147 primește în spate un perete ascuns, coborât spre bară. De jos și din față nu se mai vede prin rosturi. Vezi [cotele](V17.md#ornament-sub-faruri-147-aripile-7677-garniturile-633649-și-colțul-1098).

Cod în src/v17/trim.py, rebuild.py, studio.py (materialul Cauciuc pentru 146, scenele 65 și 66), check.py și check_blender.py. Au trecut următoarele:

* tests/current.py;
* check.py. Garnitura 146 nu are intersecții;
* usd.py;
* studio.py și check_blender.py, cu bpy 5.3.1.

Am inspectat scenele Cycles 64–66. Am corectat cuta de lângă roată: ultima coloană stă înaintea buzei pasajului, iar racordul nu se mai pliază. Am corectat și încrețirea de sub colțul semnalizării: trecerea feței înclinate a fâșiei durează acum 17 cm, coloanele libere au un racord de 5 cm, iar normalele lor vin din geometrie. Cu aceste corecții, V17 are 2.549.442 de triunghiuri. Rămâne linia verticală a aripii V16, de la trecerea raft–piele. test_mobile.py numără acum 3 piese revizuite în grupul Bară față.

## V17 • pagină pentru Vercel • 19 decembrie 2026

Claude • claude/elegant-einstein-ww9z8z • de la 5bcbf0b (main după PR 3). Fără ID-uri rezervate, geometria nu se schimbă. `tools/publish.py` creează `site/` cu `index.html`, `vercel.json` și `robots.txt` pentru cea mai nouă versiune, adică cea mai mare N din `src/vN/rebuild.py` sau `releases/vN`. Cu `--versiune N` se alege alta. Atlasul vine din `releases/vN` dacă versiunea a fost livrată. Altfel vine din `src/vN/generated`, refăcut cu `rebuild.py` dacă lipsește sau dacă un `.py` din `src/vN` e mai nou. Versiunile nelivrate dintre ultima livrare și N se refac în ordine. Pentru V18 și următoarele, păstrați convenția `src/vN/rebuild.py` → `src/vN/generated/W201_VN.html` și titlul `W201 Atlas VN`. `site/` e ignorat de Git. Antetele cer `noindex` și nu trimit referrer. Scriptul refuză un atlas peste 100 MB, cu alt număr de versiune în titlu, fără modelul înglobat sau cu un VIN WDB201 în clar.

Au trecut următoarele:

* `src/v17/rebuild.py` și `check.py`, cu 1.252 de poziții și 2.547.878 de triunghiuri, la fel ca în PR 3;
* `tests/current.py`;
* `tests/publish.py`, cu cinci controale de publicare. Testul verifică și alegerea versiunii și lanțul V17 → V18 într-un depozit fals: refacerea are loc doar la schimbare și include tot ce urmează după versiunea schimbată;
* atlasul din `site/`, servit prin HTTP local și deschis în Chromium headless la 430 × 932, fără erori de pagină.

Pe 19 decembrie 2026, proprietarul a aprobat ca datele din atlas, inclusiv cele EPC, să fie publice pe pagina web. Aprobarea acoperă doar atlasul din `site/`. Depozitul rămâne privat, iar fotografiile personale rămân separate. Pagina nu e indexată implicit, iar `--indexare` permite apariția în motoarele de căutare. Nu am publicat nimic. Deploy-ul îl face proprietarul cu `vercel deploy site/ --prod`. Nu am rulat `test_mobile.py`, pentru că lipsește Playwright pentru Python. Nu am testat pe iPhone și nici pe Vercel.

## V17 • aripile prelungite sub semnalizare • 19 decembrie 2026

Claude • claude/pensive-rubin-dq60uh • de la fb635c4 (main după PR 2). ID-uri rezervate 147, 76, 77, 633 și 649, plus 1098, neschimbat față de PR 2. Proprietarul a precizat că pe mașina lui suprafața de sub semnalizare face parte din aripă, care e dintr-o bucată, fără margine spre roată. Fâșia 147 se oprește la rostul de sub îmbinarea far–semnalizare (|Z| 693,5 mm). Aripa 76/77 e prelungită din propria margine V16 până la rostul barei: e sudată pe pielea exterioară, are o rază de 2,5 mm jos și se racordează la buza pasajului. Garniturile farurilor 633/649 sunt tăiate la rost. Muchia de jos e dreaptă și la fel pentru fâșie și aripă. Vezi [cotele](V17.md#ornament-sub-faruri-147-aripile-7677-garniturile-633649-și-colțul-1098).

Cod în src/v17/trim.py, rebuild.py, usd.py (grupurile 15, 135 și 14), studio.py (unirea prelungirii cu aripa, garniturile farurilor), check.py și check_blender.py. Au trecut următoarele:

* tests/current.py;
* check.py, cu 1.252 de poziții și 2.547.878 de triunghiuri. Prefixul V16 al aripilor e identic, cu 11 vârfuri sudate pe fiecare parte. Prelungirea nu are traversări reale. Garniturile sunt tăiate și închise;
* usd.py;
* studio.py și check_blender.py, cu bpy 5.3.1. Cei 157 de vecini nu au intersecții;
* atlasul în Chrome la 430 × 932.

Am inspectat scena Cycles 64. Sub semnalizare rămâne linia verticală slabă a aripii V16, de la trecerea raft–piele. Nu s-a verificat pe iPhone.

## V17 • ornament sub faruri • 19 decembrie 2026

Claude • claude/pensive-rubin-dq60uh • de la 0e4d5d9 (main după integrarea codex/sacco). ID-uri rezervate 147 (Bară față, ornament superior sub faruri) și 1098 (Structură față, doar colțul din fața roților). Fanta de 21–23 mm dintre bara 150 și faruri, semnalizări și garniturile 633/649 este închisă. Fâșia în vopseaua 355 continuă la nivel cu aripa până la pasaj. Cutia de colț din 1098, în nuanța Sacco și cu căptușeala neagră vizibilă, a fost eliminată. Nu au fost modificate 146, 150, farurile sau aripile. Vezi [cotele](V17.md#ornament-sub-faruri--147-și-colțul-1098), [sursele](SURSE.md) și [indexul](Surse.csv). Valorile sunt estimate, fără măsurători pe mașină.

Cod în src/v17/trim.py, rebuild.py, usd.py (grupurile 15 și 135), studio.py (vopseaua 355 pentru 147, sloturile 1098, scena 64), check.py, check_blender.py și test_mobile.py. Au trecut următoarele:

* tests/current.py;
* check.py, cu 1.252 de poziții și 2.545.176 de triunghiuri. Fâșia este un corp închis și simetric, cu rost de cel mult 3,5 mm față de bară și fără intersecții cu 74 de vecini. Din 1098 lipsește doar colțul, restul triunghiurilor sunt cele din V16;
* usd.py, cu usd-core 26.x;
* studio.py și check_blender.py, cu modulul bpy 5.3.1, cu 157 de vecini fără intersecții și materialul Vopsea 355 pe 147.

Selecția în Chrome la 430 × 932 a fost verificată printr-o variantă Node a test_mobile.py, deoarece Playwright pentru Python nu era instalat. Am inspectat scena Cycles 64 și randări proprii, inclusiv interiorul pasajului. Rămân deschise ondularea ușoară a muchiei inferioare, corespondența EPC 88/030:29 și verificarea pe iPhone.

## V17 • racord bară spate • 19 decembrie 2026

Codex • codex/sacco • de la 2113ec0. ID 139 și 140, panouri de aripă spate cu retur rotunjit lângă pasaj. ID 150, bandă față retrasă pe ambele laturi. ID 152 și 153, finisaj Sacco și rost oblic spre roată. Au rămas intacte aripile, bordura 1110, peretele 1112 și prinderile V16. Vezi [cotele și fotografiile](V17.md), [sursele](SURSE.md) și [indexul](Surse.csv). Pantele, retragerile și culorile sunt estimări, fără măsurători fizice.

Cod în src/v17 la corner.py, panels.py, geometry.py, bumper.py, rebuild.py, usd.py și studio.py. Inventar actualizat în generated/Geometrie_V17.csv. Atlasul și pachetul USDZ au 1.252 de poziții în inventar și 2.542.504 triunghiuri. Testele V13–V16 și check.py au trecut. Am verificat proiecția rostului, simetria, retragerile, conturul superior și integritatea USDZ. În Chrome am verificat selecția ambelor bare și a panoului dreapta. În Blender, check_blender.py a confirmat materialele și lipsa intersecțiilor pentru cele opt panouri și cele două praguri cu 157 de vecini. Randările de detaliu sunt în scenele 56–63. Nu am verificat pe iPhone sau pe mașină.

## V17 • bară spate • 18 decembrie 2026

Codex • codex/sacco • continuare de la 7cd276f, ID 152 și 153. Am separat banda neagră de suprafețele în vopseaua 355 după planșa 88/075 și două galerii W201 facelift. Comparația din [V17](V17.md) nu justifică redimensionarea. Limitele de 388 și 530 mm sunt estimate. Cod în src/v17/bumper.py, rebuild.py, studio.py, usd.py și teste. Inventar actualizat în generated, referințe în SURSE.md și Surse.csv.

Au trecut tests/current.py, check.py și check_blender.py. Am verificat selecția barei în Chrome la 430 × 932 px, aria, gabaritele, materialele, scenele 56 și 57 și redeschiderea USDZ cu 2.541.124 triunghiuri. Dimensiunile exacte necesită măsurare fizică.

## V17 • panouri și praguri • 18 decembrie 2026

Codex • codex/sacco • continuare de la 5c48f0a, reconstrucție din V16. Am refăcut panourile 137–144 și am separat învelișurile exterioare 1407 dreapta și 1408 stânga. Sursele, cotele estimate și comenzile sunt în [V17](V17.md). Planșa 69/060 se aplică bandourilor. Pentru praguri am folosit geometria ușilor și a podelei V16. Nu am atribuit coduri EPC neverificate.

Am actualizat src/v17 (panels.py, geometry.py, atlas.py, rebuild.py, studio.py, usd.py și testele), docs/SURSE.md, docs/Surse.csv și inventarul Geometrie_V17.csv din src/v17/generated. HTML, Blender, USDZ și cinci randări rămân locale. Rezultatul are 1.252 poziții, 184 ansambluri și 2.540.916 triunghiuri.

Au trecut tests/current.py, check.py și check_blender.py. Am verificat rosturile în secțiuni, închiderea suprafețelor, contactul ornamentelor, simetria și păstrarea nodurilor V16. La redeschiderea scenei Blender nu au apărut intersecții între cele zece piese sau cu cei 157 de vecini testați. Am inspectat randările montajului, ușii, pragului și rosturilor. USDZ redeschis cu ambele praguri distincte, coordonate și materiale verificate, fără dependențe lipsă. Testul mobil verifică selecția separată în Chrome. Rămân de confirmat cotele pe mașină, clemele și varianta de ornament. Nu am simulat cursa ușilor și nu am testat pe iPhone.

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
