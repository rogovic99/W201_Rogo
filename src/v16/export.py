from base import *
from nodes import extend;extend(g,d)
import pickle,gzip
D,desc=pickle.load(open('delta','rb'))
def acc(v,idx=False):
 offset=len(buf);v=np.ascontiguousarray(v,'uint32' if idx else 'float32')
 g['bufferViews'].append(dict(buffer=0,byteOffset=offset,byteLength=v.nbytes,target=34963 if idx else 34962))
 buf.extend(v.tobytes());a=dict(bufferView=len(g['bufferViews'])-1,count=len(v),type='SCALAR' if idx else 'VEC3',componentType=5125 if idx else 5126)
 if not idx:a.update(min=v.min(0).tolist(),max=v.max(0).tolist())
 g['accessors'].append(a);return len(g['accessors'])-1
for i in desc:prim(i).clear()
out={}
for (i,m),L in D.items():
 vs=[];ns=[];fs=[];q=0
 for v,n,f in L:vs.append(v);ns.append(n);fs.append(f+q);q+=len(v)
 v=np.vstack(vs).astype('f');n=np.vstack(ns);f=np.vstack(fs).astype(int);assert np.isfinite(v).all() and f.max()<len(v)
 a,b0,c0=v[f].transpose(1,0,2);f=f[np.linalg.norm(np.cross(b0-a,c0-a),axis=1)>1.e-14]
 prim(i).append(dict(attributes=dict(POSITION=acc(v),NORMAL=acc(n)),indices=acc(f.ravel(),True),material=m))
 out.setdefault(g['nodes'][i]['name'],[]).append([g['materials'][m]['name'],v.tolist(),f.tolist()])
json.dump(out,gzip.open('model.gz','wt',compresslevel=1))
from selections import sets
meta=json.load(open('parts.json'));meta['sets']={n:{str(i):g['nodes'][i]['name']for i in ids}for n,ids in sets(g,meta).items()};json.dump(meta,open('parts.json','w'),ensure_ascii=False,indent=2)
pickle.dump((g,buf,desc),open('finaldata','wb'))
