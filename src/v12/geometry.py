from base import *
from math import *
import manifold3d as md
from collections import defaultdict
M=md.Manifold
D=defaultdict(list);desc={};I=np.eye(3)
def lat(p,n=72):
 p=np.array(p,float)
 if np.sum(p[:,0]*np.roll(p[:,1],-1)-p[:,1]*np.roll(p[:,0],-1))<0:p=p[::-1]
 return M.revolve(md.CrossSection(p),n)
def c(x,y,a,b,r,n=32,r2=-1):return M.cylinder(b-a,r,r2,n).translate((x,y,a))
def box(o,d,r=3):
 r=min(r,min(d)*.48)
 return M.batch_hull([M.sphere(r,12).translate(np.array(o)+np.array([a,b,q])*(np.array(d)*.5-r))for a in(-1,1)for b in(-1,1)for q in(-1,1)])
def put(i,m,obj):
 assert obj.volume()>0 and 'No error'in str(obj.status()),i
 q=obj.calculate_normals(43).to_mesh64()
 add(i,m,q.vert_properties[:,:3],q.vert_properties[:,3:6],q.tri_verts)
def add(i,m,v,n,f):
 R=A@L
 D[i,m].append(((v@R.T+O+A@offset)*.001,n@R.T,f if np.linalg.det(R)>0 else f[:,::-1]))
X,Y,Z=I
O=offset=np.zeros(3);L=I[[0,2,1]]
V=lambda *args:np.array(args,float)
def unit(v):return v/np.linalg.norm(v)
def pose(obj,p,a=Z):
 a=unit(a);b=unit(np.cross(Y if abs(a[1])<.9 else Z,a))
 return obj.transform(np.stack([b,np.cross(a,b),a,p],1))
def rod(p,a,r,l,h,n=36):return pose(c(0,0,l,h,r,n),p,a)
def tube(p,a,r,s,l,h,n=36):return rod(p,a,r,l,h,n)-rod(p,a,s,l-1,h+1,n)
def hole(p,a,r,h=45):return rod(p,a,r,-h,h)
def hull(*objs):return M.batch_hull(list(objs))
def dot(p,r):return M.sphere(r,16).translate(p)
A=I
def frame(x,z,s=0):
 global L,O
 L=I[[0,2,1]]@np.array([[1,0,-s],[0,1,0],[s,0,1]])@np.diag([1/hypot(1,s),1,1/hypot(1,s)])
 O=V(x,z,0)
def names(i,ls):
 for k,t in enumerate(ls.split('|')):desc[i+k]=t
def circle(n,r,a=0):
 for j in range(n):
  t=a+j*2*pi/n;yield r*cos(t),r*sin(t)
def ring(i,m,p,a,profile,n=48):put(i,m,pose(lat(profile,n),p,a))
def shaft(i,m,p,a,l,h,r,t=1.2,n=36):
 ring(i,m,p,a,[(.05,l),(r-t,l),(r,l+t),(r,h-t),(r-t,h),(.05,h)],n)
def screw(i,p,a,l,h,r=5):
 put(i,3,rod(p,a,r,l,h)+rod(p,a,r*1.72,h,h+1.3)+rod(p,a,r*1.63,h+1,h+r*1.6,6))
def bar(p,q,r):return rod(p,unit(q-p),r,0,np.linalg.norm(q-p),16)
def pipe(i,m,pts,r):
 for p,q in zip(pts,pts[1:]):put(i,m,bar(p,q,r))
 for p in pts[1:-1]:put(i,m,dot(p,r))
def gear(i,p,a,n,r,w,bore,tw=10,taper=1,m=76):
 pts=[];mod=2*r/n
 for j in range(n):
  for f,k in [(-.5,-1.15),(-.37,-1.14),(-.30,-.45),(-.17,.82),(-.105,1),(.105,1),(.17,.82),(.30,-.45),(.37,-1.14)]:
   t=(j+f)*2*pi/n;pts.append([(r+k*mod)*cos(t),(r+k*mod)*sin(t)])
 g0=md.CrossSection(np.array(pts)).extrude(w,3,tw,(taper,taper))-c(0,0,-1,w+1,bore,44)
 put(i,m,pose(g0,p-a*w/2,a))
