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
 i=1301+len(names);names[i]=name;tags[i]=tag;desc[i]=t;return i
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
# Ports follow the same local datum as the V13 prechambers
a=unit(V(0,.52,1));B=np.cross(a,X);xs=np.arange(-2,3)*97
origins=[V(x,24,237) for x in xs]
starts=[V(-200+33*k,177,183) for k in range(5)]
revise(815,'Portinjector 1 cu locaș de arc, racord de presiune, hexagon și două ștuțuri de retur','jet')
revise(817,'Conductă cilindru 1 cu două piulițe de racord și coturi tangente','pipe')
revise(816,'Patru furtunuri între injectoare, dop terminal și linie de întoarcere spre filtru','pipe')
revise(818,'Bride din două jumătăți cu bucșe individuale și șuruburi de strângere','pipe')
traces=[];jets=[]
for k,(p,s) in enumerate(zip(origins,starts)):
 label=str(k+1);j=815 if k==0 else new('Portinjector '+label,desc[815].replace(' 1 ',' '+label+' '),'jet')
 tip=new('Duză '+label,'Corp cilindric în trepte, canal axial și capăt conic în precameră','tip')
 needle=new('Ac pulverizator '+label,'Tijă cu ghidaj mărit, umăr de presiune și vârf îngustat','tip')
 sp=new('Arc și tijă injector '+label,'Arc elicoidal de presiune, împingător, pastilă de reglaj și ghidaj','jet')
 sleeve=new('Piuliță duză '+label,'Manșon filetat cu umăr de reținere și șaibă de etanșare','jet')
 jets.append([j,tip,needle,sp,sleeve])
 turn(tip,182,p,a,[(1.2,65),(3.1,65),(5.5,68),(5.5,87),(8.2,87),(8.2,100),(3.1,100),(3.1,81),(2.6,79),(2.6,72),(1.2,68)])
 turn(needle,3,p,a,[(0,64),(1.08,64),(1.08,68),(2.2,72),(2.2,80),(3,81),(3,98),(1.9,100),(1.9,103),(0,103)])
 turn(sleeve,3,p,a,[(5.6,85),(9.7,85),(10.7,87),(10.7,104),(11.3,105),(11.3,111),(8.4,111),(8.4,87),(5.6,87)])
 collar(sleeve,p,a,83.5,1.5,9,5.6,5)
 for z in np.arange(88,104,1.5):collar(sleeve,p,a,z,.75,11.1,10.6,182)
 turn(j,182,p,a,[(3,100),(8.25,100),(8.25,111),(11,111),(11,122),(9.8,124),(9.8,141),(11.5,143),(11.5,154),(8.8,157),(8.8,164),(6,166),(6,178),(4,180),(1.2,180),(1.2,148),(6.1,148),(6.1,109),(3,109)])
 hexnut(j,p,a,114,10,12.7,9.7,3)
 for z in range(167,178):collar(j,p,a,z,.52,6.45,5.9)
 for side in (-1,1):
  u=unit(X*side+.6*a)
  turn(j,200,p+a*146,u,[(1,9),(3,9),(3,16),(2.3,17),(2.3,20),(2.7,20),(2,23),(1,23)])
 turn(sp,182,p,a,[(0,103),(2.7,103),(2.7,110),(5.7,111),(5.7,113),(0,113)])
 put(sp,3,rod(p,a,5.8,145,148))
 t=np.linspace(0,16*pi,145);sweep(sp,10,p+np.outer(np.linspace(114,144,len(t)),a)+4.4*(np.outer(np.cos(t),X)+np.outer(np.sin(t),B)),1,9)
 line=817 if not k else new('Conductă presiune '+label,desc[817].replace(' 1 ',' '+label+' '),'pipe')
 q=p+177*a
 for loc,axis in [(s,Z),(q,a)]:
  hexnut(line,loc,axis,0,14,9.8,3.2,183)
  collar(line,loc,axis,14,4,6.4,3.05)
  collar(line,loc,axis,-1,2.4,8.5,3.05)
 # intermediate lanes below manifold, then rise through runner gaps
 x=p[0]-46;y=181-10*k;z=262-9*k
 tr=path([s,s+Z*31,[s[0],y,z],[x,y,z],[x,155,301],[x,135,388],[x,138,444],p+224*a,q],22)
 traces.append(tr);sweep(line,182,tr,3)
 if k:
  h=origins[k-1]+146*a;u=p+146*a
  sweep(816,14,path([h+unit(X+.6*a)*17,h+X*31+a*19,h+X*48+a*23,u-X*31+a*19,u+unit(-X+.6*a)*17],14),3.7)
