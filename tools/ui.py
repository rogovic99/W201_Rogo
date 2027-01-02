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
BRIDGE = '''rest:w201more,ui:{changed(){},dblclick(){},posed(){},veil(){},stir(){ae.dirty=2;Fa()},
get solo(){return Ss},set solo(v){Ss=!!v&&lt>=0;if(Ss)In=!1;vn()},
hidden:Gp,groups:qo,refresh:vn,
get xray(){return zr},set xray(v){zr=!!v;vn()},
get explode(){return Wo},set explode(v){Wo=v;vn()},
get system(){return Hr},leaveSystem(){di=null;Hr=null;mn.clear();Wi.clear();Ua();vn();Px()},
paint:Bp,defaultPaint:Sx,frame:zp,home:kp,resize:Hp,moved(){ae.camDirty=!0;rr()},pick:wx,
get hoodOpen(){return Ms>0},get hoodAngle(){return bs},set hoodAngle(v){bs=v;Ce.forEach(jo);Ru.updateMatrixWorld(!0)},
box(i,k){const n=Ce[i],s=k===void 0?null:n.subs[k],b=new rt;Ru.updateMatrixWorld(!0);
(s&&!s.whole?s.obj:n.obj).traverse(m=>{m.isMesh&&b.expandByObject(m,!0)});return b}},'''

# Mesajul de după 60 s fără niciun progres; vechiul cronometru anunța o eroare și când descărcarea încă mergea.
TIMER = ("setTimeout(function(){var l=document.getElementById('loading');if(l&&!l.classList.contains('err'))"
         "window.__w201fail('timp de încărcare depășit (60 s)')},60000);")
STEP = ("window.__w201step=function(){clearTimeout(window.__w201t);window.__w201t=setTimeout(function(){"
        "var l=document.getElementById('loading');if(l&&!l.classList.contains('err'))"
        "l.textContent='Durează mai mult decât de obicei. Dacă nu se schimbă nimic, reîncarcă pagina.'},60000)};window.__w201step();")

# Normalele și coordonatele de textură rămân în forma compactă din fișier; placa grafică le citește la fel.
# Fotorealist și exportul GLB au nevoie de numere cu virgulă pe 32 de biți, deci se convertesc abia acolo.
FLOAT = '''function w201float(root){const seen=new Set;root.traverse(m=>{if(!m.isMesh||seen.has(m.geometry))return;const g=m.geometry;seen.add(g);
for(const k of["normal","uv","uv1"]){const a=g.attributes[k];if(!a||a.array instanceof Float32Array&&!a.normalized)continue;
const c=a.itemSize,h=new Float32Array(a.count*c);for(let i=0;i<a.count;i++)for(let j=0;j<c;j++)h[i*c+j]=a.getComponent(i,j);g.setAttribute(k,new Ne(h,c))}});return root}'''

# Înainte de prima imagine: materialele se compilează în fundal, apoi piesele ajung pe rând pe placa grafică,
# cu pauze între ele și fără să se deseneze pixeli. Altfel totul se face într-un singur cadru, iar pagina îngheață câteva secunde.
WARM = '''async function w201warm(){const T=Cn==="high"?nr.renderTarget1:null,wait=()=>new Promise(f=>setTimeout(f)),list=[];
const on=f=>{Lt.setRenderTarget(T);try{return f()}finally{Lt.setRenderTarget(null)}};
try{await X1;G1("Se pregătesc materialele…");await wait();
await Promise.race([on(()=>Lt.compileAsync(Ru,wt,Ht)),new Promise(f=>setTimeout(f,20000))]);
Ru.traverse(m=>{m.isMesh&&m.visible&&list.push([m,m.frustumCulled])});for(const[m]of list)m.visible=!1;
T?(T.scissor.set(0,0,1,1),T.scissorTest=!0):(Lt.setScissor(0,0,1,1),Lt.setScissorTest(!0));
for(let i=0;i<list.length;){const from=i;let n=0;for(;i<list.length&&n<2e5&&i-from<150;i++){const m=list[i][0];m.visible=!0;m.frustumCulled=!1;n+=m.geometry.attributes.position.count}
Lt.shadowMap.needsUpdate=!from;on(()=>Lt.render(Ht,wt));for(let k=from;k<i;k++)list[k][0].visible=!1;
G1("Se pregătește imaginea… "+Math.round(i/list.length*100)+"%");await wait()}}
catch(e){console.warn("pregătirea imaginii:",e)}
T?(T.scissor.set(0,0,T.width,T.height),T.scissorTest=!1):(Lt.setScissorTest(!1),Lt.setScissor(0,0,en.clientWidth,en.clientHeight));for(const[m,c]of list){m.visible=!0;m.frustumCulled=c}Fa();rr();Op();await wait();w201warm.done=!0}'''