def boot(i,p,a,l,h,r,R,n):
 t=[(r-2,l),(r,l),(r,l+7)];w=(h-l-16)/n
 for j in range(n):
  b=l+7+j*w;u=r+(R-r)*(j+1)/n
  for f,d in [(0,-6),(.16,-4),(.38,2),(.52,2.4),(.68,1),(.94,-5)]:t.append((u+d,b+f*w))
 t.extend([(R,h-9),(R,h),(R-2,h),(R-3,h-10),(r-3,l+8)])
 ring(i,14,p,a,t)
 for z,v in [(l+1,r),(h-7,R)]:
  put(i,182,tube(p,a,v+1,v-.1,z,z+5))
  put(i,3,pose(box([v+1,0,z+2.5],[3,7,5],1),p,a))
def flange(i,p,a,phase):
 obj=rod(p,a,24,0,18)
 for y,z in circle(3,43,phase):
  q=p+Y*y+Z*z
  obj+=hull(rod(p,a,19,0,16),rod(q,a,13,0,12))
  obj-=hole(q,a,5.4)
 obj-=hole(p,a,12)
 put(i,3,obj)
names(17,'Flector față lobat cu șase manșoane metalice|Șuruburi în sensuri alternate cu piulițe și șaibe|Bucșă de centrare cu umăr și alezaj|Tub față cu gât sudat și flanșă trilobată|Inel de amortizare cu strat elastic|Piuliță hexagonală cu scaun conic|Manșon pliat al îmbinării culisante|Piste de rulment cu capace concentrice|Lagăr elastic profilat și bridă cu tălpi perforate|Șuruburi de prindere ale bridei|Tub spate cu două furci, cruce și cupe de rulment|Bucșă de centrare spate cu umăr|Flector spate lobat cu șase inserții|Șuruburi alternate și șaibe de reazem')
frame(-509,364,-46/1520)
for i,x in [(17,0),(29,1492)]:
 p=X*x;disc=M()
 pts=[p+Y*y+Z*z for y,z in circle(6,43)]
 for j,q in enumerate(pts):
  disc+=hull(rod(q,X,14,0,28),rod(pts[j-1],X,14,0,28))
 for j,q in enumerate(pts):
  disc-=hole(q,X,9)
  put(i,3,tube(q,X,9,5.3,-.4,28.4))
  a=X if j%2==0 else -X;u=q+X*14
  screw(i+1,u,a,-38,15);put(i+1,3,tube(u,a,9,5,-36,-27,6)+tube(u,a,10,5,-28,-26))
 put(i,14,disc)
 ring(19 if i==17 else 28,3,p,X,[(7,-8),(12,-8),(12,4),(14,6),(14,21),(11,24),(11,33),(7,33)])
flange(20,X*28,X,0);flange(27,X*1492,-X,pi/3)
ring(20,3,X*0,X,[(13,40),(24,40),(25,53),(31,68),(31,749),(27,761),(26,806),(19,806),(19,755),(28,746),(28,70),(13,51)])
for j in [69,747,1452,1004]:put(20 if j<800 else 27,3,tube(X*j,X,32,30,-2,2))
for m,l,h in [(14,31,42),(3,42,49)]:put(21,m,tube(X*354,X,h,l,-18,18))
put(22,3,tube(X*814,X,31,19,-9,12,6));boot(23,X*0,X,826,870,24,27,4)
for m,l,h in [(3,17,22),(182,22,28),(3,28,32),(14,32,43),(2,43,47)]:put(24 if h<=32 else 25,m,tube(X*887,X,h,l,-13,13))
for s in [-1,1]:
 q=V(887,76*s,65)
 b=box(q,[32,43,6])-hole(q,Z,6)
 b+=hull(box(q-Y*17*s,[32,6,6]),box(V(887,42*s,1),[30,6,9]))
 put(25,2,b);screw(26,q,-Z,-24,4)
