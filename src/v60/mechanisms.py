"""Piesele V60. Întoarce {nod: descriere} pentru tot ce s-a schimbat față de V59."""
from copy import deepcopy

from apply import apply
from noduri import ID, NEW

EST = '; cotele sunt estimate din fotografii'
PLAN = '; fără fotografie, forma și locul sunt estimate după planșă'
DOOR = 'Trece acum prin burduful dintre stâlp și ușă'+EST
FOIL = 'Folie întinsă pe tabla interioară, în spatele tapițeriei, cu ferestre pentru prinderile mânerului'+PLAN

TEXT = {
    ID['corp']: 'Corp turnat, cu trei racorduri, ureche de prindere și codul 601 070 01 26 în relief, după o piesă de pe un 190 D. Locul exact pe bloc este estimat'+EST,
    ID['capac']: 'Capac cu cot verde, ținut de o siguranță de sârmă, cu inel O'+EST,
    ID['surub']: 'Prinde urechea corpului pe bloc'+EST,
    ID['furtunuri']: 'De la filtru prin termostat și schimbător până la pompa de alimentare; traseul este estimat',
    ID['schimbator']: 'Vas prin care apa caldă de la calorifer încălzește motorina; nu am găsit fotografie sau planșă, forma este presupusă',
    ID['garn_far']: 'Garnitură în trepte, cu trei nituri de plastic și numărul 201 880 01 97; bulbul este desenat turtit, cu capota închisă'+EST,
    ID['garn_aripi']: 'Bandă de cauciuc pe marginea aripii, 485 mm la stânga și 460 mm la dreapta'+EST,
    ID['tampoane']: 'Câte un tampon de cauciuc pe fiecare aripă, lângă balama'+PLAN,
    ID['prinderi_panou']: 'Tampon de spumă și șurub în urechea panoului'+EST,
    ID['garn_pasaj']: 'Bandă de cauciuc nituită pe marginea pasajului, spre far'+PLAN,
    **{ID[k]: FOIL for k in ('folie_fs', 'folie_fd', 'folie_ss', 'folie_sd')},
    ID['amortizoare']: 'Câte o placă lipită pe dosul feței din afară'+PLAN,
    ID['burduf_fata']: 'Burduf oval cu patru cute și câte un inel la fiecare capăt; mai mic decât cel real și așezat sub opritorul ușii, fiindcă în model balamalele sunt mai apropiate'+EST,
    ID['burduf_spate']: 'Burduf rotund cu șapte cute, între stâlpul B și ușa din spate'+PLAN,
    ID['cablu_luneta']: 'De la mănunchiul de pe podea, pe stâlpul din stânga, până la geam; porțiunea din față merge în mănunchiul lămpilor spate. Traseul este estimat',
    ID['conector_luneta']: 'Conector, suport de tablă, șurub și șaibă, sub colțul lunetei'+PLAN,
    ID['orn_st']: 'Lamă gri închis între parbriz și grilă, cu picior și talpă dedesubt; înlocuiește rampa inventată de până acum'+EST,
    ID['orn_dr']: 'Perechea din dreapta'+EST,
    ID['snur']: 'Șnur pe marginea geamului și câte o bandă sub fiecare jumătate a ornamentului'+PLAN,
    ID['cleme_orn']: 'Șase cleme îndoite, fiecare cu nitul ei'+PLAN,
    ID['opritoare']: 'Două opritoare pe traversa de sub parbriz și două colțare sub rama plafonului'+PLAN,
    ID['capace_sina']: 'Capac granulat peste capătul din spate al șinei; inscripția de pe dos nu este desenată'+EST,
    ID['supapa_rezerva']: 'Aceeași supapă cu căpăcel ca la roțile de pe mașină',
    ID['cheie']: 'Cap negru cu gaură ovală și desen împletit, lamă cu canal frezat; este băgată în contact'+EST,
    ID['cutie_becuri']: 'Cutie cu balama și șapte becuri; locul în torpedou este ales de noi'+PLAN,
    ID['cutie_sigurante']: 'Cutie cu sertar și patru siguranțe; locul în torpedou este ales de noi'+PLAN,
    147: 'Panou întreg, cu ureche, treaptă și cârlige, în locul fâșiei simple'+EST,
    468: 'Se oprește acum la termostatul de motorină; traseul este estimat',
    670: 'Trece prin schimbătorul de motorină; traseul este estimat',
    **{i: DOOR for i in (751, 757, 763, 769)},
    914: 'Rampa inventată de sub geam a fost scoasă; în locul ei sunt piesele ornamentului inferior',
    1424: 'Inelele mici de la ușile din față au fost înlocuite de burdufuri',
}


def update(atlas):
    before = {i: deepcopy(atlas.parts(i)) for i, n in enumerate(atlas.g['nodes']) if 'mesh' in n}
    apply(atlas)
    changed = {i for i, p in before.items() if atlas.parts(i) != p}
    assert changed == set(TEXT) and set(NEW) <= changed, changed ^ set(TEXT)
    return TEXT
