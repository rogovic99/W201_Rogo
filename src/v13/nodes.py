from base import *
info=json.load(open('parts.json',encoding='utf8'));names={int(i):x for i,x in info['names'].items()};tags={int(i):x for i,x in info['tags'].items()}
def extend(g,d):
 root=g['nodes'][829];reg=next(x for x in d['registry'] if x['name']==root['name'])
 for i,name in names.items():
  ix=len(root['children'])
  if i==len(g['nodes']):
   g['nodes'].append(dict(name=root['name']+' · '+str(ix)+' '+name,mesh=len(g['meshes']),extras=dict(denumire=name,deplasare_sub={'chain':[-.28,0,0],'crank':[0,0,-.17],'rod':[0,.15,0],'piston':[0,0,.33],'case':[0,0,-.2],'head':[0,0,.23]}[tags[i]])))
   root['children'].append(i);g['meshes'].append(dict(primitives=[]))
  assert g['nodes'][i]['extras']['denumire']==name
  reg['subs'].append(dict(name=name,pos=[]));d['geo9'][root['name']].append([])