put(27,3,rod(X*0,X,17,775,923)+rod(X*0,X,24,902,925))
for x,a,e in [(921,X,Y),(1003,-X,Z)]:
 for s in [-1,1]:
  q=X*962+e*s*29
  put(27,3,hull(rod(q,e,17,-6,6),rod(X*x+e*s*15,e,14,-7,7))-hole(q,e,11))
  put(27,182,rod(q,e,10.8,-7,7))
 put(27,3,rod(X*962,e,9,-25,25))
ring(27,3,X*0,X,[(14,992),(27,992),(31,1004),(31,1453),(24,1468),(24,1480),(14,1480),(28,1450),(28,1005)])
print('cardan',flush=True)
frame(1209,310)
for s,i in [(1,949),(-1,942)]:
 a=unit(Y*s-Z*.011)
 names(i,'Articulație homocinetică interior cu șase găuri și capac ambutisat|Trei plăci curbate și șase șuruburi cu locaș hexagonal|Burduf interior conic, pliuri și coliere|Ax cu umeri, corp exterior profilat și cap canelat|Burduf exterior cu coliere și închizători|Piuliță cu guler și teșire la capăt')
 cup=rod(X*0,a,50,160,197,64)+rod(X*0,a,43,197,204)
 for j,(x,z) in enumerate(circle(6,41)):
  p=X*x+V(0,0,z);cup-=hole(p+a*175,a,5)
  put(i+1,3,(rod(p,a,4.7,148,201)+rod(p,a,7.3,200,209))-rod(p,a,4.3,204,212,6))
  if j%2==0:
   x1,z1=list(circle(6,41))[j+1];q=X*x1+Z*z1
   plate=hull(rod(p,a,8.6,197,200),rod(q,a,8.6,197,200),rod(unit(p+q)*44,a,5,197,200))
   put(i+1,3,plate-hole(p+a*200,a,5)-hole(q+a*200,a,5)-rod(X*0,a,33,195,206))
 put(i,3,cup-rod(X*0,a,17,159,206))
 boot(i+2,X*0,-a,-284,-200,17,43,5)
 ring(i+3,3,X*0,a,[(.1,171),(16,171),(16,267),(14,292),(14,429),(16,444),(16,477),(25,487),(37,498),(41,502),(41,532),(39,537),(25,546),(18,550),(17,555),(17,632),(13,638),(13,667),(.1,667)])
 for x,z in circle(24,16.9):put(i+3,182,rod(X*x+Z*z,a,1.3,556,630,8))
 boot(i+4,X*0,a,429,507,17,41,5)
 put(i+5,3,tube(X*0,a,22,13,640,645)+tube(X*0,a,20,13,645,662,12))
names(568,'Carcasă turnată scobită cu nervuri, gât conic și cilindri inelari ASD|Dopuri cu locaș hexagonal|Capac bombat cu bordură și urechi de fixare|Șuruburi perimetrale cu șaibe|Aerisitor cu tijă și capac|Flanșă cu trei brațe, umăr și piuliță centrală|Simering profilat al pinionului|Pinion conic, arbore și rulmenți|Coroană conică, portdiferențial și șuruburi|Sateliți conici, ax și roți laterale|Rulmenți laterali cu inele de reglaj|Flanșe de ieșire cu șase găuri|Garnituri cu buză dublă|Conductă transversală și racorduri pe cilindrii ASD')
u=X*0;v=V(-197.7,0,8);ax=unit(X-.03026*Z)
flange(573,v,ax,pi/3)
put(573,3,tube(v,ax,16,8,-3,8,6)+tube(v,ax,22,10,14,32))
ring(574,14,v,ax,[(17,31),(35,31),(35,38),(32,38),(30,35),(19,35),(17,39)])
def body(r):
 return hull(rod(u,Y,106-r,-68+r,68-r,56),box([96,0,0],[12,180-2*r,195-2*r],10),rod(v,ax,47-r,29,53))
