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
import pickle
O=zero=X*0
names={};tags={};parents={}
def new(name,t,tag):
 i=1359+len(names);names[i]=name+suffix;parents[i]=root;tags[i]=tag;desc[i]=t;return i
def bolt(i,p,a,l,h,r=5):
 put(i,3,rod(p,a,r,l,h,16)+rod(p,a,r*1.7,h,h+1.6,20)+rod(p,a,r*1.55,h+1,h+1.55*r,6))
def disc(i,p,a,R,r,z,w,m=182,n=40):put(i,m,tube(p,a,R,r,z,z+w,n))
def circle(n,r,a=0):
 for j in range(n):
  t=a+j*2*pi/n;yield r*cos(t),r*sin(t)
def unite(l):return M.batch_boolean(l,md.OpType.Add)
def drill(o,l):return M.batch_boolean([o]+l,md.OpType.Subtract)
def revolve(p):return lat(p,80)
def spring(i,p,r,w,h,N):
 t=np.linspace(0,2*pi*N,115);b=np.linspace(0,2*pi,10)
 u=np.c_[np.cos(t),np.sin(t),t*0];P=u*r+np.outer(np.linspace(w,h-w,len(t)),Z)
 n=u[:,None]*np.cos(b)[None,:,None]+Z*np.sin(b)[None,:,None]
 v=p+P[:,None]+w*n;j=np.arange(len(t)*len(b)).reshape(-1,len(b))[:-1,:-1].ravel()
 add(i,10,v.reshape(-1,3),n.reshape(-1,3),np.vstack([np.c_[j,j+10,j+1],np.c_[j+1,j+10,j+11]]))
xs=np.arange(-2,3)*97;ms=np.arange(-2.5,3)*97;zero=X*0
def revise(i,t,tag):tags[i]=tag;desc[i]=t;return i
def path(parts,r=18):
 pts=np.array(parts,float);out=[pts[0]]
 for l,m,u in zip(pts,pts[1:],pts[2:]):
  R=min(r,np.linalg.norm(m-l)*.46,np.linalg.norm(u-m)*.46)
  s=m+R*unit(l-m);e=m+R*unit(u-m)
  out.extend([(1-t)**2*s+2*t*(1-t)*m+t*t*e for t in np.linspace(0,1,11)])
 return np.array(out+[pts[-1]])
def sweep(i,mat,P,r,N=14):
 T=np.gradient(P,axis=0);T/=np.linalg.norm(T,axis=1)[:,None]
 U=[];u=I[np.argmin(abs(T[0]))]
 for t in T:
  u=unit(u-t*np.dot(u,t));U.append(u)
 U=np.array(U);W=np.cross(T,U);b=np.arange(N)*2*pi/N
 n=U[:,None]*np.cos(b)[None,:,None]+W[:,None]*np.sin(b)[None,:,None]
 v=P[:,None]+r*n;j=np.arange(len(P)*N).reshape(-1,N)[:-1];k=np.roll(j,-1,1).ravel();j=j.ravel()
 add(i,mat,v.reshape(-1,3),n.reshape(-1,3),np.vstack([np.c_[j,k,j+N],np.c_[k,k+N,j+N]]))
def turn(i,m,p,a,profile,n=36):put(i,m,pose(lat(profile,n),p,a))
def hexnut(i,p,a,z,h,r,b,m=182):
 put(i,m,rod(p,a,r,z,z+h,6)-rod(p,a,b,z-1,z+h+1,20))
def collar(i,p,a,z,h,r,b,m=182):put(i,m,tube(p,a,r,b,z,z+h))
def keep(i,materials):
 for p in prim(i):
  if p['material'] in materials:
   att=p['attributes']
   D[i,p['material']].append((get(att['POSITION']).copy(),get(att['NORMAL']).copy(),get(p['indices']).reshape(-1,3).copy()))
def coil(i,p,a,length,r,wire,count,m=3):
 a=unit(a);u=unit(np.cross(a,X if abs(a[0])<.9 else Y));v=np.cross(a,u)
 t=np.linspace(0,2*pi*count,int(count*20)+1)
 sweep(i,m,p+np.outer(np.linspace(wire,length-wire,len(t)),a)+r*(np.outer(np.cos(t),u)+np.outer(np.sin(t),v)),wire,9)
def ring(i,p,a,r,w,m=14):
 turn(i,m,p,a,[(r+w*cos(t),w*sin(t)) for t in np.arange(16)*pi/8])