put(816,14,rod(origins[-1]+146*a,unit(X+.6*a),3.8,16,30))
h=origins[0]+146*a
sweep(816,14,path([h+unit(-X+.6*a)*17,h-X*34+a*21,[-274,130,394],[-284,179,311],[-275,229,290]],21),3.7)
for k in range(2):
 group=starts[k*2:k*2+(2 if k==0 else 3)];mid=np.mean(group,axis=0)+Z*23
 for s in group:collar(818,s,Z,19,8,6,3,14)
 for sign in (-1,1):
  base=box(mid+sign*Y*3.65,[(len(group)-1)*33+20,7,8],1.3)
  put(818,185,drill(base,[hole(s,Z,6,34)for s in group]))
 for s in group[:-1]:bolt(818,s+X*16.5+Z*23,Y,-9,8,2.1)
revise(810,'Carter nervurat, axe de antrenare aliniate cu pinionul V13 și cinci puțuri pentru elementele de pompare','pump')
revise(811,'Primul racord de refulare cu soclu canelat, scaun și inel de etanșare','pump')
revise(812,'Carcasă de regulator cu nervuri, capac posterior și șuruburi de reglaj','control')
revise(813,'Două calote ambutisate cu margine sertizată și ștuț de vacuum cotit','control')
revise(814,'Pompă de alimentare cu flanșă ovală, două racorduri, dop și traseu spre filtru','control')
datum=V(-265,155,83)
case=hull(box([-133,178,74],[190,79,80],14),box([-133,177,142],[182,58,18],6))
case+=box([-133,177,147],[182,67,13],3)
case+=rod(datum,X,34,2,47)
for x in np.arange(-216,-44,33):
 case+=box([x,178,96],[7,83,98],3)
for s in starts:case+=rod(s,Z,15,-58,-28)
put(810,199,drill(case,[rod(s,Z,10.5,-90,0)for s in starts]+[hole(datum,X,14,251)]))
fl=new('Flanșă antrenare','Trei urechi de reglaj cu fante oblonge și bucșă de centrare','pump')
plate=rod(datum,X,40,-4,6)
for y,z0 in circle(3,49,.16):
 w=datum+V(0,y,z0);u=unit(V(0,-z0,y))
 plate+=hull(rod(w,X,11,-4,6),rod(datum,X,28,-4,6))
 plate-=hull(hole(w+4*u,X,4.6),hole(w-4*u,X,4.6))
 bolt(fl,w,X,-12,6,4)
put(fl,0,plate-hole(datum,X,17))
shaft=new('Ax pompă','Capăt canelat, umăr de ghidaj și cinci excentrice simplificate','pump')
put(shaft,182,rod(datum,X,10,-32,240))
for y,z0 in circle(18,10):put(shaft,3,rod(datum+V(0,y,z0),X,1.3,-29,-10,8))
for k,s in enumerate(starts):
 l=811 if k==0 else new('Racord refulare '+str(k+1),desc[811].replace('Primul racord','Racord'),'pump')
 pl=new('Element pompare '+str(k+1),'Cămașă cu canal axial, plonjor, taler inferior și arc de revenire schematic','pump')
 collar(l,s,Z,-33,9,13,5,183);collar(l,s,Z,-24,12,10,4,182)
 collar(l,s,Z,-12,13,7,2,3);collar(l,s,Z,-12,2,8,6,5)
 for y,z0 in circle(24,10):put(l,182,rod(s+V(y,z0,0),Z,.68,-23,-13,7))
 for z0 in range(-9,0,2):collar(l,s,Z,z0,.8,7.45,6.8,182)
 collar(pl,s,Z,-59,26,10,4,3);put(pl,182,rod(s,Z,3.8,-84,-35));put(pl,183,rod(s,Z,9.5,-84,-81))
 spring(pl,s-Z*81,7,1,22,6)
 put(shaft,3,rod(V(s[0],155,83),X,13,-8,8))
lid=new('Capac lateral pompă','Tablă ambutisată cu rebord, garnitură și șase puncte de fixare','pump')
put(lid,14,box([-133,220,89],[177,2,79],1))
put(lid,182,box([-133,222,89],[177,3,79],1.4)+box([-133,224,89],[153,10,57],4))
for x in [-211,-133,-55]:
 for z in [56,122]:bolt(lid,V(x,222,z),Y,-7,2,2.8)
