import { useState } from 'react';
import { Popover } from '@base-ui/react/popover';
import { Slider } from '@base-ui/react/slider';
import { Switch } from '@base-ui/react/switch';
import { Toggle } from '@base-ui/react/toggle';
import { ToggleGroup } from '@base-ui/react/toggle-group';
import {
  BookOpen, Camera, Car, Download, Ellipsis, FlipHorizontal2, History, Images, Info, Link, List, Pause, Play, RotateCcw, SlidersHorizontal,
  SquareSplitHorizontal, Volume2, VolumeX, X,
} from 'lucide-react';
import {
  ANGLES, FOV, LIGHTS, PLACES, angle, canHear, canPhoto, canRun, catalog, copyView, detail, details, openEPC, openRenders, parts, renders, reset, run, saveGLB,
  savePNG, set, useViewer, vehicle,
} from './viewer.js';
import { IDLE, TOP } from './revs.js';

function Menu({ id, icon: Icon, label, menu, setMenu, children }) {
  return (
    <Popover.Root open={menu === id} onOpenChange={o => setMenu(o ? id : null)}>
      <Popover.Trigger className="tool"><Icon /><span>{label}</span></Popover.Trigger>
      <Popover.Portal>
        <Popover.Positioner className="layer" side="top" sideOffset={10} collisionPadding={8}>
          <Popover.Popup className="pop menu" aria-label={label}>{children}</Popover.Popup>
        </Popover.Positioner>
      </Popover.Portal>
    </Popover.Root>
  );
}

const Row = ({ label, note, ...rest }) => (
  <label className="row">
    <span>{label}{note && <small>{note}</small>}</span>
    <Switch.Root className="switch" {...rest}><Switch.Thumb className="thumb" /></Switch.Root>
  </label>
);

function Range({ label, value, text, onChange, min = 0, max = 100, step = 1 }) {
  return (
    <Slider.Root className="range" value={value} min={min} max={max} step={step} onValueChange={onChange}>
      <div className="range-top"><span>{label}</span><output>{text}</output></div>
      <Slider.Control className="range-hit">
        <Slider.Track className="track"><Slider.Indicator className="fill" /><Slider.Thumb className="knob" aria-label={label} /></Slider.Track>
      </Slider.Control>
    </Slider.Root>
  );
}

const Pick = ({ label, value, options, onChange, className = '' }) => (
  <ToggleGroup className={'pick ' + className} aria-label={label} value={[String(value)]} onValueChange={v => v.length && onChange(v[0])}>
    {options.map(([v, t]) => <Toggle key={v} value={String(v)}>{t}</Toggle>)}
  </ToggleGroup>
);

function Views({ s, close }) {
  const p = parts()[s.sel], name = s.isolated && (s.isolated === 'sub' ? p.subs[s.sub].name : p.name);
  const then = f => () => { close(); f(); };
  return <>
    <Range label="Câmp vizual (FOV)" value={s.fov} text={s.fov + '°'} min={FOV.min} max={FOV.max} onChange={set.fov} />
    <h3>{name ? `Unghi: ${name}` : 'Unghi'}</h3>
    <div className="grid">{ANGLES.map(([t, d]) => <button key={t} onClick={then(() => angle(d))}>{t}</button>)}</div>
    <h3>Zone</h3>
    <div className="grid">{PLACES.map(([t, f]) => <button key={t} onClick={then(f)}>{t}</button>)}</div>
    <h3>Detalii</h3>
    <div className="stack">
      {details().map((t, n, all) => all.indexOf(t) === n && <button key={n} onClick={then(() => detail(n))}>{t}</button>)}
    </div>
  </>;
}

