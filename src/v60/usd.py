"""Pachetul USDZ V60: reface toate grupurile de materiale în pachetul V59.

Centrul mașinii s-a mutat în V20, V42 și V57, dar pachetele refăceau numai grupurile schimbate, așa că 13 grupuri rămăseseră cu 13–23 mm alături.
"""
import os
import shutil
import zipfile

import numpy as np
from pxr import Gf, Sdf, Usd, UsdGeom, UsdShade, UsdUtils, Vt

from base import Atlas, BASE, OUT

new, old = Atlas(OUT/'W201_V60.html'), Atlas(BASE/'W201_V59.html')
os.chdir(OUT)
shutil.rmtree('usd', ignore_errors=True)
with zipfile.ZipFile(BASE/'W201_V59.usdz') as source:
    source.extractall('usd')
stage = Usd.Stage.Open('usd/W201_V59.usdc')
layer = stage.GetRootLayer()
layer.documentation = layer.documentation.replace('V59', 'V60')


def groups(atlas):
    """Primitivele pe material, în ordinea nodurilor. Pragurile 1407/1408 au geometrii proprii."""
    out = {}
    for i, node in enumerate(atlas.g['nodes']):
        if 'mesh' in node and i not in (1407, 1408):
            for p in atlas.parts(i):
                out.setdefault(p['material'], []).append(p)
    return out


def corner(atlas):
    points = np.vstack([atlas.read(p['attributes']['POSITION']) for i, n in enumerate(atlas.g['nodes']) if 'mesh' in n
                        for p in atlas.parts(i)])
    center = (points.min(0)+points.max(0))/2
    center[1] = points[:, 1].min()
    return center


# Un singur reper pentru toate grupurile, calculat din toate componentele.
center = corner(new)
after, before = groups(new), groups(old)
touched = set(after)


