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
O=V(-1488,384,0)
names={};tags={};checks=[]
def new(name,t,tag):
 i=1343+len(names);names[i]=name;tags[i]=tag;desc[i]=t;return i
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
from belt import route
R=np.array([96,71,68,-43,31])
lo,hi=180,215
for _ in range(38):
 z=(lo+hi)/2
 C=np.array([[0,0],[260,z],[0,201],[113,126],[-225,116]])
 P,N,length,arcs=route(C,R)
 if length<2030:lo=z
 else:hi=z
print(length,arcs,z,flush=True)
k,h,w,t,a=[V(-350,y,z) for y,z in C]
def grid(i,m,v,closed=True):
 n,b,_=v.shape;j=np.arange(n*b).reshape(n,b);l=np.roll(j,-1,0);r=np.roll(j,-1,1);u=np.roll(l,-1,1)
 f=np.stack([j,r,l,r,u,l],2)
 if not closed:f=f[:-1]
 f=f.reshape(-1,3);v=v.reshape(-1,3);normal=np.zeros_like(v)
 e,g0,b0=v[f].transpose(1,0,2);norm=np.cross(g0-e,b0-e)
 for q in f.T:np.add.at(normal,q,norm/np.maximum(np.linalg.norm(norm,axis=1)[:,None],1e-8))
 normal/=np.maximum(np.linalg.norm(normal,axis=1)[:,None],1e-8)
 add(i,m,v,normal,f)
def rim(i,p,r,m=180):
 profile=[(r-6,-12),(r,-12),(r,-10.7)]
 for j in range(6):
  x=-10.68+j*3.56;profile.extend([(r-2,x+.4),(r-4,x+1.78),(r-2,x+3.16)])
 profile.extend([(r,10.7),(r,12),(r-6,12)])
 turn(i,m,p,X,profile,88)
def radial(i,p,axis,r,l,h,num,size,phase=0):
 u=Y if axis[0] else X;v=np.cross(axis,u)
 for y,z in circle(num,r,phase):bolt(i,p+y*u+z*v,axis,l,h,size)
revise(808,'Curea cu șase nervuri, traseu calculat pe cinci fulii, lungime nominală 2030 mm','belt')
prof=[(-10.45,2),(10.45,2),(10.45,-1.7)]
for j in range(6):
 x=8.9-j*3.56;prof.extend([(x+1.31,-2),(x,-3.76),(x-1.31,-2)])
prof+=[(-10.45,-1.7)]
grid(808,14,np.array([np.column_stack([np.full(len(P),-350+x),P+y*N]) for x,y in prof]))
revise(807,'Butuc, masă inelară, bandaj elastic și coroană profilată','belt')
rim(807,k,96);collar(807,k,X,-11,27,90,81,3);collar(807,k,X,-10,24,81,75,14)
put(807,180,tube(k,X,75,16,5,15)-unite([hole(k+Y*y+Z*z,X,11) for y,z in circle(6,54)]))
collar(807,k,X,-11,32,31,12,182);radial(807,k,-X,37,-12,-3,6,4,.5);bolt(807,k,-X,-17,13,10)
revise(809,'Braț articulat cu pivot decalat, rolă netedă și rulment','belt')
collar(809,t,X,-12,24,40.9,36,185);collar(809,t,X,-6,12,36,16,180);collar(809,t,X,-11,23,16,6,182)
pivot=t+V(0,-29,-42)
put(809,0,hull(rod(pivot,X,18,14,24),rod(t,X,15,14,24)))
for p in [pivot,t]:bolt(809,p,-X,-29,12,5)
i=new('Amortizor întinzător','Cilindru, tijă, bucșe elastice și ochiuri transversale','belt')
q=V(-318,113,302);u=unit(q-t-X*32);d0=t+X*32
for p in [q,d0]:
 collar(i,p,X,-8,16,13,9,3);collar(i,p,X,-8,16,9,4,14);bolt(i,p,-X,-18,8,4)
put(i,180,rod(d0,u,11,10,109));put(i,182,rod(d0,u,5,109,166))
i=new('Arc întinzător','Spire între reazeme, cârlige și suport superior','belt')
spring(i,d0+Y*34,10,2.4,147,17)
for z in [0,147]:put(i,3,rod(d0+Z*z,Y,3,0,45))
revise(804,'Fulie ambutisată cu patru puncte de fixare la butucul pompei','water')
rim(804,w,68);turn(804,180,w,X,[(14,-17),(40,-17),(62,-12),(63,-9),(40,-14),(14,-14)])
radial(804,w,-X,29,6,17,4,3)
revise(802,'Corp turnat cu flanșă lobată, cameră de rotor și alezaj pentru arbore','water')
body=rod(w,X,47,37,62)+rod(w,X,25,11,47)
for y,z in circle(7,51,.1):
 p=w+Y*y+Z*z
 body+=hull(rod(p,X,8,41,57),rod(w,X,30,41,57))
 bolt(802,p,-X,-68,-41,3)
