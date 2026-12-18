sides=[(-1,'stânga'),(1,'dreapta')]
ax=[(-1.3325,'față'),(1.3325,'spate')]
tau=2*pi
ink='10141a'; alloy='bac2c8'; seat='343f49'
def seq(n):return [i/n for i in range(n+1)]
def mix(a,b,t):return a+(b-a)*t
def curve(a,b,t):return tuple(mix(x,y,t) for x,y in zip(a,b))
def grid(rows,c,smooth=True):
 w=len(rows[0]);f=[]
 for j in range(len(rows)-1):
  for i in range(w-1):
   a=i+j*w;f.append((a,a+1,a+w+1,a+w))
 mesh(sum(rows,[]),f,c)
 if smooth:
  for f in objs[-1][0].data.polygons:f.use_smooth=True
def surf(fn,c,m=18,n=12):grid([[fn(u,v) for u in seq(m)] for v in seq(n)],c)
def pipe(pts,r,c,N=8):
 pts=list(map(Vector,pts));rows=[];u=None
 for i,p in enumerate(pts):
  d=(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized()
  if u==None:u=d.orthogonal()
  v=d.cross(u).normalized();u=v.cross(d).normalized()
  rows.append([p+r*(u*cos(t*tau)+v*sin(t*tau)) for t in seq(N)])
 grid(rows,c)
def ring(center,axis,profile,c,N=48):
 def point(y,r,t):
  a,b=r*cos(t*tau),r*sin(t*tau)
  return Vector(center)+Vector([(y,a,b),(a,y,b),(a,b,y)][axis])
 grid([[point(y,r,t) for t in seq(N)] for y,r in profile],c)
def border(fn,r,c):
 for a in [0,1]:
  pipe([fn(t,a) for t in seq(14)],r,c);pipe([fn(a,t) for t in seq(12)],r,c)
def interp(x,pts):
 for (a,y),(d,z) in zip(pts,pts[1:]):
  if x<=d:return mix(y,z,max(0,(x-a)/(d-a)))
 return pts[-1][1]
def width(x):return .832-.019*(x/2.16)**2-.032*max(0,(abs(x)-1.75)/.4)**2
def belt(x):return interp(x,[(-2.14,.751),(-1.96,.79),(-1.3,.843),(-.91,.866),(.18,.887),(1.2,.917),(1.51,.928),(2.14,.902)])
def flank(x,z):return width(x)+interp(z,[(.17,-.053),(.47,.007),(.574,.012),(.637,.012),(.665,.011),(.682,.009),(.688,.008),(.696,.006),(.710,.004),(.75,.002),(.85,-.006),(.94,-.027)])
def lid(x,t):
 w=width(x)-.098
 return x,t*w,belt(x)+.034+.029*(1-t*t)+.006*math.exp(-((abs(t)-(.508+.22*(x+2.125)/1.19))/.042)**2)
group('Caroserie')
for l,r,n,d in [(-2.125,-.935,'Capotă',-1),(1.444,2.132,'Capac portbagaj',1)]:
 part(n,.28*d,0,.73)
 fn=lambda u,v:lid(mix(l,r,u),2*v-1)
 surf(fn,paint,23,56);border(fn,.004,ink)
 for end in [0,1]:
  surf(lambda u,v:Vector(fn(end,u))-Vector((0,0,.045*v)),paint,32,1)
 for s,nm in sides:
  part('Balama '+n.lower()+' '+nm,.18*d,s*.09,.32)
  x=r if d<0 else l;pipe([(x+d*.07,s*.535,belt(x)),(x,s*.535,belt(x)-.027),(x+d*.11,s*.535,belt(x)-.124)],.014,metal)
part('Panou frontal',-.47)
box(-2.06,0,.51,.12,1.52,.118,paint,.032)
part('Panou spate',.56)
box(2.078,0,.687,.123,1.563,.439,paint,.046)
box(2.103,0,.866,.089,1.501,.143,paint,.021)
def roof(u,v):
 t=2*v-1
 return mix(-.295,.887,u)+(.044-.08*u)*t*t,t*(.652+.018*sin(u*pi)),1.345+.037*sin(u*pi)+.008*u-.016*t*t-.017*t**8
part('Plafon',0,0,.84)
surf(roof,paint,28,30)
for k in [0,1]:
 surf(lambda u,v:Vector(roof(u,k))-Vector((0,0,.034*v)),paint,28,2)
 pipe([roof(u,k) for u in seq(26)],.008,black)
for s,n in sides:
 for l,r,label,dx in [(-2.12,-.899,'Aripă față',-.23),(-.894,.128,'Ușă față',-.06),(.134,.959,'Ușă spate',.06),(.965,2.134,'Aripă spate',.22)]:
  part(label+' '+n,dx,s*.68,.04)
  door='Ușă' in label
  def low(x):
   d=abs(abs(x)-1.3325)
   return .184 if d>.346001 else .303+.352*math.sqrt(max(0,1-(d/.346)**2))
  def pt(x,z):return (x,s*flank(x,z),z)
  xx=[mix(l,r,t) for t in seq(16)]
  if not door:
   cx=1.3325 if l>0 else -1.3325
   xx+= [cx-.346*cos(pi*t) for t in seq(42)]+[cx-.3464,cx+.3464]
  xx=sorted(set(round(q,6) for q in xx))
  grid([[pt(x,mix(low(x),belt(x),u)) for x in xx] for u in seq(26)],paint)
  pipe([(x,s*(flank(x,.748+.011*x)+.001),.748+.011*x) for x in xx],.0035,paint)
  def shoulder(x,u):
   return x,s*mix(flank(x,belt(x)),width(x)-.098,sin(u*pi/2)**1.7),belt(x)+.034*sin(u*pi/2)
  grid([[shoulder(x,t) for x in xx] for t in seq(7)],paint)
  for x in [l,r]:pipe([pt(x,mix(.18,belt(x),t)) for t in seq(30)]+[shoulder(x,t) for t in seq(6)[1:]],.0033,ink)
  if not door:
   arch=[(cx-.346,.18)]+[(cx-.346*cos(pi*t),.303+.352*sin(pi*t)) for t in seq(38)]+[(cx+.346,.18)]
   grid([[(x,s*(flank(x,z)+dy),z) for x,z in arch] for dy in [-.12,.003]],black)
   pipe([pt(x,z) for x,z in arch],.012,paint)
  else:
   x=r-.153;z=belt(x)-.079;y=s*flank(x,z)
   part('Mâner '+label.lower()+' '+n,dx,s*.99,.09)
   box(x,y,z,.192,.019,.058,ink,.009);box(x,y+s*.019,z,.178,.035,.027,black,.012)
   box(x,y+s*.036,z+.009,.148,.005,.006,alloy)
   rod((x+.067,y+s*.035,z),(x+.067,y+s*.04,z),.009,chrome)
  part('Bandou '+label.lower()+' '+n,dx,s*.91,-.08)
  limits=[(l,r)] if door else [(l,cx-.356),(cx+.356,r)]
  for a,h in limits:
   profile=[(.177,-.014),(.197,.009),(.225,.016),(.298,.021),(.407,.022),(.441,.021),(.468,.017),(.479,.013),(.49,-.004)]
   grid([[(x,s*(flank(x,z)+q),z) for x in [mix(a,h,t) for t in seq(10)]] for z,q in profile],trim)
   for z,c,rad in [(.492,ink,.006),(.481,chrome,.005),(.218,black,.006)]:
    pipe([(x,s*(flank(x,z)+.014),z) for x in [mix(a,h,t) for t in seq(10)]],rad,c)
 part('Prag '+n,0,s*.43,-.23);box(0,s*.755,.181,1.97,.112,.072,trim,.021)
 for cx in [-.76,.827]:
  box(cx,s*.833,.228,.062,.012,.056,ink,.005)
  box(cx,s*.84,.228,.055,.006,.049,trim,.004)
 part('Montant spate '+n,.23,s*.46,.46)
 surf(lambda u,v:(mix(mix(.91,1.463,u),mix(.727,.853,u),v),s*(mix(.794,.65,v)+.013*sin(pi*v)),mix(.94,1.337,v)),paint,15,12)
 part('Ramă laterală '+n,0,s*.5,.39)
 for a,d,r,c in [((-.911,.788,.891),(-.25,.653,1.318),.024,paint),((.13,.797,.918),(.157,.668,1.341),.039,ink),((.953,.788,.944),(.738,.651,1.327),.025,paint)]:
  pipe([(x,s*(y+.013*sin(t*pi)),z) for t in seq(16) for x,y,z in [curve(a,d,t)]],r,c,12)
 pipe([(x,s*.802,belt(x)+.028) for x in [mix(-.911,.976,t) for t in seq(18)]],.013,black)
 pipe([(x,s*.813,belt(x)+.031) for x in [mix(-.911,.976,t) for t in seq(18)]],.004,chrome)
group('Geamuri')
for end,label in [(0,'Parbriz'),(1,'Lunetă')]:
 part(label,.34 if end else -.34,0,.53)
 def screen(u,v):
  t=u*2-1
  return curve(((1.46-.042*t*t if end else -.943+.045*t*t),t*.783,(.988 if end else .928)-.033*t*t),roof(end,u),v)
 surf(screen,glass,32,16);border(screen,.015,ink);border(screen,.006,alloy)
 if end:
  for j in range(1,14):pipe([screen(.05+.9*t,j/15) for t in seq(16)],.00085,'695a4c',5)
for s,n in sides:
 for a,l,r,L,R in [('față',-.884,.124,-.253,.154),('spate',.14,.961,.162,.757)]:
  part('Geam '+a+' '+n,0,s*.79,.51)
  def window(u,v):
   x=mix(l,r,u);X=mix(L,R,u)
   return mix(x,X,v),s*(mix(.798,.656+.014*sin((X+.25)*pi/1.1),v)+.013*sin(pi*v)),mix(belt(x)+.036,1.305+.037*sin((X+.25)*pi/1.1),v)
  surf(window,glass);border(window,.015,ink);pipe([Vector(window(t,1))+Vector((0,s*.012,.004)) for t in seq(26)],.005,chrome)
  if a=='spate':pipe([window(.628+.342*t,t) for t in seq(15)],.012,black)
group('Echipamente exterioare')
part('Ștergător monobraț',-.1,0,.42)
rod((-.938,0,.93),(-.91,0,.969),.051,black)
pipe([(-.918,0,.963),(-.862,-.18,.997),(-.835,-.376,1.015)],.011,ink)
pipe([(-.856+.05*t*t,-.684*t,1.002-.025*t*t) for t in seq(18)],.009,black)
for d,a in [(-1,'față'),(1,'spate')]:
 part('Bară '+a,d*.78)
 path=[(1.72,.824,0,1),(1.96,.818,0,1)]+[(2.03+.132*sin(t*pi/2),.672+.14*cos(t*pi/2),sin(t*pi/2),cos(t*pi/2)) for t in seq(12)]
 path=path+[(2.172,0,1,0)]+[(x,-y,nx,-ny) for x,y,nx,ny in path[::-1]]
 def bumper(prof,c):grid([[(d*(x+q*nx),y+q*ny,z) for x,y,nx,ny in path] for z,q in prof],c)
 bumper([(.177,-.081),(.189,-.011),(.215,.012),(.267,.014),(.325,.029),(.43,.025),(.493,.009),(.51,-.015),(.515,-.111)],trim)
 part('Bandă protecție bară '+a,d*.98)
 bumper([(.359,.027),(.364,.044),(.379,.051),(.44,.051),(.452,.043),(.459,.01)],black)
 bumper([(.348,.03),(.355,.032)],alloy)
 if d<0:box(d*2.222,0,.371,.015,.529,.125,ink)
 if d<0:
  for z in [.23,.258,.286]:box(-2.197,0,z,.011,1.12,.017,ink)
  for y in [-.59,.59]:box(-2.194,y,.26,.02,.036,.091,trim)
 
for s,n in sides:
 part('Oglindă '+n,0,s*.97,.32)
 panel([(-.819,.806,.912),(-.644,.804,.916),(-.666,.758,1.043)],s,black,.044)
 box(-.67,s*.818,.972,.09,.102,.056,ink,.02)
 w=.197 if s<0 else .156
 box(-.643,s*(.817+w/2),1,.119,w,.125 if s<0 else .145,black,.039)
 part("Sticlă oglindă "+n,.13,s*1.14,.36)
 box(-.583,s*(.817+w/2),1,.008,w-.027,.088 if s<0 else .105,'8eacbb')
 part('Far '+n,-.78,s*.36,.16)
 def lens(u,v,h=.0):
  y=.291+.387*u
  return -2.153+.038*u*u+.018*v-h,s*y,.548+.192*v-.005*u
 surf(lens,'c5c6b8');border(lens,.009,ink)
 part('Sticlă far '+n,-.99,s*.38,.18)
 surf(lambda u,v:lens(u,v,.0015),'c4d2d6',24,8)
 for i in range(52):
  u=i/52
  pipe([lens(u,.04+t*(.92 if u<.398 else .22+.66*(i%3==0)),.003) for t in seq(3)],.00125,'eef4f1' if i%3 else '99a4a8',5)
 for j in [.15,.51,.85]:pipe([lens(t,j,.004) for t in seq(9)],.0018,metal,5)
 pipe([lens(.405,t,.004) for t in seq(5)],.004,metal)
 key='Far '+n
 box(-2.058,s*.48,.646,.051,.412,.19,black,.014)
 part('Semnalizator '+n,-.64,s*.57,.13)
 def corner(u,v):return (-2.14+.14*(1-cos(u*pi/2))+.008*v-.046*sin(pi*u),s*(.683+.134*sin(u*pi/2)),.546+.188*v)
 surf(corner,amber);border(corner,.005,black)
 surf(lambda u,v:curve(corner(u,1),(-2.086+.093*u,s*(.684+.096*u),.789+.005*u),v),paint,16,3)
 for j in range(7):pipe([corner(t,(j+.5)/7) for t in seq(20)],.0026,'ffb355',6)
 box(-2.084,s*.48,.766,.102,.46,.044,paint,.016)
 part('Ornament sub far '+n,-.81,s*.43,-.16)
 box(-2.098,s*.494,.522,.092,.458,.045,paint,.012)
 part('Stop '+n,.8,s*.37,.13)
 box(2.128,s*.528,.679,.069,.514,.223,ink,.024)
  # Lens ribs
 part('Dispersor stop '+n,.976,s*.42,.16)
 for i,c in enumerate([red,red,'e6ddc8',red,amber]):
  z=.59+i*.042
  box(2.159,s*.531,z,.06,.504,.041,c,.009)
  box(2.19,s*.531,z+.006,.009,.489,.006,'f06646' if c==red else c)
  box(2.188,s*.531,z-.014,.006,.492,.006,'621918' if c==red else '573831')
  if i==2:box(2.194,s*.616,z,.008,.329,.038,red,.004)
  box(2.106,s*.794,z,.129,.034,.039,c if i!=2 else red)
  pipe([(2.18,s*.766,z),(2.179,s*.782,z),(2.167,s*.794,z),(2.146,s*.795,z)],.019,c if i!=2 else red,12)
part('Suport număr spate',.78)
box(2.157,0,.682,.043,.561,.198,black);box(2.181,0,.682,.009,.49,.113,alloy)
part('Grilă radiator',-.87,0,.26)
def grille(u,v):
 y=(u*2-1)*(.285+.011*v)
 return -2.191+.109*abs(y)+.029*v,y,.505+.293*v+.011*(1-abs(u*2-1))
border(grille,.015,chrome)
part('Inserție grilă',-.94,0,.24)
surf(grille,ink,22,6)
for j in range(1,22):pipe([grille(t,j/22) for t in seq(8)],.0024,trim)
for j in range(1,35):pipe([grille(j/35,t) for t in seq(2)],.0025,trim,5)
part("Baghete grilă",-1.02,0,.25)
for j in [.25,.5,.75]:pipe([Vector(grille(t,j))-Vector((.008,0,0)) for t in seq(12)],.0045,chrome)
pipe([Vector(grille(.5,t))-Vector((.012,0,0)) for t in seq(3)],.008,chrome)
box(-2.126,0,.792,.092,.566,.031,paint,.013)
part('Emblemă',-.71,0,.63)
def star(i):return (-2.154,.037*cos(i),.86+.037*sin(i))
pipe([star(i*tau) for i in seq(48)],.0027,chrome)
for i in range(3):rod((-2.154,0,.86),star(pi/2+i*tau/3),.003,chrome,8)
rod((-2.154,0,.802),(-2.154,0,.826),.006,chrome)
rod((-2.154,0,.806),(-2.154,0,.815),.019,chrome)


