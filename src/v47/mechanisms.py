"""Lămpile, masca și vecinii lor. Întoarce {nod: descriere} pentru tot ce s-a schimbat."""
import around
import blinker
import bootlid
import glass
import headlight
import mask
import materials
import small
import stoplight
import taillens
from shop import *

HEAD = {635: 'Sticla farului Bosch, bombată, cu striații verticale, prisme și inscripțiile turnate', 636: 'Garnitura dintre sticlă și carcasă',
        637: 'Carcasă gri-verzuie cu nervuri, mufă albă cu lamele, etichetă și locașurile reglajelor', 638: 'Reflectorul H4, bol trunchiat cu gulerul becului',
        639: 'Reflectorul proiectorului de ceață, cu inelul lui', 640: 'Bec H4 cu filamente și capac opac, inel crem, mufă cu lamele de cupru și firele ei colorate', 641: 'Bec H3 cu inel zimțat, arcuri, mufă albă și fire în teacă neagră', 642: 'Bec de poziție cu dulie',
        643: 'Capac gol pe dinăuntru, cu cutie înaltă, corp rotund, nervuri, garnitură și două arcuri de sârmă', 644: 'Membrana crem a reglajului pe înălțime, cu inscripția Bosch turnată, și suportul ei',
        645: 'Trei rotițe zimțate de reglaj și șuruburile de prindere', 649: 'Profilul de cauciuc de sub sticlă, cu latura scurtă dinspre mască'}
SIDE = {646: 'Dispersor portocaliu în șapte trepte, cu prisme pe interior', 647: 'Garnitura dispersorului', 648: 'Carcasă cu cupă, dulie cremă cu rotiță, braț de prindere, cordon de lipit, etichetă galbenă și bec'}
STOP = {1092: 'Garnituri groase deasupra și dedesubt, după curba dispersorului', 1093: 'Carcasă neagră cu interiorul aluminizat mat, ramă, deschidere pentru fișă și urechea de jos',
        1094: 'Cinci cupe aluminizate separate, cea din mijloc octogonală, cu prisme în colțul cupei mari; suport negru cu nervuri în zigzag, zăvoare, lamelă zincată și mufă numerotată', 1095: 'Cinci becuri cu soclu și știfturi',
        1096: 'Piulițe cu șaibă pe prezoanele carcasei'}


def mirrored(s):
    return flip(s) if isinstance(s, Manifold) else (s[0]*[1, 1, -1], s[1]*[1, 1, -1], s[2][:, ::-1])


def update(atlas):
    materials.add(atlas)
    text = {}

    def both(make, about, shift):
        """Construiește piesa din stânga și perechea ei oglindită; inscripțiile din dreapta rămân citibile."""
        for hand, by in ((1, 0), (-1, shift)):
            glass.HAND[0] = hand
            for i, g in make().items():
                put(atlas, i-by, g if hand > 0 else {m: [mirrored(q) for q in items] for m, items in g.items()})
                text[i-by] = about[i]
        glass.HAND[0] = 1

    both(headlight.parts, HEAD, 16)
    blinker.warp(atlas)
    text[76] = text[77] = 'Marginea de sus a locașului semnalizatorului coboară aproape drept, ca în fotografii'
    both(blinker.parts, SIDE, 16)
    mask.update(atlas)
    text.update({709: 'Laturile se apropie în jos; listel subțire cu colțuri rotunjite', 710: 'Douăsprezece lamele, câte patru între baghete, cu nervuri la 23 mm',
                 711: 'Două baghete înguste, la treimile deschiderii', 712: 'Două baghete înguste, la treimile deschiderii', 713: 'Bagheta verticală îngustă', 716: 'Cleme mutate după ramă'})
    both(stoplight.parts, STOP, 7)
    stoplight.looms(atlas)
    taillens.update(atlas)
    text[1091] = text[1084] = 'Strat neted cu trei trepte, prisme pe interior în fiecare câmp, capăt lis lângă aripă și inscripțiile din fotografii'
    small.update(atlas)
    text.update({277: 'Fișe albe de șase poli, introduse de jos în lămpi', 275: 'Câte o ramură coboară la fișele lămpilor; fire scurte la lămpile de număr',
                 744: 'Corp transparent cu două buze și prisme, suporturi, lamele elastice și bec sofit', 745: 'Corp transparent cu două buze și prisme, suporturi, lamele elastice și bec sofit',
                 426: 'Disc ambutisat cu șurub central, clopot, suport plat și două borne', 874: 'Decupaje pentru lămpile de număr; cusătura cu capota fără treaptă de lumină'})
    around.update(atlas)
    text.update({656: 'Tub gofrat rotund, care coboară prin golul dintre capacul farului și pompa servo', 1171: 'Montanții de lângă aripi, 16 mm mai în spate',
                 427: 'Fișă în mufa farului și legătură până la claxoane; traseul din dreapta ocolește pasajul roții și furtunele spălătorului'})
    bootlid.update(atlas)
    text.update({324: 'Marginea din spate a ramei interioare stă sub tabla exterioară', 78: 'Forma veche; lumina trece continuu peste cusătura cu panoul din spate', 79: 'Forma veche; lumina trece continuu peste cusătura cu panoul din spate'})
    return text
