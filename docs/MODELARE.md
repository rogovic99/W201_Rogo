# Cum se modelează o piesă

## Identitate și cote

1. Caută piesa în docs/Surse.csv. Primul câmp este indexul nodului glTF. Identifică ansamblul și codurile EPC, apoi deschide planșele din references/epc/Planse. O poziție desenată în EPC nu garantează că toate variantele din tabel sunt montate.
2. Consultă mai întâi desenele cotate pentru varianta corectă. Folosește fotografii din mai multe unghiuri pentru contururi, nervuri și racorduri. Urmărește perspectiva și distorsiunea. Nu deduce adâncimea dintr-o singură fotografie. Notează separat cotele măsurate, cotele din catalog și estimările. Desenul 190 E 2.5 16 este o referință secundară.
3. Extrage nodul vechi și vecinii lui. Măsoară punctele de prindere, axele și suprafețele care trebuie să coincidă. Gabaritul din CSV este paralel cu axele mașinii. Lungimea unei piese înclinate poate fi mai mare decât proiecția pe X.
4. Pornește de la forma mare și secțiunile funcționale. Adaugă grosimi, decupaje, alezaje, teșituri, nervuri, apoi elementele de fixare. Păstrează piesele care pot fi izolate ca noduri distincte.

## Unități și orientare

În scripturile V11 și V12 coordonatele locale uzuale sunt în milimetri. X crește spre portbagaj, Y local pozitiv spre stânga mașinii, Z local pozitiv în sus. Funcția frame definește originea și înclinarea ansamblului V12. V10 are cadre locale diferite pentru fiecare subansamblu. Verifică matricea L înainte de a copia un profil între versiuni.

În glTF pozițiile sunt în metri, în ordinea longitudinală, verticală, transversală. În Blender, importul face conversia (x, y, z) din glTF în (x, −z, y). Transformările cu determinant negativ inversează ordinea vârfurilor fețelor. Nu aplica din nou aceeași oglindire. USDZ se centrează separat la export și se sprijină pe nivelul minim al selecției.

## Unde se află geometria

| Fișier | Operații și exemple |
| --- | --- |
| src/v10/geometry.py | disc modelează secțiuni de revoluție cu găuri scăzute boolean. helix generează spirele cu pas redus. suspension definește amortizoarele și burdufurile. |
| src/v11/geometry.py | shell face contururi extrudate. front și rear construiesc brațele, cupele și fuzetele. bush și pin definesc bucșele și axele. steering construiește bieletele. |
| src/v12/geometry.py | lat rotește un profil rază și cotă axială. pose orientează pe o axă. tube, hole și hull generează tuburi, volume de scădere și racordări. boot face pliuri. gear extrudează un contur cu torsiune. |
| src/common/export.py | Înlocuiește primitivele nodurilor din desc, grupează după material, elimină triunghiurile cu produs vectorial foarte mic și adaugă accesori în buffer. |
| src/v12/atlas.py | Actualizează dimensiunile, numărul de fețe, registrul, galeria, eticheta reviziei și CSV. |
| src/v12/blender.py | Asociază obiecte și materiale după nume. Atenție la trunchierea numelor UTF 8. Verifică unicitatea potrivirilor. |
| src/v12/usd.py | Păstrează materialele din USDZ de bază. Grupează geometriile după material. Selecția individuală a pieselor se face în HTML sau Blender. |

### Exemplu concret

Pentru discul față vezi nodurile 583 și 592, funcția disc din V10 și planșa 42/030. Profilul definește raza exterioară de 131 mm, pista de 11 mm, înălțimea totală de 44 mm și raza alezajului de 33,5 mm. Se rotește secțiunea, se scad găurile, apoi se adaugă elementele separate ale butucului și prinderilor. Verificarea grosimii izolează pista, fără a include decorul suprafeței. Pentru o piesă turnată asimetrică folosește secțiuni diferite și racorduri, fără a impune simetrie acolo unde reperul real diferă.

### Cum se creează o revizie nouă

Pentru V17 urmează src/v16 și [notele de reconstrucție](V16.md). Copiază structura src/v16 într-un director nou. Păstrează funcțiile necesare, elimină apelurile care generează piesele din V16 și pornește cu dicționarele D și desc goale. Fiecare nod refăcut are descrierea desc[id] și una sau mai multe geometrii adăugate prin put(id, material, solid). Un nod absent din desc rămâne neschimbat. Nu importa geometry.py ca simplă bibliotecă, deoarece conține cod executat la nivel de modul.

Actualizează versiunea de intrare și ieșire în loader, atlas, USD, Blender, test și tools/build.py. Înlocuiește listele de selecție și camerele V16. Nu copia automat valorile 66, 214 sau intervalele de noduri. Nu folosi fișiere pickle externe. Etapele rulează local, generează delta și finaldata și le consumă în aceeași reconstrucție.

### Verificare

Testează în poziție montată și cu piesa izolată din față, lateral, de sus și în perspectivă. Controlează gabaritul, jocurile, suprapunerile, orientarea fețelor, deschiderile și alinierea șuruburilor. La o piesă bilaterală verifică dacă simetria este justificată. Verifică separat scena Blender, atlasul și pachetul USDZ. Numărul de triunghiuri confirmă doar o parte din integritatea exportului.
