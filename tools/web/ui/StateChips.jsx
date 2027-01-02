import { X } from 'lucide-react';
import { FOV, isolate, leaveSystem, parts, retry, run, set, showHidden, systemName, useViewer } from './viewer.js';

const many = n => `${n}${n % 100 > 19 || (n > 99 && n % 100 === 0) ? ' de' : ''} ansambluri ascunse`;

/** Ce e schimbat față de mașina întreagă; fiecare etichetă se anulează separat. */
export function StateChips() {
  const s = useViewer(), chips = [];
  if (s.system) chips.push(['Sistem: ' + systemName(s.system), leaveSystem]);
  if (s.isolated) {
    const p = parts()[s.sel];
    chips.push(['Izolat: ' + (s.isolated === 'sub' ? p.subs[s.sub].name : p.name), () => isolate(false)]);
  }
  const n = parts().filter((p, i) => s.hidden.includes(i) || s.groupsOff.includes(p.group)).length;
  if (n) chips.push([n === 1 ? '1 ansamblu ascuns' : many(n), showHidden]);
  // cât timp piesa e singură pe ecran, caroseria și capota nu contează
  if (s.xray && !s.isolated) chips.push(['Caroserie transparentă', () => set.xray(false)]);
  if (s.hood && !s.isolated) chips.push(['Capotă deschisă', () => set.hood(false)]);
  if (s.explode) chips.push([`Dezasamblare ${s.explode}%`, () => set.explode(0)]);
  if (s.motor) chips.push(['Motor în mișcare', run.stop]);
  if (s.fov !== FOV.start) chips.push([`Câmp vizual ${s.fov}°`, () => set.fov(FOV.start)]);
  if (s.section) chips.push(['Secțiune', () => set.section(false)]);
  return (
    <div className="chips" role="group" aria-label="Stare activă">
      {s.rest && (s.rest.failed
        ? <button onClick={retry}><span>Restul pieselor nu s-a descărcat. Reîncearcă</span></button>
        : <span className="chip">Se încarcă restul pieselor · {s.rest.part}%</span>)}
      {chips.map(([t, f]) => <button key={t} onClick={f} aria-label={'Anulează: ' + t}><span>{t}</span><X /></button>)}
    </div>
  );
}
