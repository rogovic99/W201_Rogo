"""Citire și scriere atlas pentru V18. Pornește de la V17 reconstruit și extinde clasa Atlas din V17."""
import importlib.util
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / 'src/v17/generated'
OUT = ROOT / 'src/v18/generated'
spec = importlib.util.spec_from_file_location('atlas_v17', ROOT / 'src/v17/atlas.py')
v17 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(v17)

TYPES = {5120: 'b', 5121: 'B', 5122: 'h', 5123: 'H', 5125: 'I', 5126: 'f'}
WIDTH = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}


class Atlas(v17.Atlas):
    def read(self, index):
        a = self.g['accessors'][index]
        view = self.g['bufferViews'][a['bufferView']]
        dtype, width = np.dtype(TYPES[a['componentType']]), WIDTH[a['type']]
        offset = view.get('byteOffset', 0) + a.get('byteOffset', 0)
        strides = (view.get('byteStride', width*dtype.itemsize), dtype.itemsize)
        return np.ndarray((a['count'], width), dtype, self.buf, offset, strides).copy()

    def unit(self, index):
        """Atribut normalizat la [0, 1] sau [−1, 1], ca numere reale."""
        a, v = self.g['accessors'][index], self.read(index)
        return v/np.iinfo(v.dtype).max if a.get('normalized') else v.astype(float)

    def data_of(self, p):
        """Poziții în milimetri, normale, fețe, culori și UV (None dacă lipsesc)."""
        a = p['attributes']
        n = self.unit(a['NORMAL'])
        n = n/np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None]
        return (self.read(a['POSITION']).astype(float)*1000, n, self.read(p['indices']).reshape(-1, 3).astype(int),
                self.unit(a['COLOR_0']) if 'COLOR_0' in a else None,
                self.unit(a['TEXCOORD_0']) if 'TEXCOORD_0' in a else None)

    def attribute(self, values, kind, dtype):
        a = np.round(np.clip(values, 0, 1)*np.iinfo(dtype).max).astype(dtype)
        self.buf.extend(b'\0'*(-len(self.buf) % 4))
        self.g['bufferViews'].append(dict(buffer=0, byteOffset=len(self.buf), byteLength=a.nbytes, target=34962))
        self.buf.extend(np.ascontiguousarray(a).tobytes())
        self.g['accessors'].append(dict(bufferView=len(self.g['bufferViews'])-1, count=len(a), normalized=True, type=kind,
                                        componentType={np.uint8: 5121, np.uint16: 5123}[dtype]))
        return len(self.g['accessors'])-1

    def primitive(self, material, v, n, f, color=None, uv=None):
        """Primitivă nouă din poziții în milimetri. Elimină triunghiurile fără arie."""
        v, f = np.asarray(v, 'f8')/1000, np.asarray(f, int)
        a, b, c = v[f].astype('f4').transpose(1, 0, 2)
        f = f[np.linalg.norm(np.cross(b-a, c-a), axis=1) > 1e-14]
        used, f = np.unique(f, return_inverse=True)
        f = f.reshape(-1, 3)
        assert len(f) and np.isfinite(v[used]).all() and np.isfinite(n[used]).all()
        attributes = dict(POSITION=self.append(v[used]), NORMAL=self.append(n[used]))
        if uv is not None:
            attributes['TEXCOORD_0'] = self.attribute(uv[used], 'VEC2', np.uint16)
        if color is not None:
            attributes['COLOR_0'] = self.attribute(color[used], 'VEC4', np.uint8)
        self.buf.extend(b'\0'*(-len(self.buf) % 4))
        return dict(attributes=attributes, indices=self.append(f.ravel(), True), material=material)

    def keep(self, p, mask, material=None):
        """Aceeași primitivă, doar cu triunghiurile alese. Valorile vârfurilor păstrate nu se schimbă."""
        used, f = np.unique(self.read(p['indices']).reshape(-1, 3)[mask], return_inverse=True)
        attributes = {}
        for name, index in p['attributes'].items():
            old, values = self.g['accessors'][index], self.read(index)[used]
            size = values.itemsize*values.shape[1]
            raw = np.zeros((len(values), size+(-size % 4)), np.uint8)   # pas multiplu de 4 octeți
            raw[:, :size] = np.ascontiguousarray(values).view(np.uint8).reshape(len(values), size)
            self.buf.extend(b'\0'*(-len(self.buf) % 4))
            self.g['bufferViews'].append(dict(buffer=0, byteOffset=len(self.buf), byteLength=raw.nbytes,
                                              byteStride=raw.shape[1], target=34962))
            self.buf.extend(raw.tobytes())
            new = {k: old[k] for k in ('componentType', 'type', 'normalized') if k in old}
            new.update(bufferView=len(self.g['bufferViews'])-1, count=len(values))
            if name == 'POSITION':
                new.update(min=values.min(0).tolist(), max=values.max(0).tolist())
            self.g['accessors'].append(new)
            attributes[name] = len(self.g['accessors'])-1
        return dict(p, attributes=attributes, indices=self.append(f.ravel(), True),
                    material=p['material'] if material is None else material)

    def place(self, p, v):
        """Poziții noi (mm) pentru aceleași vârfuri. Elimină triunghiurile turtite de mutare."""
        q = dict(p, attributes=dict(p['attributes'], POSITION=self.append(v/1000)))
        t = np.round(v/.1)[self.read(p['indices']).reshape(-1, 3)]
        flat = (t[:, 0] == t[:, 1]).all(1) | (t[:, 1] == t[:, 2]).all(1) | (t[:, 0] == t[:, 2]).all(1)
        return self.keep(q, ~flat) if flat.any() else q

    def move(self, p, matrix, shift, mask=None):
        """Transformare rigidă a unei primitive sau doar a vârfurilor alese, în milimetri."""
        v, n, f, color, uv = self.data_of(p)
        mask = np.ones(len(v), bool) if mask is None else mask
        v[mask], n[mask] = v[mask]@np.transpose(matrix)+shift, n[mask]@np.transpose(matrix)
        a = dict(p['attributes'], POSITION=self.append(v/1000), NORMAL=self.append(n))
        return dict(p, attributes=a)