def revol(i,m,points):put(i,m,lat(points,76))
def gear(p,a,r,b,w,n):
 return tube(p,a,r-1.6,b,-w/2,w/2,96)+unite([pose(box([r-1,0,0],[2,pi*r/n,w],.24).rotate([0,0,360*j/n]),p,a)for j in range(n)])
def splitring(i,m,p,a,r,b,w):
 put(i,m,pose(tube(zero,Z,r,b,0,w)-box([r,0,w/2],[(r-b)*3,3,w+4],.5),p,a))
def flange(front):
 z=659 if front else 640
 ang=pi/5 if side>0 else 0
 if front:
  shell=lat([(29.55,604),(34.5,604),(34.5,617),(36,619),(34,641),(38,647),(66,647),(69,650),(69,658),(68,659),(33.4,659),(33.4,672),(32,674),(22,674),(22,669),(19.95,669),(19.95,653),(18,652),(18,638),(24,630),(29.55,629)],100)
 else:
  shell=lat([(14.8,549),(19,549),(19,588),(23,591),(26,624),(31,628),(66,628),(69,631),(69,639),(68,640),(33.4,640),(33.4,653),(32,655),(24,655),(24,641),(16,635),(14.8,633)],100)
  shell=drill(shell,[rod(V(x,y,0),Z,1.05,548,635,10)for x,y in circle(27,14.8)])
 return drill(shell,[c(x,y,z-15,z+1,6.15)+c(x,y,z-1,z+.1,6.15,32,7.2) for x,y in circle(5,56,ang)]+[c(47*cos(ang+pi/5),47*sin(ang+pi/5),z-16,z+1,3)])
