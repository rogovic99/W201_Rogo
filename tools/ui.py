"""Pune interfața din tools/web/ui peste un atlas deja construit.

Atlasul are trei straturi: datele (window.W201), codul 3D compilat și interfața.
Versiunile din src/vN modifică primele două prin înlocuiri de text. Aici se schimbă
doar al treilea, la publicare, deci src/vN și releases/vN rămân neatinse.

Codul compilat caută elemente după ID, așa că vechile panouri rămân în pagină, în
containerul ascuns #vechi. Interfața nouă vorbește cu modelul prin window.__w201.

    python tools/ui.py                    # cea mai nouă versiune → build/W201_VN.html
    python tools/ui.py cale/W201_V17.html # alt atlas
"""
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WEB = Path(__file__).resolve().parent / 'web'
MARK = '<script>window.W201='
CAR = '<canvas id="car"></canvas>'
OVERLAY = '<div id="hover" hidden></div>', '<div id="ptstat" hidden></div>'


def swap(text, old, new, count=1):
    """Înlocuiește exact `count` apariții; altfel vizualizatorul s-a schimbat și trebuie reverificat."""
    assert text.count(old) == count, f'vizualizator schimbat: {text.count(old)} × {old!r}, așteptat {count}'
    return text.replace(old, new)


# Stările pe care codul compilat nu le expune. Numele scurte sunt cele din codul compilat:
# Ss ansamblu izolat, In componentă izolată, lt și Pi selecția, zr transparență, Wo dezasamblare,
# Gp ansambluri ascunse, qo grupe vizibile, di și Hr sistemul EPC, Ms și bs capota (țintă, acum).
BRIDGE = '''ui:{changed(){},dblclick(){},posed(){},veil(){},stir(){ae.dirty=2;Fa()},
get solo(){return Ss},set solo(v){Ss=!!v&&lt>=0;if(Ss)In=!1;vn()},
hidden:Gp,groups:qo,refresh:vn,
get xray(){return zr},set xray(v){zr=!!v;vn()},
get explode(){return Wo},set explode(v){Wo=v;vn()},
get system(){return Hr},leaveSystem(){di=null;Hr=null;mn.clear();Wi.clear();Ua();vn();Px()},
paint:Bp,defaultPaint:Sx,frame:zp,home:kp,resize:Hp,moved(){ae.camDirty=!0;rr()},pick:wx,
get hoodOpen(){return Ms>0},get hoodAngle(){return bs},set hoodAngle(v){bs=v;Ce.forEach(jo);Ru.updateMatrixWorld(!0)},
box(i,k){const n=Ce[i],s=k===void 0?null:n.subs[k],b=new rt;Ru.updateMatrixWorld(!0);
(s&&!s.whole?s.obj:n.obj).traverse(m=>{m.isMesh&&b.expandByObject(m,!0)});return b}},'''

PATCHES = [
    ('window.__w201={parts:Ce,', 'window.__w201={' + BRIDGE + 'parts:Ce,'),
    # motorul în mișcare: piesele se așază după fiecare revenire la locul de repaus, iar carcasele se ascund la urmă
    ('function jo(n){n.obj.position.copy', 'function jo(n){w201rest(n);window.__w201&&__w201.ui.posed(n)}function w201rest(n){n.obj.position.copy'),
    ('}),NA(),Ax(),', '}),NA(),window.__w201&&__w201.ui.veil(),Ax(),'),
    # interfața află când se schimbă starea; Fotorealist reface scena doar dacă s-a schimbat forma ei
    ('ae.dirty=2,rr()}var fx=',
     'ae.dirty=Math.max(ae.dirty,w201form()),rr(),window.__w201&&__w201.ui.changed()}'
     'function w201form(){const k=[Wo,bs,In&&lt+":"+Pi,Ce.map(n=>+n.obj.visible).join("")].join();'
     'return k===w201form.k?1:(w201form.k=k,2)}'
     # imaginea stă pe loc după ce s-au adunat cadrele de netezire
     'function w201busy(n){return Up!==w201busy.u?(w201busy.u=Up,w201busy.f=0,!0):++w201busy.f<48||n-Up<600}var fx='),
    ('else ae.shown=!1,Op();iA()', 'else{const q=ae.shown;ae.shown=!1;(q||w201busy(n))&&Op()}iA()'),
    ('Fa=()=>{Lt.shadowMap.needsUpdate=!0}', 'Fa=()=>{Lt.shadowMap.needsUpdate=!0;Up=performance.now()}'),
    ('ci.phase=n;', 'ci.phase=n;rr();'),
    # componenta aleasă rămâne evidențiată într-un ansamblu izolat
    ('c.emissiveIntensity=In||Ss?0:h?', 'c.emissiveIntensity=In||Ss&&!(h&&n.subs.length>1)?0:h?'),
    # la apropiere, direcția se calculează înainte ca poziția camerei să fie suprascrisă
    ('zt.target.copy(i),wt.position.copy(i).addScaledVector((e?new R(...e):wt.position.clone().sub(i)).normalize(),s)',
     'e=(e?new R(...e):wt.position.clone().sub(i)).normalize(),zt.target.copy(i),wt.position.copy(i).addScaledVector(e,s)'),
    # umbra acoperă și ce intră în cadru la un câmp vizual mai larg decât cele 32° inițiale
    ('Math.max(.7,wt.position.distanceTo(zt.target)*.38)',
     'Math.max(.7,wt.position.distanceTo(zt.target)*.38)*Math.max(1,Math.tan(wt.fov*Math.PI/360)/Math.tan(Math.PI*32/360))'),
    # Fotorealist: sticla colorează lumina cât acoperă în modul normal. Culoarea întreagă, la fiecare
    # trecere printr-o suprafață, înnegrea farurile ca o folie
    ('i.color.r+i.color.g+i.color.b<.3&&i.color.copy(J1))',
     '(i.color.r+i.color.g+i.color.b<.3?i.color.copy(J1):w201tint(i.color,e[e.length-1][2])))'),
    ('function Q1(n){', 'function w201tint(c,o){c.setRGB(1-o*(1-c.r),1-o*(1-c.g),1-o*(1-c.b))}function Q1(n){'),
    # Escape și dublu clic sunt tratate de interfața nouă
    ('addEventListener("keydown",n=>{n.key==="Escape"&&!$("epc").open&&$("reset").click()});', ''),
    ('en.addEventListener("dblclick",Cx)', 'en.addEventListener("dblclick",()=>__w201.ui.dblclick())'),
    ('$("loading").remove(),Px()', '$("loading").remove(),Px(),setTimeout(()=>dispatchEvent(new Event("w201:gata")))'),
]