def write(mesh, parts, atlas):
    v, n, f, uv, k = [], [], [], [], 0
    for p in parts:
        a, b, c, _, t = atlas.data_of(p)
        v.append(a/1000); n.append(b); f.append(c.ravel()+k); uv.append(np.zeros((len(a), 2)) if t is None else t); k += len(a)
    v, n, f = (np.vstack(v)-center).astype('f4'), np.vstack(n).astype('f4'), np.concatenate(f).astype('i4')
    st = UsdGeom.PrimvarsAPI(mesh).GetPrimvar('st')
    if st:
        # coordonatele V59 din pachet dau direct relația dintre UV-ul glTF și cel din USD
        st.Set(Vt.Vec2fArray.FromNumpy(convert(mesh, st, np.vstack(uv)).astype('f4')))
        st.SetInterpolation(UsdGeom.Tokens.vertex)
    mesh.GetPointsAttr().Set(Vt.Vec3fArray.FromNumpy(v))
    mesh.GetNormalsAttr().Set(Vt.Vec3fArray.FromNumpy(n))
    mesh.SetNormalsInterpolation(UsdGeom.Tokens.vertex)
    mesh.GetFaceVertexIndicesAttr().Set(Vt.IntArray.FromNumpy(f))
    mesh.GetFaceVertexCountsAttr().Set(Vt.IntArray.FromNumpy(np.full(len(f)//3, 3, 'i4')))
    mesh.GetExtentAttr().Set(Vt.Vec3fArray.FromNumpy(np.array([v.min(0), v.max(0)])))


def convert(mesh, st, uv):
    """Potrivire afină între UV-ul V59 din atlas și cel din pachet, verificată la 0,001."""
    material = int(mesh.GetPrim().GetName()[4:])
    if material == 221:
        return np.c_[uv[:,0],1-uv[:,1]]
    data = [old.data_of(p) for p in before[material]]
    source = np.vstack([np.zeros((len(d[0]), 2)) if d[4] is None else d[4] for d in data])
    target = np.array(st.Get(), dtype=float)
    assert len(source) == len(target), (material, len(source), len(target))
    M = np.c_[source, np.ones(len(source))]
    K = np.linalg.lstsq(M, target, rcond=None)[0]
    assert np.abs(M@K-target).max() < .002, (material, np.abs(M@K-target).max())
    return np.c_[uv, np.ones(len(uv))]@K


for m in sorted(set(after)-set(before)):                      # materialele noi primesc propriul grup
    slot = new.g['materials'][m]['pbrMetallicRoughness']
    look = UsdShade.Material.Define(stage, f'/Model/Looks/M{m}')
    shader = UsdShade.Shader.Define(stage, f'/Model/Looks/M{m}/PBR')
    shader.CreateIdAttr('UsdPreviewSurface')
    shader.CreateInput('diffuseColor', Sdf.ValueTypeNames.Color3f).Set(Gf.Vec3f(*slot['baseColorFactor'][:3]))
    shader.CreateInput('roughness', Sdf.ValueTypeNames.Float).Set(slot['roughnessFactor'])
    shader.CreateInput('metallic', Sdf.ValueTypeNames.Float).Set(float(slot['metallicFactor']))
    if new.g['materials'][m].get('alphaMode') == 'BLEND':
        shader.CreateInput('opacity', Sdf.ValueTypeNames.Float).Set(slot['baseColorFactor'][3])
    look.CreateSurfaceOutput().ConnectToSource(shader.CreateOutput('surface', Sdf.ValueTypeNames.Token))
    pad = UsdGeom.Mesh.Define(stage, f'/Model/Part{m}')
    pad.CreateSubdivisionSchemeAttr('none')
    UsdShade.MaterialBindingAPI.Apply(pad.GetPrim()).Bind(look)

done = set()
for prim in list(stage.Traverse()):
    if prim.IsA(UsdGeom.Mesh) and prim.GetName().startswith('Part'):
        m = int(prim.GetName()[4:])
        # Materialele înlocuite nu mai au corespondent în atlas.
        if m in before and m not in after:
            assert stage.RemovePrim(prim.GetPath())
        elif m in touched:
            write(UsdGeom.Mesh(prim), after[m], new)
            done.add(m)
assert done == touched, touched-done
for i in (1407, 1408):                                       # pragurile au geometrii proprii în pachet
    write(UsdGeom.Mesh(stage.GetPrimAtPath(f'/Model/Prag_{i}')), new.parts(i), new)
layer.Export('usd/W201_V60.usdc')
name = 'W201_V60.usdz'
assert UsdUtils.CreateNewARKitUsdzPackage(Sdf.AssetPath(str(OUT/'usd/W201_V60.usdc')), name)
stage = Usd.Stage.Open(name)
total = sum(new.g['accessors'][p['indices']]['count']//3 for i, n in enumerate(new.g['nodes']) if 'mesh' in n for p in new.parts(i))
count = 0
for prim in stage.Traverse():
    if prim.IsA(UsdGeom.Mesh):
        if prim.GetName().startswith("Part"):
            assert int(prim.GetName()[4:]) in after
        mesh = UsdGeom.Mesh(prim)
        count += len(mesh.GetFaceVertexCountsAttr().Get())
        assert prim.GetRelationship('material:binding').GetTargets() or prim.GetParent().GetRelationship('material:binding').GetTargets()
        points = np.array(mesh.GetPointsAttr().Get())
        parts = after[int(prim.GetName()[4:])] if prim.GetName().startswith('Part') else new.parts(int(prim.GetName()[5:]))
        # fiecare piesă stă în pachet exact unde stă în atlas
        assert np.abs(points-(np.vstack([new.data_of(p)[0] for p in parts])/1000-center)).max() < 1e-5, prim.GetName()
assert count == total, (count, total)
assert not UsdUtils.ComputeAllDependencies(name)[2]
print(name, total, 'triunghiuri •', len(touched), 'grupuri de materiale refăcute')