for side in [-1,1]:
 suffix=' dreapta' if side<0 else ' stânga'
 A=np.diag([1,1,side]);O=V(-1456,305,0);L=I;offset=zero
 root=684 if side<0 else 696
 i=root-3;revise(i,'Flanșă pe cerc de 112 mm, umăr de centrare și două locașuri de rulment','hub')
 put(i,28,flange(True))
 revise(i-4,'Fuzetă cu fus în trepte adaptat la perechea conică','hub');keep(i-4,[28])
 revol(i-4,3,[(0,597),(25,597),(25,603),(20,605),(20,612),(15.875,612),(15.875,630),(12.5,633),(12.5,641),(8.75,648),(8.75,668),(8,670),(8,685),(6,687),(0,687)])
 revise(i+1,'Inele conice, două diametre de fus și simering cu buză dublă','hub')
 revol(i+1,14,[(20,605),(29.5,605),(29.5,611),(24,611),(21,608),(20,611),(20,610),(21,607),(20,606)])
 for z,b,r,w,n,sgn,title in [(612,15.875,29.55,16,16,1,'interior'),(668,8.75,19.95,13.8,15,-1,'exterior')]:
  m=new('Role rulment '+title,'Role tronconice orientate spre calea de rulare, cu două inele de colivie','hub')
  P=Z*z;u=Z*sgn
  turn(i+1,182,P,u,[(b,0),(b+4,0),(b+4,1.6),(b+3,1.6),(b+1.6,w-1.6),(b+2.8,w-1.6),(b+2.8,w),(b,w)])
  turn(i+1,3,P,u,[(r-2,0),(r,0),(r,w),(r-3.8,w),(r-3.8,w-1),(r-2,1)])
  rad=(b+r)/2
  for x,y in circle(n,1):
   v=x*X+y*Y
   p=P+v*(rad+.3)+u*2
   put(m,182,pose(c(0,0,0,w-4,(r-b-5.5)/2,16,(r-b-6)/2),p,unit(u*1.-v*.12)))
  for t in [1.4,w-1.9]:collar(m,P,u,t,.55,rad+1.1,rad-2,183)
 revise(i+2,'Șaibă, piuliță despicată și șurub transversal','hub')
 collar(i+2,zero,Z,668,2,17,9,182)
 put(i+2,3,(tube(zero,Z,14.5,8,670,682)+box([14,0,676],[10,14,12],2)-box([14,0,676],[16,2,16],.3))-hole(V(14,0,676),Y,2.7))
 bolt(i+2,V(14,0,676),Y,-8,7,2.5)
 cap=new('Capac vaselină','Tablă ambutisată cu rebord și calotă de protecție','hub')
 revol(cap,182,[(20.5,670),(21.9,670),(21.9,674),(24,674),(24,676),(22,677),(21,688),(18,691),(10,693),(0,693),(0,691),(10,691),(17,690),(19,687),(20.5,676)])
 m=1064 if side<0 else 1054
 revise(m,'Coroană cu 48 de dinți pe umărul interior, profil orientativ','abs')
 put(m,3,gear(Z*610.5,Z,38,34.5,13,48))
 revise(m-2,'Corp cilindric, cap magnetic, ureche perforată și garnitură','abs')
 p=V(-40,-9,574);q=p+Y*18
 put(m-2,185,rod(p,Z,8,-17,21)+hull(rod(p,Z,9,-7,-1),rod(q,Z,7,-7,-1))-hole(q,Z,3.3))
 put(m-2,182,rod(p,Z,5,21,29));ring(m-2,p+Z*3,Z,8,.95)
 revise(m-1,'Șurub cu șaibă pe urechea senzorului','abs');bolt(m-1,q,-Z,-13,7,3)
 # Front floating caliper
 root=591 if side<0 else 600
 j=root-8;alpha=.365
 L=np.array([[sin(alpha),cos(alpha),0],[-cos(alpha),sin(alpha),0],[0,0,1]])
 offset=Z*627
 revise(j+1,'Carcasă turnată, pistonul și garniturile se pot izola separat','front');keep(j+1,[86])
 m=new('Piston etrier față','Piston tubular Ø54 mm cu fund închis, buză și gât de protecție','front')
 p=Y*106
 turn(m,182,p,Z,[(0,-55),(26,-55),(27,-54),(27,-31),(25,-30),(25,-28),(27,-27),(27,-24),(23,-24),(23,-48),(21,-50),(0,-50)])
 m=new('Burduf etrier față','Buză de etanșare și două pliuri de protecție','front')
 turn(m,14,p,Z,[(25,-30),(27,-31),(29,-33),(31,-32),(31,-28),(29,-27),(28,-25),(26.9,-25),(26.9,-27),(25,-28)])
 revise(j+4,'Bolțuri și manșoane concentrice pe ambele ghidaje ale etrierului','front')
 for s in (-1,1):
  p=V(58*s,109,0)
  bolt(j+4,p,-Z,10,58,4.55)
  turn(j+4,14,p,Z,[(5,-47),(7,-47)]+[(7+2*sin(pi*h/3)**2,-47+h) for h in range(1,16)]+[(5,-32)])
 revise(j+6,'Sondă de uzură în plăcuța interioară și traseu spre conector','front')
 put(j+6,185,rod(V(-26,116,0),Z,2.8,-28,-8))
 sweep(j+6,14,path([[-26,116,-27],[-32,131,-32],[-42,148,-51],[-71,140,-68],[-87,108,-72]],10),1.6)
 # Rear hub and bearing
 root=231 if side<0 else 247
 O=V(1209,305,0);offset=zero;L=I
 j=root-14;revise(j,'Flanșă cu cinci găuri, centrare, butuc prelungit și alezaj canelat','rearhub')
 put(j,28,flange(False))
 m=new('Rulment spate','Rulment cu două rânduri de bile, inele concentrice și etanșări laterale','rearhub')
 collar(m,zero,Z,550,37,38,33.5,3)
 for z in [550,568.5]:collar(m,zero,Z,z,18.5,23.5,19,182)
 for z in [550,584.5]:collar(m,zero,Z,z,2.5,33.5,23.5,14)
 n=new('Bile și colivii spate','Două rânduri de bile și ghidaje centrale','rearhub')
 for z in [560,577]:
  for x,y in circle(15,28.5):put(n,182,M.sphere(5,16).translate([x,y,z]))
  for f in [-1,1]:collar(n,zero,Z,z+f*5.25,.65,30,27,183)
 m=new('Siguranță rulment spate','Inel elastic deschis cu două urechi perforate','rearhub')
 put(m,3,drill((tube(zero,Z,38,35,587,589)+unite([rod(V(33,s*5,0),Z,3.5,587,589)for s in [-1,1]]))-box([35,0,588],[12,3,4],.4),[hole(V(33,s*5,588),Z,1.3)for s in [-1,1]]))
 # Parking brake
 root=606 if side<0 else 612
 j=root-5
 offset=Z*618
 revise(j+1,'Doi saboți cu inimă perforată și bandă de 20 mm pentru tambur Ø164 mm','park')
 def arc(r,R,t,angle,d):
  return M.revolve(md.CrossSection([[r,-t/2],[R,-t/2],[R,t/2],[r,t/2]]),76,angle).rotate([0,0,d-angle/2])
 for s in [-1,1]:
  ang=s*90
  shoe=arc(58,76,3,155,ang)
  for sign in [-1,1]:
   shoe+=box([sign*70,16*s,0],[14,12,3],1)
   shoe-=hole(V(sign*52,40*s,0),Z,2.4)
   shoe-=hole(V(sign*65,24*s,0),Z,1.8)
  shoe-=hole(V(0,71*s,0),Z,3.5)
  put(j+1,3,shoe)
  put(j+1,2,arc(75,77,20,153,ang));put(j+1,9,arc(77,81.7,20,132,ang))
 m=new('Reglaj saboți','Manșon filetat, capete despicate și rozetă de reglaj','park')
 p=V(71,0,0);put(m,183,rod(p,Y,4.5,-11,11))
 put(m,3,gear(p,Y,8,4.5,6,16))
 for s in [-1,1]:
  put(m,182,rod(p,s*Y,5.6,6,17)-box(p+Y*s*15,[14,11,3.2],.3))
  for f in range(3,6):collar(m,p,s*Y,f,.5,4.9,4.5,182)
 m=new('Expansor frână parcare','Două fălci pivotante și bolțul cablului de acționare','park')
 p=V(-71,0,0)
 for s in [-1,1]:
  put(m,3,hull(rod(p,Z,6,2*s-1.5,2*s+1.5),box(p+s*Y*14+Z*s*3,[11,8,2],.8))-hole(p,Z,2.5))
 bolt(m,p,Z,-9,5,2.5)
 m=new('Arcuri revenire saboți','Două arcuri cu cârlige introduse în inima saboților','park')
 for s in [-1,1]:
  p=V(65*s,0,5)
  coil(m,p-16*Y,Y,32,3.1,.78,14,182)
  for u in [-1,1]:sweep(m,182,path([p+u*Y*15+X*3,p+u*Y*25+X*2,p+u*Y*24-Z*7,p+u*Y*19-Z*8],2),.78,8)
 m=new('Fixări saboți','Arcuri de menținere cu tije și talere presate','park')
 for s in [-1,1]:
  p=V(0,71*s,0);coil(m,p+Z*2,Z,8,4.5,.75,4);put(m,182,rod(p,Z,1.5,-35,12)+rod(p,Z,6,10,11))
 offset=Z*597;alpha=pi-.34
 L=np.array([[sin(alpha),cos(alpha),0],[-cos(alpha),sin(alpha),0],[0,0,1]])
 revise(j+2,'Etrier fix cu două alezaje opuse, pistoane și bolțuri separate','rear');keep(j+2,[86,3,14])
 m=new('Pistoane etrier spate','Două pistoane Ø35 mm și burdufuri inelare','rear')
 for s in [-1,1]:
  p=Y*111
  turn(m,182,p,Z*s,[(14,18.95),(17,18.95),(17.5,20),(17.5,37),(16,38),(0,38),(0,34),(14,32)])
  ring(m,p+Z*s*21.35,Z,18.2,1.2)
 m=new('Bolțuri plăcuțe spate','Două axe transversale și arc lamelar de reținere','rear')
 for x in [-20,20]:put(m,183,c(x,134,-36,36,2.65)+c(x,134,-37,-35,4))
 put(m,182,box([0,131,0],[44,1.8,12],.8)+box([0,130,0],[10,2,35],.8))