b=body(0)-body(9)-rod(v,ax,35,20,78)-rod(u,Y,45,-150,150)-rod(u,X,90,75,120)
b+=tube(v,ax,50,35,28,42)
b+=hull(box([-197,0,83],[40,42,12]),box([-138,0,48],[38,23,19]))
b-=hole(V(-195,0,83),Z,8)
for s in [-1,1]:
 a=Y*s
 b+=tube(u,a,63,45,65,91,56)
 for z in [-22,22]:
  b+=hull(box([-143,s*42,z+6],[56,9,6]),box([-42,s*80,z],[37,8,6]),box([-62,s*58,z],[60,8,6]))
 b+=tube(u,a,61,44,90,110)+tube(u,a,64,44,110,117)+tube(u,a,54,44,117,129)
 for x,z in circle(6,54,pi/6):
  p=V(x,0,z);b+=rod(p,a,10,67,116);screw(568,p,a,100,117,4)
 ring(580,14,u,a,[(27,117),(44,117),(44,131),(39,131),(37,127),(32,127),(31,131),(27,131)])
 f=rod(u,a,27,73,143)+rod(u,a,32,134,148)+rod(u,a,51,148,160)
 f-=rod(u,a,28,153,162)
 for x,z in circle(6,41):f-=rod(V(x,0,z),a,5,146,164)
 put(579,3,f)
 for m,r0,r1 in [(3,28,32),(182,32,39),(3,39,45)]:
  put(578,m,tube(u,a,r1,r0,70,91))
 q=V(0,104*s,60)
 put(581,3,rod(q,Z,8,0,11,6)+rod(q,Z,5,10,21))
 pipe(581,3,[q+Z*19,V(0,s*104,91),V(22,s*86,113),V(22,0,113)],2.8)
put(581,3,rod(V(22,0,113),Z,8,-4,9,6)+rod(V(22,0,113),Y,6,-13,13))
put(568,28,b)
for p,a in [(V(-79,57,15),Y),(V(-6,0,-103),-Z)]:
 put(568,28,tube(p,a,17,11,-8,8))
 put(569,3,rod(p,a,11,-7,11)-rod(p,a,7,5,13,6))
cover=hull(rod(u,X,91,101,110),box([126,0,0],[18,151,154],16))-hull(rod(u,X,84,96,105),box([122,0,0],[14,137,142],12))
rim=box([102,0,0],[14,189,207],6)-rod(u,X,87,90,120)
for y,z in [(-85,75),(-89,0),(-78,-78),(0,-94),(78,-78),(89,0),(85,75),(0,94)]:
 q=V(103,y,z);rim+=rod(q,X,11,-12,8);rim-=hole(q,X,5.4)
 screw(571,q,X,-16,8)
for s in [-1,1]:
 q=V(133,s*124,90)
 cover+=hull(rod(q,X,19,-14,13),box([120,76*s,60],[27,16,45]))
 cover-=hole(q,X,8)
for z in [-56,-25,6,37,68]:cover+=box([135,0,z],[7,119,4],1.7)
put(570,0,cover+rim)
p=V(-29,-30,93);put(572,3,rod(p,Z,7,0,20,6)+rod(p,Z,5,19,30));shaft(572,4,p,Z,27,37,10)
put(575,3,rod(v,ax,16,0,118))
for x in [45,89]:put(575,3,tube(v,ax,32,16,x,x+17))
gear(575,v+ax*120,ax,11,24,28,9,18,.73)
gear(576,-Y*24,Y,40,82,20,57,-8,.89,84)
put(576,84,tube(u,Y,65,29,-43,-32))
for x,z in circle(10,52):screw(576,V(x,0,z),-Y,27,43,4)
for s in [-1,1]:
 a=s*Y
 ring(576,84,u,a,[(19,34),(46,34),(46,39),(32,53),(28,60),(28,78),(19,78)])
 gear(577,a*26,-a,16,26,17,11,0,.65)
 gear(577,s*Z*28,-s*Z,10,17,14,6,0,.67)
 for j in range(5):put(576,3,tube(u,a,35,28,53+j*3,55+j*3))
