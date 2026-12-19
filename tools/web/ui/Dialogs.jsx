import { Dialog } from '@base-ui/react/dialog';
import { X } from 'lucide-react';
import { changes, go, isolate, parts, vehicle as v } from './viewer.js';

function Frame({ title, open, close, children }) {
  return (
    <Dialog.Root open={open} onOpenChange={o => o || close()}>
      <Dialog.Portal>
        <Dialog.Backdrop className="shade" />
        <Dialog.Popup className="pop window">
          <header>
            <Dialog.Title>{title}</Dialog.Title>
            <Dialog.Close className="icon" aria-label="Închide"><X /></Dialog.Close>
          </header>
          <div className="scroll">{children}</div>
        </Dialog.Popup>
      </Dialog.Portal>
    </Dialog.Root>
  );
}

function Changes({ close }) {
  return changes().map(([version, items], n) => (
    <details key={version} open={!n}>
      <summary>V{version}<span>{items.length} {items.length > 19 ? 'de ' : ''}componente</span></summary>
      {items.map(e => (
        <button key={e.i + ':' + e.k} className="item two" onClick={() => { close(); go(e.i, e.k); isolate(true); }}>
          <b>{e.name}</b>{e.of !== e.name && <span>{e.of}</span>}
        </button>
      ))}
    </details>
  ));
}

function About() {
  const m = v.model_source;
  return <>
    <dl>
      <dt>Șasiu</dt><dd>{v.chassis}</dd>
      <dt>Motor</dt><dd>{v.engine}</dd>
      <dt>Cutie</dt><dd>{v.transmission}</dd>
      <dt>Vopsea</dt><dd>{v.paint.code} {v.paint.name}</dd>
      <dt>Interior</dt><dd>{v.interior}</dd>
      <dt>Echipare</dt><dd>Fără inscripție pe capac (SA 260), fără cârlig</dd>
      <dt>În model</dt><dd>{parts().length} de ansambluri</dd>
    </dl>
    <p className="note">Geometria este o reconstrucție vizuală, cu dimensiuni parțial estimate. Culorile sunt estimate.</p>
    <p className="note">Model 3D de bază: „{m.title}” de {m.author}, <a href={m.url} target="_blank" rel="noopener">Sketchfab</a>, licență {m.license}; modificat (scară, segmentare, materiale). Planșe EPC: epc.mba.</p>
  </>;
}

export function Dialogs({ shown, show }) {
  const close = () => show(null);
  return <>
    <Frame title="Modificări pe versiuni" open={shown === 'changes'} close={close}><Changes close={close} /></Frame>
    <Frame title={`Mercedes-Benz ${v.model}`} open={shown === 'about'} close={close}><About /></Frame>
  </>;
}