print('hubs and brakes',len(desc),flush=True)
# Chassis coordinates are longitudinal, transverse and vertical in mm
offset=zero;O=zero;L=I[[0,2,1]]
for side in [-1,1]:
 suffix=' dreapta' if side<0 else ' stânga'
 A=np.diag([1,1,side]);root=41 if side<0 else 51
 i=root-7;p=V(-1463,561,354);u=unit(V(-22,-11,423))
 revise(i,'Corp tubular, talpă cu două găuri și furcă superioară prinsă de fuzetă','sus')
 turn(i,2,p,u,[(0,0),(18,0),(25,6),(25,221),(24,224),(24,267),(26,271),(26,277),(23,281),(19,281),(19,9),(0,9)])
 foot=box([-1464,575,371],[99,26,27],7)
 for x in [-1499,-1429]:
  q=V(x,596,371);foot+=rod(q,Y,14,-30,-8);foot-=hole(q,Y,6.6)
 t=V(-1466,589,422)
 fork=box(t-Y*10,[40,35,34],6)-box(t+Y*6,[20,35,42],2)-hole(t,X,6.6)
 put(i,2,foot+fork)
 revise(i+1,'Prinderi pe axele celor trei alezaje din fuzetă','sus')
 for x in [-1499,-1429]:
  q=V(x,596,371);bolt(i+1,q,Y,-40,11,6);hexnut(i+1,q,-Y,31,9,10,6)
 bolt(i+1,t,X,-30,21,6);hexnut(i+1,t,-X,21,9,10,6)
 for isfront in [True,False]:
  root=(41 if side<0 else 51) if isfront else (57 if side<0 else 63)
  label='față' if isfront else 'spate'
  start,dia,r,H,t0,t1=(p,10.6,19,281,113,434) if isfront else (V(1310,565,250),7,16,266,126,414)
  axis=u if isfront else Z
  if not isfront:
   j=root-3;revise(j,'Tub exterior gol, ochi cu silentbloc presat și protecție telescopică','sus')
   turn(j,2,start,Z,[(0,12),(13,12),(21,25),(21,248),(22,252),(22,262),(18,266),(16,266),(16,29),(0,29)])
   for m,r0,r1,h in [(2,13,16,29),(14,7,13,32),(3,5.3,7,37)]:collar(j,start,X,-h/2,h,r1,r0,m)
   turn(j,14,start,Z,[(23,192),(25,192),(25,198),(24,201),(24,330),(17,344),(8,344),(8,341),(22,331)])
  j=new('Tijă amortizor '+label,'Tijă lustruită cu capăt redus și praguri de sprijin','sus')
  turn(j,177,start,axis,[(0,t0-16),(5,t0-16),(5,t0),(dia,t0+1),(dia,t1-12),(6,t1-10),(6,t1+9),(0,t1+9)])
  j=new('Piston amortizor '+label,'Piston cu opt treceri, bandaj periferic și discuri de supapă schematice','sus')
  q=start+axis*(t0-8);v=unit(np.cross(axis,X));b=np.cross(v,axis)
  put(j,182,drill(tube(q,axis,r-.6,5,-5,5),[hole(q+x*b+y*v,axis,2)for x,y in circle(8,r-5)]))
  collar(j,q,axis,-3,6,r,r-.6,14)
  for sign in [-1,1]:
   for k in range(3):collar(j,q,axis*sign,5+k*.55,.5,r-3-k*2,5,183)
  j=new('Ghidaj tijă '+label,'Bucșă și simering cu buză pe tija amortizorului','sus')
  collar(j,start,axis,H-24,18,r,dia,183);collar(j,start,axis,H-6,6,r,dia,14)
  ring(j,start+axis*(H-1),axis,dia+1,1)
  if isfront:
   j=root-2;q=p+u*401
   revise(j,'Flanșă trilobată, inserție elastică și distanțier central','sus')
   plate=tube(q,u,46,36,-9,-5)
   for x,y in circle(3,52,.35):
    loc=q+X*x+Y*y
    plate+=hull(rod(loc,u,12,-9,-5),rod(q+(loc-q)*.65,u,15,-9,-5));plate-=hole(loc,u,4.2)
    bolt(j,loc,u,-15,2,4);hexnut(j,loc,u,-4,6,7,4)
   put(j,3,plate);turn(j,14,q,u,[(15,-18),(32,-18),(39,-10),(36,-5),(43,-4),(39,7),(27,18),(15,18)])
   collar(j,q,u,-21,42,15,10.7,182)
   revise(j+1,'Rondelă ambutisată, bucșă și piuliță hexagonală pe tija centrală','sus')
   collar(j+1,q,u,21,4,22,6,3);hexnut(j+1,q,u,25,11,11,6)
  else:
   j=new('Tampon compresie spate','Tampon cu trei lobi concentrici sub apărătoarea de praf','sus')
   turn(j,14,start,Z,[(7.2,276),(14,276),(18,281),(16,288),(19,294),(16,300),(19,307),(16,313),(18,320),(15,329),(7.2,329)])
 root=684 if side<0 else 696
 j=root-8;p=V(-1456,574,184)
 revise(j,'Cupă presată cu locaș sferic și burduf etanșat cu inele','sus')
 put(j,28,rod(p,Z,21.8,-23,14)-M.sphere(14.5,36).translate(p)-hole(p+Z*19,Z,12,12))
 turn(j,14,p,Z,[(9,14),(20,14),(21,17),(19,19),(21,22),(19,25),(14,27),(13,30),(10,32),(9,31)])
 ring(j,p+Z*16,Z,21,.85,182);ring(j,p+Z*30,Z,12.7,.65,182)
 j=new('Bolț pivot inferior','Cap sferic, gât și degajare transversală la șurubul de blocare','sus')
 put(j,182,(M.sphere(14.4,40).translate(p)+rod(p,Z,9,8,64))-hole(p+Z*46-Y*11,X,5.4))
 root=231 if side<0 else 247
 j=root-13;p=V(1209,565,190)
 revise(j,'Carcasă cu scaun sferic și două burdufuri laterale','sus')
 put(j,3,tube(p,X,24,15,-21,21)-M.sphere(18,36).translate(p))
 for s in [-1,1]:
  turn(j,14,p,X*s,[(10,16),(15,15),(16,19),(20,21),(18,25),(11,24),(10,23)])
  ring(j,p+X*s*22,X,19.5,.75,182)
 j=new('Miez articulație spate','Miez sferic pe axa transversală a articulației brațului de arc','sus')
 put(j,182,(M.sphere(17.9,40).translate(p)+rod(p,X,10,-26,26))-hole(p,X,6.5))