put(577,3,rod(u,Z,6,-42,42))
print('asd',flush=True)
frame(-1209,399,-.05)
names(515,'Clopot gol cu buzunar pentru demaror, flanșă și nervuri|Șuruburi în bosaje perimetrale|Corp turnat cu două locașuri pentru arbori și nervuri longitudinale|Dopuri cu hexagon interior|Piesă intermediară cu două alezaje și bordură|Extensie spate profilată cu prinderi și nas de ieșire|Antrenare oblică cu guler și locaș de cablu|Flanșă trilobată și umăr de centrare|Cilindru cu două urechi, tijă și aerisitor|Conductă rigidă cotită și racord flexibil|Furcă profilată cu decupaj și cap sferic|Rulment axial pe manșon de ghidare|Trei leviere cu ochiuri și bucșe|Arbore canelat cu pinion elicoidal de intrare|Arbore secundar etajat cu lagăre|Pinion elicoidal cu butuc, treapta III|Pinion elicoidal cu butuc, treapta II|Pinion elicoidal cu butuc, treapta I|Dantură dreaptă pentru mers înapoi|Pereche elicoidală de supraviteză|Sincron III și IV cu două inele conice|Sincron I și II cu două inele conice|Sincron V cu manșon canelat|Tren intermediar cu șase zone danturate|Ax decalat și roată intermediară cu dinți drepți|Trei furci cu glisiere și canale de ghidare')
lo=-Z*78
def bell(k):
 return hull(rod(u,X,171-k,5,28,64),rod(u,X,152-k,75,96,64),rod(u,X,95-k,207,229,56),rod(lo,X,70-k,187,229,48))+hull(rod(V(0,-143,32),X,46-k,4,36),rod(V(0,-100,32),X,36-k,125,133))
b=bell(0)-bell(7)-rod(u,X,164,-1,18,64)-rod(V(0,-143,32),X,39,-1,16)
b+=tube(u,X,180,164,1,13,72)-rod(V(0,-143,32),X,38,-5,19)
for y,z in circle(12,174,pi/12):
 p=V(0,y,z)
 b+=rod(p,X,11,0,20);b-=hole(p,X,5.6)
 screw(516,p,X,-8,20)
 if z>-110:
  t=unit(p);b+=hull(dot(p+X*15,4),dot(t*159+X*89,4),dot(t*97+X*217,4),dot(t*96+X*80,4))-bell(9)
put(515,0,b)
def casing(x,y,r,R,k=0):
 return hull(rod(u,X,r-k,x,y,44),rod(lo,X,R-k,x,y,40),box([(x+y)/2,0,-33],[y-x,2*(r-5-k),134-2*k],min(16,(y-x)*.3)))
b=casing(224,515,95,71)-casing(223,516,95,71,7)
b+=casing(221,233,99,75)-rod(u,X,34,217,238)-rod(lo,X,32,217,238)
for x in [237,301,399,499]:
 b+=casing(x,x+6,100,76)-casing(x-1,x+7,95,71,1)
for s in [-1,1]:
 for z in [15,-31,-74]:
  b+=box([367,91*s,z],[282,9,7],2)
for p,a in [(V(334,85,-12),Y),(V(460,0,-144),-Z)]:
 b+=rod(p,a,16,-7,14);b-=hole(p,a,10);put(518,3,rod(p,a,10,-4,17)-rod(p,a,6,9,19,6))
put(517,0,b)
for i,x,y,r,R in [(519,511,570,92,69),(520,570,633,82,62)]:
 b=casing(x,y,r,R)-casing(x+8,y+1,r,R,7)-rod(u,X,35,x-1,y+1)-rod(lo,X,30,x-1,y+1)
 for z in [x,y-6]:
  b+=casing(z,z+6,r+5,R+5)-casing(z-1,z+7,r,R,1)
 if i==520:
  b+=hull(rod(u,X,81,627,635),rod(lo,X,60,625,630),rod(u,X,40,663,667))-rod(u,X,29,623,671)
  for s in [-1,1]:
   b+=hull(box([640,30*s,-112],[35,14,10]),box([640,29*s,-65],[8,12,69]))
   b-=hole(V(645,30*s,-112),Z,5,10)
 for yy,zz in [(-64,51),(64,51),(77,-29),(-77,-29),(52,-116),(-52,-116),(0,84)]:
  p=V(0,yy,zz);b+=rod(p,X,11,x,y);b-=rod(p,X,5.2,x-1,y+1)
  if i==520:screw(i,p,X,503,634,4.7)
 put(i,0,b)
