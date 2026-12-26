import { useEffect, useState } from 'react';
import { ChevronLeft, EyeOff, Focus, Link, Play, SquareDashed, SquareDashedMousePointer, X } from 'lucide-react';
import { Host } from './PartList.jsx';
import { norm } from './search.js';
import {
  canRun, choose, clear, copyPart, geo, hide, isolate, leaveSystem, openEPC, parts, run, showSystem, subgroup, systemName, useViewer, zoom,
} from './viewer.js';

const mm = v => v.toLocaleString('ro-RO', { maximumFractionDigits: 1 });

function Size({ row }) {
  if (!row) return null;
  const [l, w, h, about, version] = row;
  return (
    <section>
      <h3>Dimensiuni în model</h3>
      <p className="size">{mm(l)} × {mm(w)} × {mm(h)} mm</p>
      <p className="note">Lungime × lățime × înălțime, estimate. {about ? `${about}. Formă revizuită în V${version || 9}.` : 'Formă din V8.'}</p>
    </section>
  );
}

function Positions({ keys }) {
  return keys.map(key => {
    const [id, pos] = key.split(':'), row = subgroup[id]?.rows.find(r => r[0] === pos);
    return (
      <button key={key} className="item two" title="Deschide planșa la această poziție" onClick={() => openEPC(id, pos)}>
        <b>{row?.[1] || 'Fără cod'}</b><i>{id} poz. {pos}</i><span>{row?.[2]}</span>
      </button>
    );
  });
}

function Components({ p, sel }) {
  const [q, setQ] = useState('');
  useEffect(() => setQ(''), [p]);
  const list = p.subs.map((c, k) => [k, c]).filter(([, c]) => norm(c.name).includes(norm(q)));
  return (
    <section>
      <h3>Componente<span>{p.subs.length}</span></h3>
      {p.subs.length > 14 && (
        <input className="filter" type="search" value={q} onChange={e => setQ(e.target.value)}
          placeholder="Filtrează componentele" aria-label="Filtrează componentele" />
      )}
      {list.map(([k, c]) => <button key={k} className="item" onClick={() => choose(sel, k)}><b>{c.name}</b></button>)}
      {!list.length && <p className="note">Nicio componentă nu conține „{q}”.</p>}
    </section>
  );
}

function Catalog({ p }) {
  const system = subgroup[p.epc[0]]?.group;
  return (
    <section>
      <h3>Catalog EPC</h3>
      {p.epc.map(id => subgroup[id]).filter(Boolean).map(g => (
        <button key={g.id} className="item two" onClick={() => openEPC(g.id)}>
          <b>{g.title.slice(4)}</b><i>{g.id}</i><span>{g.rows.filter(r => !r[5]).length} poziții în planșă</span>
        </button>
      ))}
      {system && <button className="link" onClick={() => showSystem(system)}>Vezi tot sistemul: {systemName(system)}</button>}
      <p className="note">{p.epc.length
        ? 'Legătura dintre piesă și planșă e orientativă. Verifică poziția și echiparea înainte de comandă.'
        : 'Fără legătură directă în catalog.'}</p>
    </section>
  );
}

export function PartSheet() {
  const s = useViewer();
  if (s.sel < 0) return s.system && (
    <div className="sheet-in">
      <button className="icon close" aria-label="Închide sistemul" onClick={leaveSystem}><X /></button>
      <Host id="info" className="scroll system" />
    </div>
  );
  const p = parts()[s.sel], c = s.sub === undefined ? null : p.subs[s.sub], inner = c && p.subs.length > 1;
  const rows = geo[p.name] || [], done = !!s.isolated && (s.isolated === 'sub' || !inner);
  return (
    <div className="sheet-in">
      <header>
        {inner
          ? <button className="crumb" onClick={() => choose(s.sel)}><ChevronLeft />{p.name}</button>
          : <p className="crumb">{p.group}</p>}
        <h2>{inner ? c.name : p.name}</h2>
        <button className="icon close share" aria-label="Copiază linkul piesei" title="Copiază linkul piesei" onClick={copyPart}><Link /></button>
        <button className="icon close" aria-label="Închide fișa" onClick={clear}><X /></button>
        <div className="actions">
          <button onClick={() => isolate(!done)}>{done ? <SquareDashed /> : <SquareDashedMousePointer />}{done ? 'Arată restul' : 'Izolează'}</button>
          <button onClick={hide} title={inner ? `Ascunde tot ansamblul ${p.name}` : undefined}><EyeOff />Ascunde</button>
          <button onClick={zoom}><Focus />Apropie</button>
        </div>
      </header>
      <div className="scroll">
        {p.name === 'Motor OM602.911' && canRun() && !s.motor && (
          <section><button className="wide" onClick={() => run.start()}><Play />Vezi motorul în mișcare</button></section>
        )}
        {inner && (
          <section>
            <h3>Poziție în planșă</h3>
            {c.pos.length ? <Positions keys={c.pos} /> : <p className="note">{p.group === 'Motor și răcire'
              ? 'Grupele motor 01–22 nu sunt în catalogul EPC al mașinii.' : 'Fără poziție proprie în planșă.'}</p>}
          </section>
        )}
        {p.subs.length > 1 && !inner && <Components p={p} sel={s.sel} />}
        {!inner && <Catalog p={p} />}
        <Size row={rows[s.sub ?? (rows.length === 1 ? 0 : -1)]} />
      </div>
    </div>
  );
}
