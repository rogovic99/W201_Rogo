// Aduce modelul paginii publicate, pus separat de tools/publish.py. Pornește din <head>, înaintea restului paginii.
// Primul fișier arată mașina; pe celelalte le cere codul din tools/ui.py după prima imagine (vezi tools/web/etape.mjs).
// Fișierele rămân în telefon până la versiunea următoare. O descărcare întreruptă continuă de unde a rămas.
window.__w201files = __FISIERE__;
window.__w201get = (() => {
  const store = (async () => {
    try {
      const s = await caches.open('w201-model'), wanted = new Set(window.__w201files.map(([url]) => new URL(url, location.href).href));
      for (const old of await s.keys()) if (!wanted.has(old.url)) await s.delete(old); // versiunile vechi
      return s;
    } catch { return null; } // fără spațiu de păstrare: modelul se descarcă de fiecare dată
  })();
  /** Un fișier întreg, ca Blob; `tell(octeți, întrerupt)` urmărește descărcarea. */
  return async ([url, size], tell = () => {}) => {
    const s = await store;
    try {
      const kept = await (await s?.match(url))?.blob();
      if (kept?.size === size) return kept;
    } catch { /* se descarcă */ }
    const parts = [];
    let got = 0, tries = 0;
    while (got < size) {
      try {
        const r = await fetch(url, { headers: got ? { Range: `bytes=${got}-` } : {}, cache: s ? 'no-store' : 'default' });
        if (!r.ok) throw Error(`serverul a răspuns ${r.status}`);
        if (got && r.status !== 206) parts.length = got = 0; // serverul a luat-o de la capăt
        for (const reader = r.body.getReader(); ;) {
          const { done, value } = await reader.read();
          if (done) break;
          parts.push(value);
          got += value.length;
          tries = 0;
          tell(got);
        }
        if (got < size) throw Error('descărcare incompletă');
      } catch (e) {
        if (++tries > 5) throw Error(`descărcarea s-a oprit (${e.message}). Verifică conexiunea și reîncarcă pagina.`);
        tell(got, true);
        await new Promise(f => setTimeout(f, 1000 * tries));
      }
    }
    if (got !== size) throw Error('fișierul descărcat nu are mărimea așteptată. Reîncarcă pagina.');
    const file = new Blob(parts);
    s?.put(url, new Response(file)).catch(() => {});
    return file;
  };
})();
window.__w201model = window.__w201get(window.__w201files[0], (got, broken) => {
  const l = document.getElementById('loading'), size = window.__w201files[0][1], mb = n => Math.round(n / 1e6);
  if (!l || l.classList.contains('err')) return;
  const text = broken ? 'Conexiune întreruptă, reiau descărcarea…' : `Se descarcă mașina… ${mb(got)} din ${mb(size)} MB`;
  if (l.textContent !== text) l.textContent = text;
  l.classList.add('progres');
  l.style.setProperty('--p', got / size);
  window.__w201step();
});