put(802,199,body-rod(w,X,39,45,68)-hole(w,X,15,80))
i=new('Arbore pompă de apă','Flanșă frontală cu patru găuri și arbore central','water')
put(i,182,drill(rod(w,X,9,-21,58)+rod(w,X,36,-14,-8),[hole(w+Y*y+Z*z,X,3.3)for y,z in circle(4,29)]))
i=new('Rulment și etanșare','Bucșă metalică și garnitură de tip casetă','water')
for lo,hi,m in [(9,32,3),(32,38,14),(38,45,183)]:collar(i,w,X,lo,hi-lo,15,9,m)
i=new('Rotor pompă de apă','Disc cu palete curbate și butuc de centrare','water')
collar(i,w,X,46,3,37,9,182);collar(i,w,X,49,10,13,9,182)
for angle in np.linspace(0,2*pi,9,endpoint=False):
 pts=[w+(Y*cos(angle+f*.63)+Z*sin(angle+f*.63))*(12+24*f) for f in np.linspace(0,1,7)]
 put(i,0,unite([hull(rod(p,X,1.3,49,59),rod(r,X,1.3,49,59))for p,r in zip(pts,pts[1:])]))
revise(803,'Carcasă cu racord de retur, guler, talpă și ieșire către radiator','water')
p=V(-309,-103,245)
put(803,199,tube(p,X,34,26,-18,21)+tube(p,X,39,26,10,16)+tube(p,Y,20,16,24,76))
collar(803,p,X,-26,9,29,17,182);radial(803,p,-X,34,-23,-9,3,3)
i=new('Termostat cu arc','Supapă circulară, capsulă centrală, arc și punte','water')
collar(i,p,X,12,2,27,9,183);put(i,200,rod(p,X,7,-17,18))
s=np.linspace(0,10*pi,101);sweep(i,3,p+np.outer(np.linspace(-14,10,101),X)+14*np.outer(np.cos(s),Y)+14*np.outer(np.sin(s),Z),1.25)
put(i,182,rod(p,X,18,-16,-14))
revise(805,'Cuplaj vâscos cu nervuri radiale, canale concentrice și prindere centrală','fan')
fc=w-X*55
turn(805,0,fc,X,[(6,-11),(53,-11),(63,-7),(65,8),(57,15),(35,18),(22,18),(18,34),(6,34)],80)
for deg in np.arange(0,360,6):
 put(805,199,box([0,41,0],[9,39,1.9],.65).rotate([deg,0,0]).translate(fc-14*X))
for r in range(24,56,6):collar(805,fc,X,14,4,r,r-2,182)
bolt(805,fc,-X,-32,12,5)
i=new('Lamă bimetalică','Lamă frontală cu cleme și locaș pentru comandă','fan')
put(i,183,box(fc-X*23,[2,14,72],.9))
for sign in [-1,1]:put(i,3,box(fc-X*20+Z*sign*35,[8,18,5],1))
revise(806,'Coroană, trei urechi de fixare și pale cu secțiune bombată și unghi variabil','fan')
collar(806,fc,X,-8,21,80,66,4) 
for y,z in circle(3,60):
 put(806,4,rod(fc+Y*y+Z*z,X,11,-11,-7)+rod(fc+Y*y*1.12+Z*z*1.12,X,9,-9,1))
 bolt(806,fc+Y*y+Z*z,-X,0,11,3)
for ang in np.linspace(0,2*pi,9,endpoint=False):
 rings=[]
 for f in np.linspace(0,1,19):
  theta=ang-.16*f*f;u=Y*cos(theta)+Z*sin(theta);v=np.cross(X,u);phi=.77-.45*f
  width=17+24*f-5*f**9
  rings.append([fc+u*(78+124*f)+v*width*cos(b)*cos(phi)+X*(width*cos(b)*sin(phi)+2.4*sin(b)+5*sin(b)**2) for b in np.linspace(0,2*pi,24,endpoint=False)])
 rings.append(np.mean(rings[-1],0)+(rings[-1]-np.mean(rings[-1],0))*.002)
 grid(806,4,np.array(rings),False)
