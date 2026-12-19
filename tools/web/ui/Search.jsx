import { useEffect, useMemo, useRef, useState } from 'react';
import { Autocomplete } from '@base-ui/react/autocomplete';
import { Search as Glass, X } from 'lucide-react';
import { search } from './search.js';
import { go, goPosition, has3D, openEPC } from './viewer.js';

function show(e) {
  if (e.kind === 'part') go(e.i);
  else if (e.kind === 'sub') go(e.i, e.k);
  else if (e.kind === 'group') openEPC(e.id);
  else if (has3D(e.id + ':' + e.pos)) goPosition(e.id + ':' + e.pos);
  else openEPC(e.id, e.pos);
}

export function Search({ onPick }) {
  const [text, setText] = useState('');
  const input = useRef(null);
  const groups = useMemo(() => search(text), [text]);
  const enough = text.trim().length > 1;

  useEffect(() => {
    const key = e => {
      if (e.key !== '/' || e.ctrlKey || e.metaKey || document.querySelector('dialog[open]')) return;
      if (/^(INPUT|TEXTAREA|SELECT)$/.test(document.activeElement?.tagName)) return;
      e.preventDefault();
      input.current?.focus();
      input.current?.select();
    };
    addEventListener('keydown', key);
    return () => removeEventListener('keydown', key);
  }, []);

  return (
    <Autocomplete.Root items={groups} filteredItems={groups} filter={null} mode="none" autoHighlight openOnInputClick
      value={text} itemToStringValue={e => e.label}
      onValueChange={(v, d) => { if (d.reason !== 'item-press') setText(v); }}>
      <Autocomplete.InputGroup className="search">
        <Glass aria-hidden />
        <Autocomplete.Input ref={input} aria-label="Caută piesă sau cod OEM" placeholder="Caută piesă sau cod OEM"
          enterKeyHint="search" spellCheck={false} />
        {text
          ? <button className="icon" aria-label="Șterge căutarea" onClick={() => { setText(''); input.current?.focus(); }}><X /></button>
          : <kbd className="desk-only">/</kbd>}
      </Autocomplete.InputGroup>
      <Autocomplete.Portal>
        <Autocomplete.Positioner className="layer" sideOffset={6} align="start" collisionPadding={8}>
          <Autocomplete.Popup className={enough ? 'pop results' : 'pop results none'}>
            <Autocomplete.Empty>
              {enough && !groups.length && <p className="empty">Nicio piesă pentru „{text.trim()}”. Încearcă un cuvânt mai scurt sau un cod OEM.</p>}
            </Autocomplete.Empty>
            <Autocomplete.List>
              {g => (
                <Autocomplete.Group key={g.label} items={g.items}>
                  <Autocomplete.GroupLabel className="label">
                    {g.label}<span>{g.total > g.items.length ? `${g.items.length} din ${g.total}` : g.total}</span>
                  </Autocomplete.GroupLabel>
                  <Autocomplete.Collection>
                    {e => (
                      <Autocomplete.Item key={[e.kind, e.i ?? e.id, e.k ?? e.pos, e.label].join()} value={e} className="result"
                        onClick={() => { input.current?.blur(); onPick?.(); show(e); }}>
                        <b>{e.label}</b>{e.d3 && <i className="tag">3D</i>}<span>{e.note}</span>
                      </Autocomplete.Item>
                    )}
                  </Autocomplete.Collection>
                </Autocomplete.Group>
              )}
            </Autocomplete.List>
          </Autocomplete.Popup>
        </Autocomplete.Positioner>
      </Autocomplete.Portal>
    </Autocomplete.Root>
  );
}
