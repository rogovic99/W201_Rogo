"""Face varianta ușoară a pachetului USDZ, pentru iPhone și iPad.

Pachetul complet al unei versiuni noi are aproape zece milioane de triunghiuri, prea mult pentru un telefon. Varianta ușoară
păstrează piesele, materialele și texturile și scoate triunghiurile care nu schimbă forma cu mai mult decât abaterea cerută.
Fișierul complet rămâne neatins. Are nevoie de Node 20+ și de tools/web/node_modules (le instalează tools/publish.py).

    python tools/iphone.py                     # cea mai nouă versiune, cel mult 0,5 mm
    python tools/iphone.py --versiune 60 --abatere 0.3
"""
import argparse
import json
import os
import subprocess
import tempfile
import zipfile
from pathlib import Path

import numpy as np
from pxr import Sdf, Usd, UsdGeom, UsdUtils, Vt

import publish

ROOT = Path(__file__).resolve().parents[1]


def compact(f, *arrays):
    """Scoate vârfurile nefolosite."""
    used, back = np.unique(f, return_inverse=True)
    return back.reshape(-1).astype('i4'), [a[used] for a in arrays]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--versiune', type=int, default=publish.versions()[-1])
    ap.add_argument('--abatere', type=float, default=.5, help='abaterea maximă cerută, în mm')
    o = ap.parse_args()
    folder = ROOT/f'src/v{o.versiune}/generated'
    source = folder/f'W201_V{o.versiune}.usdz'
    target = folder/f'W201_V{o.versiune}_iPhone.usdz'
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        tmp = Path(tmp)
        with zipfile.ZipFile(source) as z:
            z.extractall(tmp/'usd')
            scene = z.namelist()[0]
        stage = Usd.Stage.Open(str(tmp/'usd'/scene))
        meshes, listed = {}, []
        for prim in stage.Traverse():
            if not prim.IsA(UsdGeom.Mesh):
                continue
            mesh, name = UsdGeom.Mesh(prim), prim.GetName()
            assert name not in meshes and (np.array(mesh.GetFaceVertexCountsAttr().Get()) == 3).all(), name
            v = np.array(mesh.GetPointsAttr().Get(), 'f4')
            n = np.array(mesh.GetNormalsAttr().Get(), 'f4')
            f = np.array(mesh.GetFaceVertexIndicesAttr().Get(), 'u4')
            st = UsdGeom.PrimvarsAPI(mesh).GetPrimvar('st')
            uv = np.array(st.Get(), 'f4') if st else None
            assert len(n) == len(v) and (uv is None or len(uv) == len(v)), name
            # vârfurile identice se unesc, altfel fiecare muchie comună ar fi o margine blocată
            t = np.zeros((len(v), 2), 'f4') if uv is None else uv
            _, first, back = np.unique(np.round(np.c_[v*1e6, n*1e3, t*1e5]).astype('i8'), axis=0, return_index=True, return_inverse=True)
            f = back.reshape(-1)[f].astype('u4'); v, n, t = v[first], n[first], t[first]
            meshes[name] = mesh, st, v, n, t
            for key, a in (('v', v), ('a', np.c_[n, t].astype('f4')), ('f', f)):
                (tmp/f'{name}.{key}').write_bytes(np.ascontiguousarray(a).tobytes())
            listed.append({'name': name, 'vertices': len(v), 'indices': len(f)})
        (tmp/'lista.json').write_text(json.dumps(listed))
        subprocess.run(['node', str(ROOT/'tools/iphone.mjs'), str(tmp), str(o.abatere/1000)], check=True)
        result = json.loads((tmp/'rezultat.json').read_text())
        for r in result:
            mesh, st, v, n, t = meshes[r['name']]
            f, (v, n, t) = compact(np.frombuffer((tmp/f"{r['name']}.r").read_bytes(), 'u4'), v, n, t)
            assert len(f) and np.isfinite(v).all(), r['name']
            mesh.GetPointsAttr().Set(Vt.Vec3fArray.FromNumpy(v))
            mesh.GetNormalsAttr().Set(Vt.Vec3fArray.FromNumpy(n))
            mesh.GetFaceVertexIndicesAttr().Set(Vt.IntArray.FromNumpy(f))
            mesh.GetFaceVertexCountsAttr().Set(Vt.IntArray.FromNumpy(np.full(len(f)//3, 3, 'i4')))
            mesh.GetExtentAttr().Set(Vt.Vec3fArray.FromNumpy(np.array([v.min(0), v.max(0)])))
            if st:
                st.Set(Vt.Vec2fArray.FromNumpy(t))
        light = tmp/'usd'/f'W201_V{o.versiune}_iPhone.usdc'
        stage.GetRootLayer().Export(str(light))
        os.chdir(tmp/'usd')
        assert UsdUtils.CreateNewARKitUsdzPackage(Sdf.AssetPath(str(light)), str(target))
    assert not UsdUtils.ComputeAllDependencies(str(target))[2]
    before, after = (sum(r[k] for r in result) for k in ('before', 'after'))
    print(f"{target.name} • {before:.0f} → {after:.0f} triunghiuri • abatere cel mult {max(r['error'] for r in result)*1000:.2f} mm • {target.stat().st_size/1e6:.0f} MB")


if __name__ == '__main__':
    main()