# Alternator, axis referenced to electrical connectors retained from V14
revise(0,'Două scuturi turnate, ferestre de ventilație, distanțiere și urechi de montaj','alt')
revise(1,'Fulie profilată, piuliță centrală, disc perforat și palete de ventilație','alt')
rim(1,a,31,3);collar(1,a,X,-11,25,25,9,182);hexnut(1,a,-X,11,11,13,7,183)
collar(1,a,X,28,2,56,10,183)
for deg in range(0,360,24):
 put(1,183,box([0,44,0],[12,24,1.8],.6).rotate([0,0,12]).rotate([deg,0,0]).translate(a+22*X))
for x,sign in [(45,1),(181,-1)]:
 p=a+x*X;u=X*sign
 shell=tube(p,u,66,61,1,39)+tube(p,u,65,13,0,6)+tube(p,u,23,13,-4,12)
 holes=[]
 for deg in range(0,360,20):
  holes.append(box([0,41,0],[24,27,9],3).rotate([deg,0,0]).translate(p))
  holes.append(box([sign*21,63,0],[20,20,11],3).rotate([deg,0,0]).translate(p))
 put(0,0,drill(shell,holes))
 for y,z0 in circle(2,76,1.32):
  r=p+Y*y+Z*z0
  put(0,0,hull(rod(r,u,11,0,19),rod(p+(Y*y+Z*z0)*.77,u,13,0,19))-hole(r,X,5.5))
for y,z0 in circle(4,67,.47):bolt(0,a+y*Y+z0*Z,-X,-186,-42,3)
i=new('Stator alternator','Pachet de tole cu canale interioare și muchii stratificate','alt')
collar(i,a,X,83,60,64,48,1)
for x in range(85,143,4):collar(i,a,X,x,1,65,63,3)
i=new('Înfășurări stator','Bucle de cupru la ambele capete ale statorului','alt')
for ang in np.linspace(0,2*pi,24,endpoint=False):
 u=Y*cos(ang)+Z*sin(ang);v=np.cross(X,u)
 for r in [49,53,57]:
  p=a+u*r+X*113
  sweep(i,5,path([p-X*30-v*8,p-X*48-v*8,p-X*48+v*8,p+X*48+v*8,p+X*48-v*8,p-X*31-v*8],9),1.85,8)
i=new('Rotor cu poli în gheară','Două semicarcase cu poli intercalați și bobină de excitație','alt')
collar(i,a,X,85,56,31,11,5)
for x,sign in [(78,1),(148,-1)]:
 p=a+x*X;collar(i,p,X,-4,8,42,10,3)
 for deg in range(0,360,60):
  put(i,3,hull(box([0,36,0],[10,14,22],2),box([sign*59,40,0],[4,7,6],1)).rotate([deg+15*sign,0,0]).translate(p))
i=new('Ax și inele colectoare','Ax central cu rulmenți, inele de cupru și distanțiere','alt')
put(i,182,rod(a,X,9,-23,181))
for x in [45,170]:collar(i,a,X,x,10,16,9,3)
for x in [150,159]:collar(i,a,X,x,7,13,9,5)
revise(827,'Consolă nervurată cu două brațe perforate și bază de prindere la bloc','alt')
for sign in [1,-1]:
 p=a+sign*76*(cos(1.32)*Y+sin(1.32)*Z)
 for x in [65,148]:
  q=p+X*x
  put(827,199,hull(rod(q,X,13,0,12),box(q+Y*(112-sign*19),[14,17,50],3))-hole(q,X,5.5))
 bolt(827,p,-X,-183,-44,5)
revise(383,'Corp de pompă cu cameră cilindrică, racorduri și capac posterior','servo')
revise(384,'Rezervor cilindric cu gât, capac bombat și tijă centrală','servo')
i=new('Fulie servodirecție','Coroană profilată, trei deschideri de acces și șuruburi de butuc','servo')
rim(i,h,71)
put(i,180,drill(tube(h,X,66,10,-8,-3),[hole(h+y*Y+z*Z,X,14) for y,z in circle(3,43)]))
radial(i,h,-X,23,-7,9,3,4,pi/3)
put(383,199,tube(h,X,49,36,29,79)+tube(h,X,33,12,16,33)+tube(h,X,48,10,76,85))
radial(383,h,X,42,28,85,6,3)
put(383,182,rod(h,X,10,-13,82))
for sign in [-1,1]:
 p=h+V(52,0,sign*23)
 hexnut(383,p,-Y,40,15,12,5,183);collar(383,p,-Y,55,14,7,4,182)