a=unit(V(-.2,-1,.4));p=V(610,-61,24)
put(521,4,tube(p,a,17,7,-4,26)+tube(p,a,12,7,26,47))
flange(522,X*700,-X,pi/3);put(522,3,tube(u,X,26,16,658,690))
p=V(0,118,92)
ring(523,0,p,X,[(7,84),(20,84),(20,94),(17,98),(17,166),(14,177),(7,177)])
for s in [-1,1]:
 q=p+Y*27*s;put(523,0,hull(rod(p,X,17,84,94),rod(q,X,9,84,94))-rod(q,X,4,78,100));screw(523,q,X,79,94,4)
put(523,3,rod(p,X,7,53,100)+rod(p+X*160,Z,6,14,28,6))
pipe(524,3,[V(160,118,119),V(167,118,137),V(192,148,150),V(203,204,159)],3.3)
pipe(524,14,[V(203,204,159),V(211,250,169),V(223,294,195),V(224,352,214),V(242,460,249)],5)
put(525,3,hull(dot(V(99,-96,-52),13),dot(V(99,118,92),13))-hole(X*99,X,29)+dot(V(99,-96,-52),16))
for s in [-1,1]:
 put(525,3,(tube(u,X,39,28,91,107)-box([99,0,40*s],[28,85,69])))
ring(526,3,u,X,[(15,84),(35,84),(35,92),(28,95),(25,95),(25,117),(15,117)])
for j in range(3):
 p=V(304+71*j,-105,-49);q=p+V(12*(-1)**j,0,54)
 put(527,3,hull(rod(p,Y,10,-6,6),rod(q,Y,15,-5,5))-hole(p,Y,5)+rod(q,Y,11,-11,25,6))
ring(528,3,u,X,[(.1,29),(8,29),(8,54),(12,57),(12,119),(16,123),(16,209),(23,214),(23,271),(.1,271)])
for y,z in circle(20,12):put(528,76,rod(V(0,y,z),X,1.3,61,115,8))
ring(529,3,u,X,[(.1,271),(13,271),(13,284),(18,287),(18,414),(17,414),(17,532),(14,535),(14,674),(11,677),(11,700),(.1,700)])
shaft(538,76,lo,X,218,626,12)
for i,x,n,w in [(528,255,16,24),(530,319,20,24),(531,367,24,24),(532,435,28,25),(533,478,23,19),(534,595,14,21)]:
 tw=0 if i==533 else 9
 gear(i,u+X*x,X,n,n*1.95,w,14 if i!=528 else 19,tw)
 nn=40-n if i!=533 else 11
 gear(538,lo+X*x,X,nn,nn*1.95,w,11,-tw*n/nn)
 for j,p,r in [(i,u,22),(538,lo,15)]:put(j,3,tube(p,X,r,13,x-w/2-3,x+w/2+3))
for i,x in [(535,287),(536,401),(537,620)]:
 ring(i,3,X*x,X,[(18,-13),(37,-13),(37,-6),(33,-5),(33,5),(37,6),(37,13),(18,13)])
 for s in [-1,1]:
  if i==537 and s==1:continue
  ring(i,77,X*x,X*s,[(20,12),(32,12),(32,15),(28,18),(20,18)])
  gear(i,X*(x+14*s),X,32,31,3,29,0,1,77)
for i,p,x in [(528,u,227),(529,u,515),(529,u,652),(538,lo,227),(538,lo,515),(538,lo,623)]:
 put(i,3,tube(p,X,31,18,x-6,x+6))
q=V(478,34,-55);put(539,3,rod(q,X,9,-29,29));gear(539,q,X,11,21,19,9,0)
for j,x in enumerate([287,401,620]):
 p=V(x,40*(j-1),65)
 put(540,3,rod(p,X,6,246-x,628-x)+rod(p,X,11,-12,12))
 put(540,0,(tube(X*x,X,44,34,-4,4)-box([x,0,-30],[20,108,58]))+hull(dot(p,7),dot(V(x,0,40),5)))
print(len(desc),len(D),sum(len(f) for l in D.values() for _,_,f in l))
assert set(desc)=={i for i,m in D}
import pickle
pickle.dump((D,desc),open('delta','wb'))