def install():
    """Instalează pachetele din tools/web dacă lipsesc sau dacă lista lor s-a schimbat."""
    npm = shutil.which('npm')
    assert shutil.which('node') and npm, 'lipsește Node.js 20+ (https://nodejs.org), necesar pentru interfață și compresie'
    lock, done = WEB / 'package-lock.json', WEB / 'node_modules/.package-lock.json'
    wanted = {k: v['version'] for k, v in json.loads(lock.read_text(encoding='utf8'))['packages'].items()
              if k and not v.get('optional')}
    have = {k: v.get('version') for k, v in json.loads(done.read_text(encoding='utf8'))['packages'].items()} if done.is_file() else {}
    if any(have.get(k) != v for k, v in wanted.items()):
        subprocess.run([npm, 'ci', '--ignore-scripts', '--no-audit', '--no-fund'], cwd=WEB, check=True)


def build():
    """Întoarce (css, js), împachetate de esbuild."""
    install()
    done = subprocess.run([shutil.which('node'), str(WEB / 'ui/build.mjs')], check=True, stdout=subprocess.PIPE, encoding='utf8')
    out = json.loads(done.stdout)
    assert '</script' not in out['js'].lower() and '</style' not in out['css'].lower()
    return out['css'], out['js']


def dress(head, tail, css, js):
    """Înlocuiește stilul și structura din `head` și leagă interfața de codul din `tail`."""
    top, rest = head.split('<style>', 1)
    body = rest.split('</head><body>', 1)[1]
    dialogs = []
    for name in ('epc', 'gallery'):
        found = re.findall(rf'<dialog id="{name}">.*?</dialog>', body, re.S)
        assert len(found) == 1, f'vizualizator schimbat: {len(found)} dialoguri {name}'
        dialogs += found
        body = body.replace(found[0], '')
    # fără autofocus pe căutare, ca telefonul să nu deschidă tastatura peste planșă
    dialogs[0] = swap(dialogs[0], '<button id="exit">', '<button id="exit" autofocus>')
    loading = re.findall(r'<div id="loading">.*?</div>', body)
    assert len(loading) == 1, 'vizualizator schimbat: lipsește mesajul de încărcare'
    for part in (CAR, *OVERLAY, loading[0]):
        body = swap(body, part, '')
    shell = (f'<main>{CAR}{loading[0]}{"".join(OVERLAY)}</main><div id="ui"></div>{"".join(dialogs)}'
             f'<div id="vechi" hidden>{body.strip()}</div>')
    for old, new in PATCHES:
        tail = swap(tail, old, new)
    end = tail.rindex('</body>')
    tail = f'{tail[:end]}<script>{js}</script>\n{tail[end:]}'
    top = swap(top, 'content="width=device-width,initial-scale=1"', 'content="width=device-width,initial-scale=1,viewport-fit=cover"')
    return f'{top}<style>{css}</style></head><body>{shell}\n', tail


def main():
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import publish
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else publish.atlas(publish.versions()[-1])
    head, body = path.read_text(encoding='utf8').split(MARK, 1)
    end = json.JSONDecoder().raw_decode(body)[1]
    head, tail = dress(head, body[end:], *build())
    target = ROOT / 'build' / path.name
    target.parent.mkdir(exist_ok=True)
    target.write_text(head + MARK + body[:end] + tail, encoding='utf8', newline='')
    print(target.relative_to(ROOT))


if __name__ == '__main__':
    main()
