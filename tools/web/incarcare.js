// Aduce modelul paginii publicate, pus separat de tools/publish.py. Pornește din <head>, înaintea restului paginii.
// Modelul rămâne în telefon până la versiunea următoare. O descărcare întreruptă continuă de unde a rămas.
// Adresa și mărimea din ultimul rând sunt completate la publicare.
window.__w201model = (async (url, size) => {
  const show = (text, part) => {
    const l = document.getElementById('loading');
    if (!l || l.classList.contains('err')) return;
    if (l.textContent !== text) l.textContent = text;
    l.classList.toggle('bar', part !== undefined);
    l.style.setProperty('--p', part || 0);
    window.__w201step();
  };
  let store;
  try {
    store = await caches.open('w201-model');
    const kept = await (await store.match(url))?.blob();
    if (kept?.size === size) return kept;
    for (const old of await store.keys()) await store.delete(old); // versiunile vechi
  } catch { /* fără spațiu de păstrare: modelul se descarcă */ }
  const parts = [], mb = n => Math.round(n / 1e6);
  let got = 0, tries = 0;
  while (got < size) {
    try {
      const r = await fetch(url, { headers: got ? { Range: `bytes=${got}-` } : {}, cache: store ? 'no-store' : 'default' });
      if (!r.ok) throw Error(`serverul a răspuns ${r.status}`);
      if (got && r.status !== 206) parts.length = got = 0; // serverul a luat-o de la capăt
      for (const reader = r.body.getReader(); ;) {
        const { done, value } = await reader.read();
        if (done) break;
        parts.push(value);
        got += value.length;
        tries = 0;
        show(`Se descarcă modelul… ${mb(got)} din ${mb(size)} MB`, got / size);
      }
      if (got < size) throw Error('descărcare incompletă');
    } catch (e) {
      if (++tries > 5) throw Error(`descărcarea s-a oprit (${e.message}). Verifică conexiunea și reîncarcă pagina.`);
      show('Conexiune întreruptă, reiau descărcarea…', got / size);
      await new Promise(f => setTimeout(f, 1000 * tries));
    }
  }
  if (got !== size) throw Error('fișierul descărcat nu are mărimea așteptată. Reîncarcă pagina.');
  const model = new Blob(parts);
  store?.put(url, new Response(model)).catch(() => {});
  return model;
})('__ADRESA__', __OCTETI__);