# Etapele următoare ale modelului (tools/web/etape.mjs). Prima are toate piesele, dar cele ascunse au în loc de formă
# trei triunghiuri nedesenate, care le dau gabaritul. Aici formele vin în fundal și le iau locul, câteva pe rând.
# `all` se împlinește când modelul este întreg; `left` spune câte forme lipsesc, iar `failed` că descărcarea s-a oprit.
REST = '''function w201base(e){const at=new Map,wait=e.parser.json.asset.extras?.asteapta||[];
e.parser.associations.forEach((v,o)=>{o.isMesh&&at.set(v.meshes+":"+(v.primitives||0),o)});
w201more.at=at;w201more.left=wait.length;w201more.all=new Promise(f=>{w201more.done=f});
for(const k of wait){const m=at.get(k.join(":"));m.userData.wait=!0;m.geometry.setDrawRange(0,0)}wait.length||w201more.done()}
async function w201more(){const files=window.__w201files||[],size=files.slice(1).reduce((s,f)=>s+f[1],0),wait=()=>new Promise(f=>setTimeout(f,16));
const tell=n=>{const p=Math.floor(n/size*100);p!==w201more.part&&(w201more.part=p,__w201.ui.changed())};w201more.failed=!1;w201more.part=-1;
try{let had=0;for(let k=1;k<files.length;k++){const[,bytes]=files[k];if(!files[k].put){tell(had);const b=await window.__w201get(files[k],n=>tell(had+n));
const raw=await new Response(b.stream().pipeThrough(new DecompressionStream("deflate"))).arrayBuffer(),e=await new Promise((f,r)=>hA.parse(raw,"",f,r)),from=new Map;
e.parser.associations.forEach((v,o)=>{o.isMesh&&from.set(v.meshes+":"+(v.primitives||0),o)});let n=0;
for(const[a,b,c,d]of e.parser.json.asset.extras.locuri){const g=from.get(a+":"+b).geometry,m=w201more.at.get(c+":"+d),q=g.attributes.color;
if(q&&!(q.array instanceof Float32Array&&q.itemSize===4)){const h=new Float32Array(q.count*4);for(let i=0;i<q.count;i++)for(let j=0;j<4;j++)h[i*4+j]=j<q.itemSize?q.getComponent(i,j):1;g.setAttribute("color",new Ne(h,4))}
const old=m.geometry;m.geometry=g;old.dispose();delete m.userData.wait;w201more.left--;n+=g.attributes.position.count;
if(n>4e5){n=0;w201more.draw=!0;await wait()}}files[k].put=!0;w201more.draw=!0}had+=bytes}
w201more.at=null;ae.dirty=2;Fa();rr();w201more.done();__w201.ui.changed()}
catch(e){console.warn("restul modelului:",e);w201more.failed=!0;__w201.ui.changed()}}'''

# Planul apropiat al camerei era mereu la 6 mm. De la 18 m, cât stă camera pe telefon, adâncimea se rotunjea la
# circa 3,4 mm, iar plăcile lipite pe dosul ușilor apăreau ca pete negre prin tablă. Acum planul se depărtează
# odată cu camera, până la 30 cm; rotunjirea rămâne sub 0,1 mm. Lângă mașină și înăuntru rămâne la 6 mm.
NEAR = '''function w201near(){const d=zo.isEmpty()?0:zo.distanceToPoint(wt.position),n=Math.min(.3,Math.max(.006,d*.05));
if(Math.abs(n-wt.near)>wt.near*.1||n===.006&&wt.near!==n){wt.near=n;wt.updateProjectionMatrix()}}'''

PATCHES = [
    # încărcarea: modelul vine din fișierul separat, dacă pagina are unul (tools/web/incarcare.js)
    ('G1("Se decodeaz', 'window.__w201model||G1("Se decodeaz'),
    ('function fA(){return Rt.glbz?',
     FLOAT + WARM + REST + 'function fA(){const f=window.__w201model;if(f)return delete window.__w201model,f.then(b=>{'
     '$("loading").classList.remove("progres");G1("Se decodează modelul…");'
     'return new Response(b.stream().pipeThrough(new DecompressionStream("deflate"))).arrayBuffer()});return Rt.glbz?'),
    ('e&&(e.textContent=n)}', 'e&&(e.textContent=n,window.__w201step())}'),
    ('e=>{let t=e.scene,i=new Set;', 'e=>{w201base(e);let t=e.scene,i=new Set;'),
    ('for(let o of["normal","color","uv","uv1"])', 'for(let o of["color"])'),
    ('async function eA(){let n=$1(),e=ae.dirty>=2;', 'async function eA(){let n=$1(),e=ae.dirty>=2;e&&w201float(Ru);'),
    ('let t=BA(n),i=await', 'await w201more.all;let t=w201float(BA(n)),i=await'),
    ('Du(!1),yx()', 'w201near(),Du(!1),yx()'),
    ('function Op(){', NEAR + 'function Op(){'),
    ('function Go(){return ae.on&&', 'function Go(){return ae.on&&!w201more.left&&'),
    ('zt.update(),tA()})()', 'zt.update(),w201warm.done&&tA()})()'),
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
    ('else ae.shown=!1,Op();iA()', 'else{const q=ae.shown;ae.shown=!1;(q||w201busy(n)||w201more.draw)&&(w201more.draw=!1,Op())}iA()'),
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
    ('$("loading").remove(),Px()', 'w201warm().then(()=>{$("loading").remove();Px();setTimeout(()=>{dispatchEvent(new Event("w201:gata"));w201more()})})'),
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
    top = swap(top, TIMER, STEP)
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
