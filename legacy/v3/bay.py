col=b.data.collections['Caroserie']
key='Capotă'
surf(lambda u,v:Vector(lid(-2.039+1.031*u,1.76*v-.88))-Vector((0,0,.022)),seat,19,24)
for s,n in sides:
 for t in [0,1]:
  pipe([Vector(lid(-2.083+1.104*u,s*(.933 if t else (.247+.61*u))))-Vector((0,0,.027)) for u in seq(14)],.015,trim)
 key='Pasaj interior față '+n
 surf(lambda u,v:(-2.057+u*1.155,s*(.704+.037*v),mix(.402,belt(-2.057+u*1.155)-.045,v)),trim)
 surf(lambda u,v:(-2.051+u*1.15,s*(.713-.277*v),.416),trim)
 box(-1.361,s*.568,.681,.388,.284,.067,trim,.028)
 for z,r,c in [(.712,.113,trim),(.733,.092,black),(.755,.043,metal),(.763,.016,chrome)]:
  rod((-1.371,s*.548,z),(-1.371,s*.548,z+.019),r,c,28)
 key='Capotă'
part('Traversă superioară radiator',-.46,0,.31)
box(-2.014,0,.758,.095,1.437,.039,paint,.011)
for s,n in sides:
 box(-2.013,s*.483,.627,.041,.046,.254,trim)
 for j in range(4):rod((-2.018,s*(.166+.15*j),.777),(-2.018,s*(.166+.15*j),.784),.011,metal,6)
part('Închizătoare capotă',-.53,0,.46)
box(-2.022,0,.776,.064,.139,.028,black)
box(-2.025,0,.788,.034,.064,.008,metal)
part('Panou sub parbriz',-.039,0,.274)
box(-.921,0,.824,.107,1.446,.053,trim)
for j in range(38):box(-.923,-.648+j*.035,.889,.078,.018,.006,black)
col=b.data.collections['Instalație electrică']
part('Claxoane',-.49,0,-.076)
for s,n in sides:
 rod((-2.091,s*.168,.668),(-2.031,s*.168,.668),.061,black,26)
 rod((-2.097,s*.168,.668),(-2.091,s*.168,.668),.044,metal,22)
col=b.data.collections['Motor și răcire']
part('Jojă de ulei',-.05,-.27,.69)
pipe([(-1.462,-.121,.346),(-1.558,-.186,.486),(-1.59,-.193,.758)],.006,metal)
pipe([(-1.59+.019*cos(t*tau),-.193,.777+.019*sin(t*tau)) for t in seq(18)],.006,red)
col=b.data.collections['Alimentare']
part('Retur injectoare',0,-.11,.65)
for x in xs[:-1]:
 pipe([(x,-.113,.764),(x+.023,-.138,.777),(x+.078,-.138,.777),(x+.103,-.113,.764)],.005,black)

