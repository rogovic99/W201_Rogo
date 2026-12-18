"""Înlocuiește doar grupurile de materiale ale profilelor în pachetul V16."""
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
groups = {177: [], 178: []}
total = 0
for i, node in enumerate(atlas.g['nodes']):
    if 'mesh' in node:
        for p in atlas.parts(i):
            total += atlas.g['accessors'][p['indices']]['count']//3
            if p['material'] in groups:
                groups[p['material']].append(p)

points = np.vstack([atlas.read(p['attributes']['POSITION'])
                    for i, node in enumerate(atlas.g['nodes']) if 'mesh' in node
                    for p in atlas.parts(i)])
center = (points.min(0)+points.max(0))/2
center[1] = points[:,1].min()
for obj in stage.Traverse():
    if not obj.IsA(UsdGeom.Mesh):
        continue
    material = int(obj.GetName()[4:])
    if material not in groups:
        continue
    mesh = UsdGeom.Mesh(obj)
    vertices, normals, faces = [], [], []
    offset = 0
    for p in groups.pop(material):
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
assert not groups
layer.Export('usd/W201_V17.usdc')
name = 'W201_V17.usdz'
assert UsdUtils.CreateNewARKitUsdzPackage(Sdf.AssetPath(str(OUT/'usd/W201_V17.usdc')), name)
stage = Usd.Stage.Open(name)
assert sum(len(UsdGeom.Mesh(p).GetFaceVertexCountsAttr().Get())
           for p in stage.Traverse() if p.IsA(UsdGeom.Mesh)) == total
assert not UsdUtils.ComputeAllDependencies(name)[2]
print(name, total)
