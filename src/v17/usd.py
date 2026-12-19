"""Înlocuiește doar grupurile de materiale ale profilelor, panourilor, vopselei 355, căptușelii și cauciucului (garniturile farurilor) în pachetul V16."""
import os
import zipfile
import numpy as np
from pxr import Usd, UsdGeom, UsdUtils, Sdf, Vt
from atlas import Atlas, BASE, OUT

atlas = Atlas(OUT/'W201_V17.html')
os.chdir(OUT)
with zipfile.ZipFile(BASE/'W201_V16.usdz') as source:
    source.extractall('usd')
stage = Usd.Stage.Open('usd/W201_V16.usdc')
layer = stage.GetRootLayer()
layer.documentation = layer.documentation.replace('V16', 'V17')
groups = {185: [], 22: [], 177: [], 178: [], 15: [], 135: [], 14: []}
total = 0
for i, node in enumerate(atlas.g['nodes']):
    if 'mesh' in node:
        for p in atlas.parts(i):
            total += atlas.g['accessors'][p['indices']]['count']//3
            if i < 1407 and p['material'] in groups:
                groups[p['material']].append(p)

points = np.vstack([atlas.read(p['attributes']['POSITION'])
                    for i, node in enumerate(atlas.g['nodes']) if 'mesh' in node
                    for p in atlas.parts(i)])
center = (points.min(0)+points.max(0))/2
center[1] = points[:,1].min()
def write_mesh(mesh, parts):
    vertices, normals, faces = [], [], []
    offset = 0
    for p in parts:
        v, f = atlas.mesh(p)
        n = atlas.read(p['attributes']['NORMAL']).astype('f')
        n /= np.maximum(1e-9, np.linalg.norm(n, axis=1, keepdims=True))
        vertices.append(v)
        normals.append(n)
        faces.append(f.ravel().astype('i')+offset)
        offset += len(v)
    # Reperul global este identic cu V16, calculat din toate componentele.
    v = np.vstack(vertices) - center
    f = np.concatenate(faces)
    assert not UsdGeom.PrimvarsAPI(mesh).GetPrimvar('st')
    mesh.GetPointsAttr().Set(Vt.Vec3fArray.FromNumpy(v))
    mesh.GetNormalsAttr().Set(Vt.Vec3fArray.FromNumpy(np.vstack(normals)))
    mesh.GetFaceVertexIndicesAttr().Set(Vt.IntArray.FromNumpy(f))
    mesh.GetFaceVertexCountsAttr().Set(Vt.IntArray.FromNumpy(np.full(len(f)//3, 3, 'i')))
    mesh.GetExtentAttr().Set(Vt.Vec3fArray.FromNumpy(np.array([v.min(0), v.max(0)])))


for obj in list(stage.Traverse()):
    if not obj.IsA(UsdGeom.Mesh):
        continue
    material = int(obj.GetName()[4:])
    if material in groups:
        write_mesh(UsdGeom.Mesh(obj), groups.pop(material))
assert not groups
for i in (1407, 1408):
    path = Sdf.Path(f'/Model/Prag_{i}')
    if not Sdf.CopySpec(layer, Sdf.Path('/Model/Part22'), layer, path):
        raise RuntimeError('Nu s-a putut copia materialul pragului')
    mesh = UsdGeom.Mesh.Get(stage, path)
    mesh.GetPrim().SetDisplayName(atlas.g['nodes'][i]['name'])
    write_mesh(mesh, atlas.parts(i))
layer.Export('usd/W201_V17.usdc')
name = 'W201_V17.usdz'
assert UsdUtils.CreateNewARKitUsdzPackage(Sdf.AssetPath(str(OUT/'usd/W201_V17.usdc')), name)
stage = Usd.Stage.Open(name)
for i in (1407, 1408):
    mesh = UsdGeom.Mesh.Get(stage, f'/Model/Prag_{i}')
    assert mesh and mesh.GetPrim().GetRelationship('material:binding').GetTargets()
    assert np.allclose(mesh.GetPointsAttr().Get(), atlas.mesh(atlas.parts(i)[0])[0]-center)
assert sum(len(UsdGeom.Mesh(p).GetFaceVertexCountsAttr().Get())
           for p in stage.Traverse() if p.IsA(UsdGeom.Mesh)) == total
assert not UsdUtils.ComputeAllDependencies(name)[2]
print(name, total)
