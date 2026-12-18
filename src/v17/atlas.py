"""Citire și scriere atlas cu GLB încorporat, după fluxul V16."""
import base64
import json
import struct
import zlib
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / 'releases/v16'
OUT = ROOT / 'src/v17/generated'


class Atlas:
    def __init__(self, path):
        self.pre, body = path.read_text(encoding='utf8').split('<script>window.W201=')
        self.data, end = json.JSONDecoder().raw_decode(body)
        self.post = body[end:]
        blob = zlib.decompress(base64.b64decode(self.data['glbz']))
        assert len(blob) == struct.unpack_from('<I', blob, 8)[0]
        size = struct.unpack_from('<I', blob, 12)[0]
        self.g = json.loads(blob[20:20+size])
        self.buf = bytearray(blob[28+size:])
        assert len(self.buf) == self.g['buffers'][0]['byteLength']

    def parts(self, i):
        return self.g['meshes'][self.g['nodes'][i]['mesh']]['primitives']

    def read(self, index):
        a = self.g['accessors'][index]
        view = self.g['bufferViews'][a['bufferView']]
        dtype = np.dtype({5120:'b', 5126:'f', 5125:'I', 5123:'H', 5121:'B'}[a['componentType']])
        width = {'VEC3':3, 'SCALAR':1}[a['type']]
        offset = view.get('byteOffset', 0) + a.get('byteOffset', 0)
        strides = (view.get('byteStride', width*dtype.itemsize), dtype.itemsize)
        return np.ndarray((a['count'], width), dtype, self.buf, offset, strides).copy()

    def mesh(self, p):
        return self.read(p['attributes']['POSITION']), self.read(p['indices']).reshape(-1, 3)

    def append(self, values, indices=False):
        a = np.ascontiguousarray(values, 'uint32' if indices else 'float32')
        views, accessors = self.g['bufferViews'], self.g['accessors']
        views.append(dict(buffer=0, byteOffset=len(self.buf), byteLength=a.nbytes,
                          target=34963 if indices else 34962))
        self.buf.extend(a.tobytes())
        item = dict(bufferView=len(views)-1, count=len(a), type='SCALAR' if indices else 'VEC3',
                    componentType=5125 if indices else 5126)
        if not indices:
            item.update(min=a.min(0).tolist(), max=a.max(0).tolist())
        accessors.append(item)
        return len(accessors)-1

    def save(self, path):
        self.g['buffers'][0]['byteLength'] = len(self.buf)
        j = json.dumps(self.g, ensure_ascii=False, separators=(',', ':')).encode()
        j += b' '*(-len(j) % 4)
        blob = (struct.pack('<4sIIII', b'glTF', 2, len(j)+len(self.buf)+28, len(j), 0x4e4f534a)
                + j + struct.pack('<I4s', len(self.buf), b'BIN\0') + self.buf)
        self.data['glbz'] = base64.b64encode(zlib.compress(blob, 4)).decode()
        data = json.dumps(self.data, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
        path.write_text(self.pre+'<script>window.W201='+data+self.post, encoding='utf8')
