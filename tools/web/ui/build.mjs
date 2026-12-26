// Împachetează interfața. Scrie pe stdout {"css": …, "js": …}, citit de tools/ui.py.
import { build } from 'esbuild';
import { fileURLToPath } from 'node:url';

const out = await build({
  entryPoints: [fileURLToPath(new URL('main.jsx', import.meta.url))],
  bundle: true, minify: true, write: false, outdir: 'out', format: 'iife', charset: 'utf8',
  target: ['chrome111', 'firefox115', 'safari16.4'], jsx: 'automatic', loader: { '.wav': 'binary' },
  banner: { js: '/*! React © Meta Platforms, Base UI © Material-UI SAS, Floating UI © contributors (MIT); Lucide © contributors (ISC). */' },
  define: { 'process.env.NODE_ENV': '"production"' }, logLevel: 'warning',
});
const text = ext => out.outputFiles.find(f => f.path.endsWith(ext)).text;
process.stdout.write(JSON.stringify({ css: text('.css'), js: text('.js') }));