function Display({ s, close }) {
  return <>
    {canRun() ? <Row label="Motor în mișcare" checked={!!s.motor} onCheckedChange={v => { if (v) { close(); run.start(); } else run.stop(); }} />
      : s.rest && <Row label="Motor în mișcare" note="Se încarcă împreună cu restul pieselor" disabled checked={false} />}
    <Row label="Capotă deschisă" checked={s.hood} onCheckedChange={set.hood} />
    <Row label="Caroserie transparentă" checked={s.xray} onCheckedChange={set.xray} />
    <Range label="Dezasamblare" value={s.explode} text={s.explode + '%'} onChange={set.explode} />
    <h3>Lumini</h3>
    <Pick label="Lumini" className="three" value={s.light} options={LIGHTS.map((t, n) => [n, t])} onChange={v => set.light(+v)} />
    <h3>Imagine</h3>
    <Row label="Fundal de studio" checked={s.studio} onCheckedChange={set.studio} />
    <Row label="Umbre fine" note="Oprește-le dacă imaginea sacadează" checked={s.quality === 'high'} onCheckedChange={set.quality} />
    <Row label="Fotorealist" note={canPhoto() ? 'Se clarifică după ce imaginea stă pe loc' : 'Indisponibil pe această placă grafică'}
      disabled={!canPhoto()} checked={s.photo} onCheckedChange={set.photo} />
    {s.photo && (
      <div className="row"><span>Eșantioane</span>
        <Pick label="Eșantioane" value={s.samples} options={[[256, '256'], [1024, '1.024'], [4096, '4.096']]} onChange={v => set.samples(+v)} />
      </div>
    )}
    <div className="row">
      <label className="paint"><input type="color" value={s.paint} onChange={e => set.paint(e.target.value)} />Vopsea {vehicle.paint.code}, estimată</label>
      <button className="link" onClick={() => set.paint()}>Implicită</button>
    </div>
  </>;
}

function More({ s, close, show }) {
  const [busy, setBusy] = useState(''), [error, setError] = useState('');
  const glb = kind => async () => {
    setBusy(kind);
    setError('');
    try { await saveGLB(kind); close(); } catch (e) { setError('Modelul nu s-a putut salva: ' + (e.message || e)); }
    setBusy('');
  };
  const go = f => () => { close(); f(); };
  const one = s.sel >= 0;
  return (
    <div className="stack icons">
      <button className="phone-only" onClick={go(reset)}><RotateCcw />Resetează tot</button>
      {!!renders && <button onClick={go(openRenders)}><Images />Randări</button>}
      <button onClick={go(() => openEPC((one && parts()[s.sel].epc[0]) || catalog[0].id))}><BookOpen />Planșe EPC</button>
      <button onClick={go(copyView)}><Link />Copiază linkul vederii</button>
      <button onClick={go(savePNG)}><Camera />Salvează imaginea (PNG)</button>
      {one && <button disabled={!!busy} onClick={glb('part')}><Download />{busy === 'part' ? 'Se pregătește…' : 'Salvează piesa 3D (GLB)'}</button>}
      <button disabled={!!busy} onClick={glb('car')}><Download />{busy === 'car' ? 'Se pregătește…' : 'Salvează mașina 3D (GLB)'}</button>
      {error && <p className="note bad" role="alert">{error}</p>}
      <button onClick={go(() => show('changes'))}><History />Modificări pe versiuni</button>
      <button onClick={go(() => show('about'))}><Info />Despre mașină și surse</button>
    </div>
  );
}

const AXES = [['x', 'Lungime'], ['y', 'Lățime'], ['z', 'Înălțime']];

export function Section() {
  const s = useViewer();
  if (!s.section) return null;
  return (
    <div className="pop section" role="group" aria-label="Secțiune">
      <div className="section-top">
        <Pick label="Direcția tăieturii" value={s.axis} options={AXES} onChange={axis => set.cut({ axis })} />
        <button className="icon" aria-label="Păstrează cealaltă jumătate" title="Păstrează cealaltă jumătate" onClick={() => set.cut({ flip: !s.flip })}><FlipHorizontal2 /></button>
        <button className="icon" aria-label="Închide secțiunea" onClick={() => set.section(false)}><X /></button>
      </div>
      <Range label="Poziția tăieturii" value={Math.round(s.cut * 100)} text={s.cutAt + ' mm'} onChange={v => set.cut({ t: v / 100 })} />
    </div>
  );
}