# Bell crank and steering stabiliser
A=I;root=184;suffix=''
p=V(-1345,-314,294);q=V(-1276,-231,295);r=V(-1236,-170,289)
revise(172,'Levier intermediar cu două locașuri conice și ochi de pivotare','steer')
lever=hull(rod(p,Z,22,-9,10),rod(q,Z,16,-7,7))+hull(rod(q,Z,16,-7,7),rod(r,Z,17,-8,8))
lever+=rod(p,Z,23,-12,14)
for v in [q,r]:lever-=pose(c(0,0,-12,12,9,36,6),v)
put(172,28,lever-hole(p,Z,9))
revise(173,'Manșon, suport nervurat, urechi de fixare și ax al levierului pendular','steer')
put(173,2,tube(p,Z,25,21,15,82)+box(p-Y*26+Z*49,[61,8,76],3)-unite([hole(p+V(x,-26,h),Y,5)for x in [-21,21]for h in [22,76]]))
bolt(173,p,Z,-26,87,8);hexnut(173,p,-Z,14,12,13,8)
j=new('Bucșe levier intermediar','Două bucșe elastice cu gulere metalice și tub interior','steer')
for h,s in [(15,1),(82,-1)]:
 collar(j,p+h*Z,s*Z,0,31,21,11,14);collar(j,p+h*Z,s*Z,-1,33,11,8,182)
 collar(j,p+h*Z,s*Z,-1,1,24,11,3)