i=new('Rotor cu palete','Rotor cu zece canale radiale, palete și inel de ghidare','servo')
p=h+X*35
collar(i,p,X,0,35,36,32,182)
o=tube(p,X,24,10,0,35)
for deg in range(0,360,36):
 o-=box([18,24,0],[40,20,3.2],.4).rotate([deg,0,0]).translate(p)
 put(i,3,box([17,23,0],[32,17,3],.3).rotate([deg,0,0]).translate(p))
put(i,182,o)
p=h+V(57,0,43)
turn(384,180,p,Z,[(0,0),(35,0),(45,11),(45,87),(48,90),(48,94),(42,94),(42,13),(31,5),(0,5)])
turn(384,3,p,Z,[(4,96),(35,96),(48,91),(49,96),(36,101),(4,101)])
put(384,182,rod(p,Z,4,0,112));hexnut(384,p,Z,101,12,9,4,185)
i=new('Filtru servodirecție','Cartuș inelar cu pliseuri radiale, talere și arc','servo')
for l in [12,47]:collar(i,p,Z,l,3,38,12,3)
for deg in range(0,360,6):put(i,183,box([26,0,31],[21,1.2,33],.45).rotate([0,0,deg]).translate(p))
spring(i,p+Z*50,10,1.5,43,9)
# Cooling matrix and tanks
revise(971,'Radiator cu tuburi orizontale, lamele pliate și două bazine sertizate','rad')
revise(972,'Deflector cu tranziție rectangulară spre deschiderea circulară a ventilatorului','rad')
p=V(-468,0,131)
for sign in [-1,1]:
 q=p+Y*sign*309
 put(971,185,box(q,[52,45,451],13)+box(q-Y*sign*19,[59,9,458],4))
 for z0 in range(-212,215,19):put(971,3,box(q-Y*sign*17+Z*z0,[61,16,8],2))
 put(971,3,box(p+sign*Z*224,[43,582,9],2))
for z0 in range(-208,209,13):put(971,1,box(p+Z*z0,[34,581,4],1.3))
i=new('Lamele radiator','Bandă de aluminiu pliată între tuburile orizontale','rad')
for n in range(32):
 y=np.linspace(-286,286,181);z0=131-208+13*n+np.where(np.arange(181)%2,11,2)
 v=np.array([np.c_[y*0+x,y,z0] for x in [-484,-452]])
 j=np.arange(180);f=np.vstack([np.c_[j,j+1,j+181],np.c_[j+1,j+182,j+181]])
 add(i,3,v.reshape(-1,3),np.tile([0,0,1.],(362,1)),f)
i=new('Racorduri radiator','Gulere pentru furtunuri, dop de golire și racord de aerisire','rad')
for sign in [-1,1]:
 q=V(-446,sign*305,131+sign*175)
 collar(i,q,X,0,32,17,14,185);collar(i,q,X,26,4,19,17,185)
hexnut(i,V(-468,-309,-94),-Z,0,9,10,3,180)
collar(i,V(-468,308,355),Z,0,15,5,3,185)
# Split shroud and circular guard
p=V(-435,0,201)
collar(972,p,X,0,50,218,214,185) 
for sign in [-1,1]:
 q=box([-436,sign*242,139],[8,84,424],3)-rod(p,X,215,-20,20)
 put(972,185,q)
put(972,185,box([-436,0,139],[6,405,428],2)-rod(p,X,215,-20,20))
for j,sign in [(975,1),(976,-1)]:
 revise(j,'Furtun curbat, racord cu nervură și coliere cu șurub. Traseu orientativ','rad')
 start=V(-421,sign*305,131+sign*175)
 end=V(-310,49,300) if sign>0 else V(-306,-103,245)
 pts=[start,start+X*52,[-360,322,366],[-305,319,386],[-290,100,377],end] if sign>0 else [start,start+X*42,[-324,-302,-16],[-307,-152,-30],[-306,-103,15],end]
 sweep(j,14,path(pts,30),18,20)
 collar(j,start,X,0,10,20,18,182);bolt(j,start+Z*19,Y,-8,8,2.1)
assert set(desc)=={i for i,m in D}==set(tags)
json.dump(dict(names=names,tags=tags,keys={g['nodes'][i]['name']:i for i in desc if i<1343},C=C.tolist(),R=R.tolist(),length=length,angles=arcs),open('parts.json','w'),ensure_ascii=False,indent=2)
pickle.dump((D,desc),open('delta','wb'))
print('total',len(desc),len(names))
