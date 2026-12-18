from pathlib import Path
import struct,json
source=Path('scene.js').read_bytes()
parts=json.loads(source.split(b'parts=')[1].split(b',raw=')[0])
glb=Path('W201.glb').read_bytes()
magic,version,size,length,kind=struct.unpack_from('<4sIIII',glb)
assert magic==b'glTF' and version==2 and size==len(glb)
model=json.loads(glb[20:20+length])
assert {p[1] for p in parts}=={n['name'] for n in model['nodes'] if 'mesh' in n}
assert len(parts)<=200
Path('W201.html').write_bytes(Path('index.html').read_bytes().replace(b'/*DATA*/',source))
print(len(parts),'objects',len(set(p[0] for p in parts)),'groups')