revise(182,'Cilindru cu ochiuri transversale și bucșe de cauciuc','steer')
p=V(-1236,-67,211);q=V(-1236,265,211)
turn(182,2,p,Y,[(0,11),(10,11),(15,18),(15,206),(16,208),(16,213),(14,216),(10,216),(10,23),(0,23)])
for v in [p,q]:
 collar(182,v,Z,-10,20,14,11,2);collar(182,v,Z,-11,22,11,6,14);collar(182,v,Z,-13,26,6,4.2,3)
j=new('Tijă amortizor de direcție','Tijă cromată, piston, garnitură și bucșă de ghidare','steer')
put(j,177,rod(p,Y,5,104,321));collar(j,p,Y,104,12,10,5,3);collar(j,p,Y,199,17,10,5,14)
revise(183,'Bridă pe bara centrală și furcă de fixare la traversă','steer')
for v in [p,q]:
 for s in [-1,1]:put(183,3,hull(rod(v+Z*s*15,Z,12,-2,2),box(v+V(-22,0,20+s*12),[8,24,4],1))-hole(v,Z,4.5))
 bolt(183,v,Z,-25,18,4);hexnut(183,v,-Z,18,7,7,4)
put(183,3,hull(box(p+V(-21,0,22),[8,22,30],2),rod(p+Z*45,Y,15,-11,11))-hole(p+Z*45,Y,10))
put(183,2,hull(box(q+V(-22,0,19),[8,24,32]),box(q+V(-68,0,84),[14,56,22]))-hole(q+V(-68,0,84),X,5))
assert set(desc)=={i for i,m in D}==set(tags)
json.dump(dict(names=names,tags=tags,parents=parents,keys={g['nodes'][i]['name']:i for i in desc if i<1359}),open('parts.json','w'),ensure_ascii=False,indent=2)
pickle.dump((D,desc),open('delta','wb'))
print('total',len(desc),len(names))
