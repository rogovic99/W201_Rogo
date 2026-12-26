import { useEffect, useState, useSyncExternalStore } from 'react';
import { Drawer } from '@base-ui/react/drawer';
import { Info, PanelLeftClose, PanelLeftOpen } from 'lucide-react';
import { Dialogs } from './Dialogs.jsx';
import { PartList } from './PartList.jsx';
import { PartSheet } from './PartSheet.jsx';
import { Search } from './Search.jsx';
import { StateChips } from './StateChips.jsx';
import { Motor, Section, Toolbar } from './Toolbar.jsx';
import { back, clear, leaveSystem, lift, phone, resize, useViewer, vehicle } from './viewer.js';

const usePhone = () => useSyncExternalStore(
  f => { phone.addEventListener('change', f); return () => phone.removeEventListener('change', f); }, () => phone.matches);

const LIST = ['220px', .55, .95], SHEET = ['180px', .5, .95];

/** Panou tras de jos, cu trei înălțimi. Mașina rămâne activă deasupra lui. */
function Bottom({ open, onClose, label, snaps, start, reset, children }) {
  const [snap, setSnap] = useState(start);
  useEffect(() => { if (open) setSnap(start); }, [open, start, reset]);
  return (
    <Drawer.Root open={open} modal={false} disablePointerDismissal snapPoints={snaps} snapPoint={snap}
      onSnapPointChange={v => v !== null && setSnap(v)}
      onOpenChange={(o, d) => { if (o) return; if (d.reason === 'escape-key') d.cancel(); else onClose(); }}>
      <Drawer.Portal>
        <Drawer.Viewport className="drawer-area">
          <Drawer.Popup className="drawer" aria-label={label} initialFocus={false} finalFocus={false}>
            <div className="grip" />
            <Drawer.Content className="drawer-in">{children}</Drawer.Content>
          </Drawer.Popup>
        </Drawer.Viewport>
      </Drawer.Portal>
    </Drawer.Root>
  );
}

const Credit = () => (
  <p className="credit">Model de bază: {vehicle.model_source.author}, <a href={vehicle.model_source.url} target="_blank" rel="noopener">Sketchfab</a>, {vehicle.model_source.license}, modificat</p>
);

export function App() {
  const s = useViewer(), small = usePhone();
  const [side, setSide] = useState(true), [list, setList] = useState(false);
  const [menu, setMenu] = useState(null), [shown, show] = useState(null);
  const sheet = s.sel >= 0 || !!s.system;

  useEffect(() => { document.body.classList.toggle('slim', !side); resize(); }, [side, small]);
  useEffect(() => { if (small) lift(list ? .45 : 0); }, [small, list]);
  // pe telefon încape un singur panou: o piesă sau un sistem ales închide lista
  useEffect(() => { if (sheet) setList(false); }, [s.sel, s.sub, s.marked, s.system]);
  useEffect(() => {
    const key = e => {
      // dialogurile și meniurile deschise se închid singure
      if (e.key !== 'Escape' || document.querySelector('dialog[open], .window, .menu, .results')) return;
      if (/^(INPUT|TEXTAREA)$/.test(document.activeElement?.tagName)) document.activeElement.blur();
      else if (small && list) setList(false);
      else back();
    };
    addEventListener('keydown', key, true);
    return () => removeEventListener('keydown', key, true);
  }, [small, list]);

  const tools = <Toolbar menu={menu} setMenu={setMenu} show={show} list={{ open: list, toggle: () => setList(!list), close: () => setList(false) }} />;
  const dialogs = <><Dialogs shown={shown} show={show} /><p className="toast" role="status">{s.notice}</p></>;

  if (small) return <>
    <div className="top"><Search onPick={() => setList(false)} /><StateChips /></div>
    {!list && <div className={sheet ? 'above' : undefined}>{s.section ? <Section /> : <Motor />}</div>}
    {tools}
    <Bottom open={list} onClose={() => setList(false)} label="Lista pieselor" snaps={LIST} start={.55}>
      <PartList onPick={() => setList(false)} /><Credit />
    </Bottom>
    <Bottom open={sheet && !list} onClose={() => s.sel >= 0 ? clear() : leaveSystem()} label="Fișa piesei" snaps={SHEET} start="180px" reset={s.sel + ':' + s.system}>
      <PartSheet />
    </Bottom>
    {dialogs}
  </>;

  return <>
    {side ? (
      <aside className="side" aria-label="Piese">
        <header>
          <h1>{vehicle.model}</h1>
          <button className="icon" aria-label="Despre mașină și surse" title="Despre mașină și surse" onClick={() => show('about')}><Info /></button>
          <button className="icon" aria-label="Ascunde lista" title="Ascunde lista" onClick={() => setSide(false)}><PanelLeftClose /></button>
        </header>
        <Search />
        <PartList />
        <Credit />
      </aside>
    ) : <button className="icon reopen" aria-label="Arată lista" title="Arată lista" onClick={() => setSide(true)}><PanelLeftOpen /></button>}
    <div className="stage">
      <StateChips />
      {sheet && <aside className="pop sheet" aria-label="Fișa piesei"><PartSheet /></aside>}
      <div className="dock"><Section /><Motor />{tools}</div>
    </div>
    {dialogs}
  </>;
}
