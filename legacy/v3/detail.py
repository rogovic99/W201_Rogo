from mathutils import Matrix
def badge(word,y,z,size,x=2.153,c=chrome):
 font=b.data.curves.new('Inscripție','FONT');font.body=word;font.size=size;font.align_x='CENTER';font.align_y='CENTER';font.extrude=.002;font.bevel_depth=.0006;font.bevel_resolution=1;font.resolution_u=4
 ob=b.data.objects.new('Inscripție',font);col.objects.link(ob)
 b.context.view_layer.update()
 me=b.data.meshes.new_from_object(ob.evaluated_get(b.context.evaluated_depsgraph_get()))
 me.transform(Matrix(((0,0,1,x),(1,0,0,y),(0,1,0,z),(0,0,0,1))))
 ob2=b.data.objects.new(key,me);col.objects.link(ob2);objs.append((ob2,key,c));b.data.objects.remove(ob,do_unlink=True)
col=b.data.collections['Echipamente exterioare']
part('Inscripție 190 D',.83,-.2,.31);badge('190 D',-.521,.863,.069)
part('Inscripție 2.5',.83,.21,.31);badge('2.5',.556,.863,.069)
part('Stea portbagaj',.87,0,.4)
ring((2.154,0,.859),0,[(0,.04),(.003,.043),(0,.046)],chrome)
for j in range(3):rod((2.157,0,.859),(2.157,.041*sin(j*tau/3),.859+.041*cos(j*tau/3)),.003,chrome,8)
part('Plăcuță expoziție față',-.99,0,-.04)
box(-2.234,0,.37,.012,.498,.102,black)
for y in [-.201,.201]:rod((-2.245,y,.37),(-2.238,y,.37),.006,metal,8)
old=key;key='Suport număr spate';badge('W 201',0,.681,.083,2.19,black);key=old
badge('W 201',0,.37,.083,-2.246,alloy)
for v in objs[-1][0].data.vertices:v.co.y*=-1
part('Clapetă rezervor',.14,.91,.17)
def fueldoor(t):
 y=.823
 x=1.727+.093*math.copysign(abs(cos(t))**.35,cos(t));z=.755+.063*math.copysign(abs(sin(t))**.35,sin(t))
 return x,flank(x,z)+.002,z
pipe([fueldoor(t*tau) for t in seq(48)],.003,ink)
mesh([fueldoor(t*tau) for t in seq(48)[:-1]],[list(range(48))],paint)
part('Antenă radio',.22,-.32,.68)
rod((1.725,-.729,.941),(1.736,-.729,.98),.016,black)
rod((1.736,-.729,.98),(1.78,-.729,1.187),.004,metal)
col=b.data.collections['Caroserie']
for s,n in sides:
 for x,a in ax:
  part('Pasaj interior '+a+' '+n,0,.33*s,.125)
  surf(lambda t,u:(x-.355*cos(pi*t),s*(.533+.22*u),.292+.389*sin(pi*t)),ink,28,2)
  grid([[(x-.354*cos(pi*t),s*.537,.228+u*(.067+.39*sin(pi*t))) for t in seq(28)] for u in [0,1]],black)
 for z,k in [(.37,'jos'),(.735,'sus')]:
  part('Balama ușă față '+n+' '+k,-.1,s*.52,.06)
  box(-.892,s*.765,z,.084,.057,.044,metal);rod((-.89,s*.774,z-.036),(-.89,s*.774,z+.036),.016,alloy)
 part('Lonjeron '+n,0,s*.16,-.16)
 pipe([(-2.05,s*.418,.415),(-1.805,s*.384,.369),(-1.021,s*.37,.351),(-.74,s*.402,.228),(.81,s*.408,.228),(1.25,s*.393,.464),(1.661,s*.416,.433),(2.085,s*.462,.405)],.059,trim,6)
