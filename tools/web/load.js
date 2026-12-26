// Descarcă modelul și texturile paginii publicate. tools/publish.py îl pune în <head>, în locul limitei fixe de 60 s.
// Nu există o limită pe toată descărcarea, numai pe tăcere: o bucată care nu mai primește nimic se cere din nou.
window.__w201load = function (data) {
  const STALL = 20000, PARALLEL = 3, WAIT = [1000, 2000, 4000, 8000, 8000], START = 60000;
  const files = [...data.model, ...data.imgs], got = files.map(() => 0), blobs = [];
  const total = files.reduce((s, f) => s + f[1], 0);
  const box = document.getElementById('loading');
  const text = document.createElement('span'), bar = document.createElement('progress');
  const mb = n => (n / 1e6).toFixed(1).replace('.', ',');
  const sleep = ms => new Promise(r => setTimeout(r, ms));
  let shown = '';
  const show = () => {
    const now = `Se descarcă modelul: ${mb(got.reduce((a, b) => a + b, 0))} din ${mb(total)} MB`;
    if (now === shown) return;
    text.textContent = shown = now;
    bar.value = got.reduce((a, b) => a + b, 0) / total;
  };

  async function once(i) {
    const [name, size] = files[i], stop = new AbortController(), parts = [];
    let timer;
    const alive = () => { clearTimeout(timer); timer = setTimeout(() => stop.abort(), STALL); };
    alive();
    try {
      const answer = await fetch(name, { signal: stop.signal });
      if (answer.status === 404) throw Object.assign(Error('404'), { old: true });
      if (!answer.ok) throw Error('răspuns ' + answer.status);
      const reader = answer.body.getReader();
      for (;;) {
        const { done, value } = await reader.read();
        if (done) break;
        alive();
        parts.push(value);
        got[i] += value.length;
        show();
      }
      if (got[i] !== size) throw Error('fișier incomplet');
      const type = name.endsWith('.jpg') ? 'image/jpeg' : name.endsWith('.png') ? 'image/png' : '';
      blobs[i] = new Blob(parts, { type });
    } catch (e) {
      got[i] = 0;
      show();
      throw e;
    } finally {
      clearTimeout(timer);
    }
  }

  async function round() {
    box.classList.remove('err');
    shown = '';
    box.replaceChildren(text, bar);
    show();
    const queue = files.map((_, i) => i).filter(i => !blobs[i]);
    let failed = null;
    await Promise.all(Array.from({ length: PARALLEL }, async () => {
      while (queue.length && !failed) {
        const i = queue.shift();
        for (let k = 0; !blobs[i] && !failed; k++) {
          try { await once(i); } catch (e) {
            if (e.old || k === WAIT.length) failed = e; else await sleep(WAIT[k]);
          }
        }
      }
    }));
    if (failed) throw failed;
  }

  // la eșec, butonul reia numai bucățile care lipsesc; un 404 înseamnă că între timp s-a publicat altă versiune
  const retry = e => new Promise(again => {
    const button = document.createElement('button');
    button.textContent = e.old ? 'Reîncarcă pagina' : 'Încearcă din nou';
    button.onclick = e.old ? () => location.reload() : again;
    text.textContent = e.old ? 'Atlasul a fost actualizat între timp.'
      : 'Descărcarea s-a oprit. Verifică legătura la internet.\nCe s-a descărcat până acum se păstrează.';
    box.classList.add('err');
    box.replaceChildren(text, button);
  });

  return (async () => {
    for (;;) {
      try { await round(); break; } catch (e) { await retry(e); }
    }
    box.textContent = 'Se pregătește modelul…';
    // fără un cadru desenat aici, mesajul nu s-ar vedea; într-o filă ascunsă nu se desenează cadre
    await Promise.race([new Promise(r => requestAnimationFrame(() => setTimeout(r))), sleep(200)]);
    const n = data.model.length;
    data.imgs = blobs.slice(n).map(b => URL.createObjectURL(b));
    const model = new Blob(blobs.slice(0, n));
    blobs.length = 0;
    setTimeout(() => {
      if (box.isConnected && !box.classList.contains('err')) window.__w201fail('s-a descărcat, dar nu a pornit în 60 s');
    }, START);
    return new Response(model.stream().pipeThrough(new DecompressionStream('deflate'))).arrayBuffer();
  })();
};