bad=new('Plăcuță pompă','Plăcuță fără serie inventată și două nituri','pump')
put(bad,180,box([-98,230,92],[53,2,28],.8))
for x in [-120,-76]:put(bad,183,rod(V(x,231,92),Y,1.6,-1,1))
housing=hull(box([7,181,81],[85,101,96],18),box([-14,177,128],[52,84,66],13))
for x in [-33,19,44]:housing+=box([x,182,84],[6,108,97],3)
put(812,199,housing)
put(812,182,box([51,181,83],[8,95,89],4))
for y,z0 in circle(6,42):bolt(812,V(54,181+y,83+z0),X,-9,2,3.2)
for z in [71,98]:
 w=V(55,180,z);hexnut(812,w,X,0,9,10,4,183);bolt(812,w,X,0,23,4)
u=V(-7,171,156)
turn(813,183,u,Z,[(0,0),(26,0),(33,8),(33,14),(30,14),(28,21),(18,26),(0,26)])
collar(813,u,Z,10,3,35,32,3)
sweep(813,185,path([u+Z*25,u+Z*36,u+Z*36+X*26],8),3.6)
arm=new('Pârghie accelerație','Braț embosat, articulație sferică, pivot și resort de revenire','control')
w=V(-9,236,117);v=w+V(53,0,43)
put(arm,183,hull(rod(w,Y,12,-2,3),rod(v,Y,7,-2,3))-hole(w,Y,5))
bolt(arm,w,Y,-24,5,4.6);put(arm,182,rod(v,Y,3,0,13)+dot(v+Y*13,5))
t=np.linspace(0,32*pi,250);sweep(arm,3,v+Y*5+np.outer(np.linspace(0,99,len(t)),-Z)+np.outer(4*np.sin(t),X)+np.outer(4*np.cos(t),Y),.8,8)
bolt(arm,v-Z*99,Y,-23,6,3)
w=V(-177,228,90)
put(814,199,hull(rod(w+X*26,Y,9,0,7),rod(w-X*26,Y,9,0,7),rod(w,Y,21,0,7))+rod(w,Y,18,0,38))
for sign in [-1,1]:
 bolt(814,w+X*26*sign,Y,-13,7,3)
 h=w+Y*23+sign*X*15;hexnut(814,h,Z,0,16,10,4,183);collar(814,h,Z,16,13,6,3,182)
hexnut(814,w,Y,38,10,15,3,182)
sweep(814,14,path([w+Y*23-X*15+Z*25,[-192,251,161],[-268,246,191],[-275,229,290]],24),5)
# Valve cover with five open injector wells
revise(798,'Capac scobit, cinci locașuri înclinate, gât pentru ulei și flanșă cu garnitură','air')
outer=box([-7,-5,374],[555,183,65],17)+box([-7,-2,347],[562,211,10],4)
inner=box([-7,-5,358],[539,168,82],14)
w=V(-179,-24,405)
outer+=rod(w,Z,36,-4,8)
cuts=[rod(p,a,19,83,224)for p in origins]
put(798,113,drill(outer-inner,[*cuts,hole(w,Z,27,19)]))
put(798,14,drill(box([-7,-2,342],[561,210,3],1)-inner,cuts))
for x in np.arange(-242,245,97):
 for y in [-98,94]:bolt(798,V(x,y,346),Z,-12,6,3.8)
revise(820,'Cinci canale arcuite aliniate la porturile din chiulasă, tălpi perforate și colector comun','air')
plenum=box([0,256,333],[494,73,81],26)-box([0,256,333],[483,62,70],21)
for x in xs:
 q=V(x,122,288)
 flange=hull(rod(q+X*32,Y,10,0,9),rod(q-X*32,Y,10,0,9),rod(q,Y,26,0,9))
 for sign in [1,-1]:
  flange-=hole(q+X*32*sign,Y,4.5);bolt(820,q+X*32*sign,Y,-12,9,4)
 put(820,199,flange-hole(q,Y,17))
 route=path([q,q+Y*35,V(x,200,379),V(x,253,379),V(x,256,355)],28)
 sweep(820,199,route,22,28);sweep(820,190,route[::-1],17,28)
 plenum-=rod(V(x,256,350),Z,17,0,36)
put(820,199,plenum)
assert set(desc)=={i for i,m in D}==set(tags)
json.dump(dict(names=names,tags=tags,jets=jets,lines=[l.tolist() for l in traces]),open('parts.json','w'),ensure_ascii=False,indent=2)
pickle.dump((D,desc),open('delta','wb'))
print('total',len(desc),len(names))