part('Podea portbagaj',.26,0,-.31)
box(1.812,0,.421,.635,1.234,.053,trim)
part('Cuvă roată de rezervă',.48,0,-.52)
ring((1.764,-.146,0),2,[(.239,0),(.239,.26),(.256,.296),(.406,.314),(.41,.303),(.263,.277),(.25,0)],trim)
col=b.data.collections['Alimentare']
part('Gât de umplere rezervor',.25,.56,.14)
pipe([(1.314,.476,.659),(1.403,.492,.736),(1.642,.569,.755),(1.723,.739,.76),(1.723,.808,.76)],.032,metal,12)
part('Sondă nivel combustibil',.31,0,.51);rod((1.218,0,.576),(1.218,0,.885),.028,alloy)
rod((1.218,0,.88),(1.218,0,.906),.043,metal,6)
group('Direcție')
part('Coloană de direcție',-.04,-.23,-.09)
rod((-.65,-.378,.732),(-1.081,-.402,.434),.021,metal)
part('Casetă de direcție',-.03,-.43,-.23)
box(-1.076,-.407,.386,.181,.137,.172,metal,.045)
rod((-1.076,-.407,.256),(-1.076,-.407,.402),.042,black)
part('Bară centrală de direcție',-.045,0,-.43)
pipe([(-1.072,-.413,.268),(-1.113,-.318,.245),(-1.115,.318,.245),(-1.072,.413,.268)],.018,metal)
for s,n in sides:
 part('Bieletă de direcție '+n,-.15,s*.31,-.34)
 rod((-1.111,s*.304,.248),(-1.23,s*.587,.319),.015,metal)
 for x,y,z in [(-1.111,.304,.248),(-1.23,.587,.319)]:rod((x,s*y,z-.023),(x,s*y,z+.02),.027,black)
part('Amortizor direcție',.1,0,-.36)
rod((-1.172,-.235,.208),(-1.15,.167,.214),.022,black)
rod((-1.15,.167,.214),(-1.145,.268,.216),.011,alloy)
col=b.data.collections['Frâne și suspensie']
part('Servofrână',0,-.53,.39);rod((-.979,-.389,.626),(-.907,-.389,.626),.116,black,36)
part('Cilindru principal de frână',-.09,-.64,.52)
rod((-1.177,-.389,.626),(-.965,-.389,.626),.033,alloy)
part('Rezervor lichid de frână',-.11,-.62,.69)
box(-1.099,-.389,.711,.15,.082,.103,'cbc6ab',.025)
rod((-1.119,-.389,.762),(-1.119,-.389,.783),.029,black)
part('Bloc hidraulic ABS',-.24,-.66,.25)
box(-1.754,-.558,.586,.143,.163,.126,alloy,.013);rod((-1.743,-.555,.642),(-1.743,-.555,.743),.054,black)
for j in range(4):pipe([(-1.79+.026*j,-.622,.606),(-1.79+.026*j,-.646,.717),(-1.79+.026*j,-.681,.724),(-1.771+.026*j,-.701,.644),(-1.722+.026*j,-.698,.541)],.005,metal)
col=b.data.collections['Motor și răcire']
part('Arbore cotit',0,0,-.12)
rod((-1.607,0,.403),(-1.011,0,.403),.029,metal)
for i,x in enumerate(xs):
 y=.041*sin(i*2*tau/5);z=.403+.041*cos(i*2*tau/5)
 for s in [-1,1]:rod((x+s*.031,0,.403),(x+s*.031,y,z),.033,metal)
 rod((x-.037,y,z),(x+.037,y,z),.021,alloy)
 part('Bielă '+str(i+1),0,-.23,.12)
 rod((x,y,z),(x,0,.515+z-.403),.014,alloy)
 rod((x-.021,y,z),(x+.021,y,z),.029,metal)
 part('Piston '+str(i+1),0,.12,.324)
 h=.515+z-.403
 rod((x,0,h-.024),(x,0,h+.033),.042,alloy,32)
 for j in range(3):rod((x,0,h+.008+j*.008),(x,0,h+.011+j*.008),.0426,ink,32)
 rod((x-.044,0,h),(x+.044,0,h),.009,metal)
 key='Arbore cotit'
part('Arbore cu came',.12,0,.59)
rod((-1.591,0,.737),(-1.029,0,.737),.016,metal)
for j,x in enumerate(xs):
 for k in [-1,1]:
  y=.009*cos(j*2.51+k);z=.737+.009*sin(j*2.51+k)
  rod((x+k*.021-.009,y,z),(x+k*.021+.009,y,z),.023,alloy)
part('Lanț de distribuție',-.26,0,.26)
for z,r in [(.737,.056),(.403,.028)]:rod((-1.614,0,z),(-1.59,0,z),r,metal,26)
pipe([(-1.609,.056*cos(t*pi),.737+.056*sin(t*pi)) for t in seq(19)]+[(-1.609,-.028*cos(t*pi),.403-.028*sin(t*pi)) for t in seq(19)]+[(-1.609,.056,.737)],.008,black)
