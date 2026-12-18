def sets(g,info):
 def group(*args):return {j for i in args for j in g['nodes'][i]['children']}
 def added(root,*args):return {int(i)for i,k in info['parents'].items()if k==root and info['tags'][i]in args}
 hub={681,682,683,1064}|added(684,'hub')
 rearhub={217}|added(231,'rearhub')
 front=group(591)|hub
 rear=group(606)|rearhub
 park={602,605}|added(606,'park')
 return dict(FranaFata=front,FranaSpate=rear,Butuc=hub-{max(hub)},Parcare=park,Directie=group(184)|set(range(385,395)),SuspensieFata=group(41,684,591)|{1062,1063,1064},SuspensieSpate=group(57,231,606),Rulment=rearhub-{217},Amortizor=group(57)-{52,53})
