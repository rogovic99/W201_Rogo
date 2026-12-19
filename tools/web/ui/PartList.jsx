import { useEffect, useMemo, useRef, useState } from 'react';
import { Tabs } from '@base-ui/react/tabs';
import { ChevronRight, Eye, EyeOff } from 'lucide-react';
import { $, go, parts, toggleGroup, toggleHidden, useViewer } from './viewer.js';

const ORDER = ['Caroserie', 'Geamuri', 'Echipamente exterioare', 'Roți', 'Motor și răcire', 'Compartiment motor', 'Transmisie',
  'Punte față', 'Punte spate', 'Direcție', 'Frâne', 'Combustibil', 'Evacuare', 'Electrice', 'Interior', 'Portbagaj'];

/** Mută în interfață un element desenat de codul compilat (#info, #epctree). */
export function Host({ id, className }) {
  const box = useRef(null);
  useEffect(() => {
    const node = $(id), home = $('vechi');
    node.hidden = false;
    box.current.append(node);
    return () => home.append(node);
  }, [id]);
  return <div ref={box} className={className} />;
}

function Hide({ name, off, onClick }) {
  return (
    <button className="icon eye" aria-label={`${off ? 'Arată' : 'Ascunde'} ${name}`} title={off ? 'Arată' : 'Ascunde'} onClick={onClick}>
      {off ? <EyeOff /> : <Eye />}
    </button>
  );
}

function Group({ name, items, s, open, onToggle, onPick }) {
  const off = s.groupsOff.includes(name), current = useRef(null);
  useEffect(() => { if (open) current.current?.scrollIntoView({ block: 'nearest' }); }, [open, s.sel]);
  return (
    <section>
      <div className={off ? 'line off' : 'line'}>
        <button className="name" aria-expanded={open} onClick={onToggle}>
          <ChevronRight className="turn" />{name}<span>{items.length}</span>
        </button>
        <Hide name={'grupa ' + name} off={off} onClick={() => toggleGroup(name)} />
      </div>
      {open && items.map(([i, p]) => {
        const hidden = s.hidden.includes(i), on = s.sel === i;
        return (
          <div key={i} ref={on ? current : null} className={'line part-line' + (on ? ' on' : '') + (hidden || off ? ' off' : '')}>
            <button className="name" aria-current={on || undefined} onClick={() => { onPick?.(); go(i); }}>{p.name}</button>
            <Hide name={p.name} off={hidden} onClick={() => toggleHidden(i)} />
          </div>
        );
      })}
    </section>
  );
}

export function PartList({ onPick }) {
  const s = useViewer();
  const [tab, setTab] = useState(s.system ? 'epc' : 'parts');
  const [open, setOpen] = useState(() => new Set());
  const groups = useMemo(() => {
    const all = new Map();
    parts().forEach((p, i) => { if (!all.has(p.group)) all.set(p.group, []); all.get(p.group).push([i, p]); });
    const at = g => ORDER.includes(g) ? ORDER.indexOf(g) : 99;
    return [...all].sort((a, b) => at(a[0]) - at(b[0]));
  }, []);

  useEffect(() => { if (s.system) setTab('epc'); }, [s.system]);
  useEffect(() => {
    if (s.sel < 0) return;
    if (!s.system) setTab('parts');
    const g = parts()[s.sel].group;
    setOpen(o => o.has(g) ? o : new Set(o).add(g));
  }, [s.sel]);
  const flip = g => setOpen(o => { const n = new Set(o); n.delete(g) || n.add(g); return n; });

  return (
    <Tabs.Root className="list" value={tab} onValueChange={setTab}>
      <Tabs.List className="tabs" aria-label="Lista pieselor">
        <Tabs.Tab value="parts">Piese</Tabs.Tab>
        <Tabs.Tab value="epc">Catalog EPC</Tabs.Tab>
      </Tabs.List>
      <Tabs.Panel value="parts" className="scroll">
        {groups.map(([g, items]) => (
          <Group key={g} name={g} items={items} s={s} open={open.has(g)} onToggle={() => flip(g)} onPick={onPick} />
        ))}
      </Tabs.Panel>
      <Tabs.Panel value="epc" className="scroll" keepMounted><Host id="epctree" /></Tabs.Panel>
    </Tabs.Root>
  );
}
