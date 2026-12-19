import { createRoot } from 'react-dom/client';
import { App } from './App.jsx';
import { $, connect } from './viewer.js';
import './style.css';

// codul compilat anunță când modelul e gata, vezi PATCHES din tools/ui.py
addEventListener('w201:gata', () => {
  connect();
  createRoot($('ui')).render(<App />);
}, { once: true });
