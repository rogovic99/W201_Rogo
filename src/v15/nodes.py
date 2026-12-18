from base import *
info=json.load(open('parts.json',encoding='utf8'));names={int(i):x for i,x in info['names'].items()};tags={int(i):x for i,x in info['tags'].items()}
def parent(i):return {'alt':7,'servo':402,'rad':977}.get(tags[i],829)
def extend(g,d):
 for i,name in names.items():
  root=g['nodes'][parent(i)];reg=next(x for x in d['registry'] if x['name']==root['name'])
  ix=len(root['children'])
  if i==len(g['nodes']):
   g['nodes'].append(dict(name=root['name']+' · '+str(ix)+' '+name,mesh=len(g['meshes']),extras=dict(denumire=name,deplasare_sub=[-.23,.06,0])))
   root['children'].append(i);g['meshes'].append(dict(primitives=[]))
  assert g['nodes'][i]['extras']['denumire']==name
  reg['subs'].append(dict(name=name,pos=[]));d['geo9'][root['name']].append([])
