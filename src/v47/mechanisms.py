"""Lămpile, masca și vecinii lor. Întoarce {nod: descriere} pentru tot ce s-a schimbat."""
import around
import blinker
import headlight
import mask
import materials
import small
import stoplight
from shop import *

HEAD = {635: 'Sticla farului Bosch, bombată, cu striații verticale, prisme și inscripțiile turnate', 636: 'Garnitura dintre sticlă și carcasă',
        637: 'Carcasă gri-verzuie cu nervuri, mufă albă cu lamele, etichetă și locașurile reglajelor', 638: 'Reflectorul H4, bol trunchiat cu gulerul becului',
        639: 'Reflectorul proiectorului de ceață, cu inelul lui', 640: 'Bec H4 cu trei lamele, filamente și capac opac', 641: 'Bec H3 cu fir', 642: 'Bec de poziție cu dulie',
        643: 'Capac cu cutie înaltă, corp rotund, nervuri, garnitură și două arcuri de sârmă', 644: 'Membrana crem a reglajului pe înălțime și suportul ei',
        645: 'Trei rotițe zimțate de reglaj și șuruburile de prindere', 649: 'Profilul de cauciuc de sub sticlă, cu latura scurtă dinspre mască'}
SIDE = {646: 'Dispersor portocaliu în șapte trepte, cu prisme pe interior', 647: 'Garnitura dispersorului', 648: 'Carcasă, dulie cremă cu rotiță, braț de prindere, etichetă și bec'}
STOP = {1092: 'Garnituri groase deasupra și dedesubt, după curba dispersorului', 1093: 'Carcasă deschisă, cu ramă, bosaje și urechea de jos',
        1094: 'Cinci cupe aluminizate cu muchii vii; suport negru cu nervuri în zigzag, două zăvoare rotunde, lamelă zincată și mufă de șase poli', 1095: 'Cinci becuri cu soclu și știfturi',
        1096: 'Piulițe cu șaibă pe prezoanele carcasei'}


def mirrored(s):
    return flip(s) if isinstance(s, Manifold) else (s[0]*[1, 1, -1], s[1]*[1, 1, -1], s[2][:, ::-1])


def update(atlas):
    materials.add(atlas)
    text = {}

    def both(groups, about, shift):
        for i, g in groups.items():
            put(atlas, i, g)
            put(atlas, i-shift, {m: [mirrored(s) for s in items] for m, items in g.items()})
            text[i] = text[i-shift] = about[i]

    both(headlight.parts(), HEAD, 16)
    blinker.warp(atlas)
    text[76] = text[77] = 'Marginea de sus a locașului semnalizatorului coboară aproape drept, ca în fotografii'
    both(blinker.parts(), SIDE, 16)
    mask.update(atlas)
    text.update({709: 'Laturile se apropie în jos; listel subțire cu colțuri rotunjite', 710: 'Douăsprezece lamele, câte patru între baghete, cu nervuri la 23 mm',
                 711: 'Două baghete înguste, la treimile deschiderii', 712: 'Două baghete înguste, la treimile deschiderii', 713: 'Bagheta verticală îngustă', 716: 'Cleme mutate după ramă'})
    both(stoplight.parts(), STOP, 7)
    stoplight.looms(atlas)
    stoplight.tint(atlas)
    text[1091] = text[1084] = 'Aceeași formă, cu roșul din fotografii în toate cele trei câmpuri roșii'
    small.update(atlas)
    text.update({277: 'Fișe albe de șase poli, introduse de jos în lămpi', 275: 'Câte o ramură coboară la fișele lămpilor; fire scurte la lămpile de număr',
                 744: 'Corp transparent cu două buze și prisme, suporturi, lamele elastice și bec sofit', 745: 'Corp transparent cu două buze și prisme, suporturi, lamele elastice și bec sofit',
                 426: 'Disc ambutisat cu șurub central, clopot, suport plat și două borne', 874: 'Decupaje pentru lămpile de număr'})
    around.update(atlas)
    text.update({656: 'Partea din față turtită spre spate, în dreptul capacului farului', 1171: 'Montanții de lângă aripi, 16 mm mai în spate',
                 427: 'Fișă în mufa farului și legătură până la claxoane'})
    return text