const VIEWS = [['mecanism', 'Mecanism'], ['transparent', 'Transparent'], ['masina', 'În mașină']];

// ralanti, la mijloc, zona cuplului maxim (2.600–3.100) și puterea maximă (4.600), după arhiva Mercedes-Benz
const GEARS = [[0, 'Lent'], [IDLE, 'Ralanti'], [1500, '1.500'], [2800, '2.800'], [TOP, '4.600']];
const EARS = [['habitaclu', 'Din habitaclu'], ['motor', 'De lângă motor']];
const rev = v => v.toLocaleString('ro-RO', { useGrouping: 'always' }) + ' rot/min';

export function Motor() {
  const s = useViewer(), m = s.motor;
  if (!m) return null;
  const blur = m.fast && m.playing; // de la ralanti în sus, timpii se schimbă prea repede ca să fie citiți
  return (
    <div className="pop section motor" role="group" aria-label="Motor în mișcare">
      <div className="section-top">
        <button className="icon play" aria-label={m.playing ? 'Oprește mișcarea' : 'Pornește mișcarea'} onClick={() => run.play(!m.playing)}>{m.playing ? <Pause /> : <Play />}</button>
        <Pick label="Ce se vede" value={m.view} options={VIEWS} onChange={run.view} />
        <button className="icon" aria-label="Închide motorul în mișcare" onClick={run.stop}><X /></button>
      </div>
      <ol className="strokes" aria-label="Timpul fiecărui cilindru">
        {m.strokes.map((t, k) => <li key={k} data-t={blur ? undefined : t}><b>{k + 1}</b>{blur ? '–' : t}</li>)}
      </ol>
      <div className="pair">
        {m.fast
          ? <Range label="Turație" value={m.target} min={IDLE} max={TOP} step={50} text={rev(Math.round(m.rpm / 10) * 10)} onChange={run.speed} />
          : <Range label="Turație" value={m.rpm} min={5} max={120} text={rev(m.rpm)} onChange={run.speed} />}
        <Range label="Arbore cotit" value={blur ? 0 : m.angle} max={719} text={blur ? '–' : m.angle + '°'} onChange={run.angle} />
      </div>
      <div className="modes">
        <Pick label="Turația motorului" className="gears" value={m.fast ? m.target : 0} options={GEARS} onChange={v => run.gear(+v)} />
        {canHear && <Toggle pressed={m.sound} onPressedChange={run.sound}>{m.sound ? <Volume2 /> : <VolumeX />}Sunet</Toggle>}
      </div>
      {m.sound && <Pick label="De unde se aude" className="ear" value={m.cabin ? 'habitaclu' : 'motor'} options={EARS} onChange={run.listen} />}
    </div>
  );
}

export function Toolbar({ menu, setMenu, show, list }) {
  const s = useViewer(), common = { menu, setMenu }, close = () => setMenu(null);
  return (
    <nav className="bar" aria-label="Instrumente">
      <button className="tool phone-only" aria-pressed={list.open} onClick={list.toggle}><List /><span>Piese</span></button>
      <Menu id="views" icon={Car} label="Vederi" {...common}><Views s={s} close={close} /></Menu>
      <Menu id="display" icon={SlidersHorizontal} label="Afișare" {...common}><Display s={s} close={close} /></Menu>
      <button className="tool" aria-pressed={s.section} onClick={() => { close(); list.close(); set.section(!s.section); }}><SquareSplitHorizontal /><span>Secțiune</span></button>
      <Menu id="more" icon={Ellipsis} label="Mai mult" {...common}><More s={s} close={close} show={show} /></Menu>
      <button className="tool desk-only split" onClick={reset} title="Revine la mașina întreagă"><RotateCcw /><span>Resetează</span></button>
    </nav>
  );
}
