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
 i=1238+len(names);names[i]=name;tags[i]=tag;desc[i]=t;return i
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
# Bottom end, all dimensions in mm
cr=new('Arbore cotit','Cinci manetoane decalate pe raza de 42 mm, șase fusuri paliere și contragreutăți profilate','crank')
main=new('Cuzineți de palier','Șase perechi cu fantă de ungere și orificiu radial','crank')
caps=new('Capace paliere','Punte curbată cu două șuruburi la fiecare palier','crank')
for x in ms:
 q=X*x
 put(cr,182,rod(q,X,28.98,-14,14,56)-hole(q,Z,2.4))
 for s in [-1,1]:
  o=tube(q,X,31.25,29,-12,12,52)-box(q-Z*s*23,[32,80,46.1])
  if s>0:o-=tube(q,X,30,27,-1.7,1.7,48)+hole(q,Z,2)
  put(main,77,o)
 cap=hull(box(q-Z*13,[23,121,26],5),box(q-Z*44,[22,72,17],6))-hole(q,X,31.3)
 for s in [-1,1]:
  e=q+Y*47*s;cap-=hole(e,Z,6,40);bolt(caps,e,-Z,-13,26,5.8)
 put(caps,28,cap)
put(cr,3,rod(zero,X,21,-344,-255)+rod(zero,X,31,-271,-254))
fl=rod(zero,X,36,255,276)+rod(zero,X,57,273,286)
for y,z in circle(8,44):fl-=rod(V(0,y,z),X,5.4,270,292)
put(cr,3,fl-rod(zero,X,15,262,290))
for k,x in enumerate(xs):
 angle=radians(17-144*[1,2,4,5,3].index(k+1));rad=sin(angle)*Y+cos(angle)*Z
 q=x*X;pin=q+42*rad;w=q+Z*(pin[2]+sqrt(149**2-pin[1]**2))
 v=unit(w-pin);perp=np.cross(v,X)
 checks.append([k+1,*pin,*w,np.linalg.norm(w-pin),w[2]+44.65])
 put(cr,182,rod(pin,X,23.98,-14,14,56)-hole(pin,Y,2.1))
 for s in [-1,1]:
  u=q+X*s*24.25
  t=hull(rod(u,X,35,-10.3,10.3),rod(u+rad*42,X,29,-10.3,10.3))
  pts=[u+73*(-cos(a)*rad+sin(a)*np.cross(X,rad)) for a in np.linspace(-.56,.56,10)]
  t+=hull(rod(u-rad*14,X,27,-9,9),*[rod(p,X,6,-9,9,16) for p in pts])
  put(cr,28,t)
 label=' '+str(k+1)
 i=new('Piston'+label,'Corp Ø86,97 mm, înălțime 74,65 mm, două degajări de supapă și trei canale pentru segmenți','piston')
 j=new('Segmenți'+label,'Două inele de compresie și raclor cu fante și rosturi decalate','piston')
 b=new('Bolț piston'+label,'Bolț tubular Ø26 × 55 mm și siguranțe laterale','piston')
 h=new('Bielă'+label,'Distanță între axe 149 mm, profil I și bucșă de picior','rod')
 f=new('Capac bielă'+label,'Semicerc inferior cu umeri și două șuruburi','rod')
 g0=new('Cuzineți bielă'+label,'Două semicuzinete pe maneton Ø47,96 mm','rod')
 R=43.485
 piston=revolve([(37,-30),(42,-30),(R,-28),(R,16),(43.32,23),(43.3,43.5),(42.25,44.65),(.01,44.65),(.01,34),(25,34),(35,28),(37,15)])
 piston+=hull(rod(zero,X,17,-29,29),box([0,0,26],[60,37,17]))
 piston-=hole(zero,X,13.01,52)
 for s in [-1,1]:
  piston-=box([s*38,0,-12],[21,47,51],8)
  piston-=rod(zero,X*s,14,27.5,46)
  piston-=c(20*s,0,44.65-(1.05 if s==-1 else 1.25),50,19.5 if s==-1 else 18,56)
  disc(b,w,X*s,14,12.2,27.5,1.25,3)
 piston-=box([0,0,-6],[24,56,65],4)
 for z,width in [(33,2.4),(27,2.1),(19.8,4)]:
  piston-=tube(zero,Z,45,39.7,z,z+width,80)
  seg=tube(zero,Z,43.495,39.8,z+.04,z+width-.04,80)-box([43,0,z+1],[10,.55,10],.1)
  if z<20:
   seg-=tube(zero,Z,45,41,z+1.1,z+2.9,80)
   piston=drill(piston,[rod(zero+Z*(z+2),V(a,b1,0),1.1,34,44,12) for a,b1 in circle(10,1)])
  put(j,182,seg.rotate([0,0,z*19]).translate(w))
 put(i,0,piston.translate(w));disc(b,w,X,13,7.5,-27.5,55)
 limb=hull(rod(pin+v*22,X,15,-3,3),rod(w-v*9,X,9,-3,3))
 for s in [-1,1]:
  limb+=hull(box(pin+v*23+perp*s*13,[19,5,9],2),box(w-v*10+perp*s*8,[17,5,7],2))
 limb+=rod(w,X,19,-11,11)+rod(pin,X,34,-12.5,12.5)
 for s in [-1,1]:
  p=pin+perp*s*31.5;limb+=rod(p,v,8.5,-17,20)
  limb-=hole(p,v,4.4);bolt(f,p,-v,-18,17,4.2)
 limb-=hole(w,X,15)+hole(pin,X,25.9)
 cut=pose(box([0,0,-35],[115,115,70]),pin,v)
 put(h,3,limb-cut);put(f,3,limb^cut);disc(h,w,X,15,13.02,-11,22,77)
 liner=tube(pin,X,25.85,24,-12,12,48)
 put(g0,182,liner-cut);put(g0,182,liner^cut)
print('pistons',len(names),flush=True)
for i,t in enumerate(['Bloc scobit cu cinci alezaje de 87 mm, suporți paliere, nervuri și canale de răcire','Baie cu puț adânc în față, pereți subțiri, flanșă perforată și nervuri','Bușon filetat cu șaibă și cap hexagonal','Garnitură perforată cu inele de foc și treceri pentru lichid','Chiulasă cu zece canale, ghiduri, locașuri pentru pre camere și lagăre de camă']):
 desc[793+i]=t;tags[793+i]='case'
block=box([0,0,13],[550,227,209],19)-box([0,0,-12],[521,205,213],12)
block+=box([0,0,155],[530,166,148],16)
block+=box([0,0,224],[553,208,22],6)
block+=box([0,0,-91],[553,247,12],4)
block-=box([0,0,-67],[520,204,115],8)
bores=[c(x,0,73,246,43.5,112)for x in xs]
through=[];bolts=[]
for x in ms:
 q=X*x
 block+=hull(box(q+Z*14,[24,130,27],4),box(q+Z*80,[20,200,40],4))
 for s in [-1,1]:
  bolts.append((x,63*s))
  through.append(c(x,s*63,180,405,6.3,20))
  through.append(c(x,s*32,178,286,5.5,16))
  block+=hull(box(q+V(0,s*110,-69),[9,15,37]),box(q+V(0,s*81,207),[13,14,30]))
  block+=c(x,s*63,180,234,13)
for x in xs:
 for s in [-1,1]:
  block+=hull(box([x,88*s,153],[65,13,87],6),box([x,71*s,171],[78,18,98],6))
  q=V(x,0,156)
  block+=rod(q,Y*s,23,85,101)
  block-=rod(q,Y*s,18,91,107)
  put(793,183,rod(q,Y*s,17.9,91,99)-rod(q,Y*s,15,96,101))
  through.append(box([x,53*s,228],[29,7,48],3))
for s in [-1,1]:
 block+=box([0,s*112,4],[525,10,9])
 block+=box([0,s*94,113],[520,10,8])
 for x in [-177,120]:
  block+=hull(box([x,124*s,6],[66,29,53],7),box([x,96*s,51],[71,24,78]))
  for xx in [-19,19]:block-=rod(V(x+xx,0,10),s*Y,6,117,148)
block=drill(block,bores+through+[hole(zero,X,31.3,310)])
sumpHoles=[(x,s*116)for s in [1,-1] for x in np.linspace(-254,254,10)]+[(s*268,y)for s in [1,-1] for y in [-75,-25,25,75]]
block=drill(block,[c(x,y,-103,-74,3.8,16) for x,y in sumpHoles]);put(793,108,block)
sump=box([0,0,-102],[553,247,10],4)+box([0,0,-115],[536,218,40],12)
sump+=hull(box([-150,0,-189],[188,184,37],14),box([-142,0,-127],[246,213,32],12))
sump-=box([0,0,-107],[523,202,45],10)+hull(box([-150,0,-188],[177,173,29],12),box([-142,0,-117],[233,200,30],10))
screws=new('Fixări baie ulei','Șuruburi și șaibe perimetrale','case')
for x,y in sumpHoles:bolt(screws,V(x,y,-107),-Z,-19,0,3.4)
for y in [-74,-49,-24,24,49,74]:
 sump+=box([-149,y,-208],[166,5,7],2)
 sump+=box([109,y,-136],[262,5,7],2)
for x in [-220,-182,-144,-106,-68]:
 for s in [1,-1]:sump+=hull(box([x,91*s,-190],[7,10,14]),box([x,107*s,-128],[8,10,16]))
sump+=c(-132,0,-213,-203,15)
put(794,0,drill(sump,[c(x,y,-115,-90,4,16) for x,y in sumpHoles]+[c(-132,0,-218,-193,7.5)]))
put(795,3,c(-132,0,-222,-214,11.5,6)+c(-132,0,-215,-199,7.4));put(795,77,c(-132,0,-214,-213,13))
gask=drill(box([0,0,236.2],[549,205,2.4],1),through+[c(x,0,232,241,45.2,96)for x in xs]);put(796,111,gask)
for x in xs:disc(796,X*x,Z,45.2,43.95,235,2.4,182,96)
head=box([0,0,282],[554,218,89],10)+box([0,0,245],[553,210,15.2],5)
head+=box([0,0,327],[562,207,54],9)-box([0,0,346],[537,179,73],7)
head+=box([0,0,347],[562,218,12],4)-box([0,0,347],[535,179,20])
cuts=through[:]
cam=new('Arbore cu came','Ax unic cu zece came profilate, șase fusuri și capăt pentru pinion','head')
camcaps=new('Lagăre arbore cu came','Șase capace cu alezaj și prinderi laterale','head')
headbolts=new('Șuruburi chiulasă','Reazeme în locașuri frezate pe două rânduri','head')
precam=new('Precamere diesel','Camere înclinate cu duză inferioară, scaun și gât de injector','head')
put(cam,3,rod(V(0,0,356),X,11.8,-316,260,48))
for x,y in bolts:
 cuts.append(c(x,y,300,371,11));bolt(headbolts,V(x,y,300),Z,-83,0,5.9)
for x in ms:
 p=V(x,0,356)
 head+=box(p-Z*24,[19,79,48],4)
 cuts.append(hole(p,X,15,13));put(cam,182,rod(p,X,14.95,-10,10))
 put(camcaps,0,hull(box(p+Z*6,[18,83,12]),rod(p,X,23,-9,9))-hole(p,X,15)-box(p-Z*18,[29,101,36]))
 for s in [1,-1]:bolt(camcaps,p+Y*32*s,Z,-15,13,4)
for k,x in enumerate(xs):
 p=V(x,24,237);a=unit(V(0,.52,1))
 cuts.append(rod(p,a,12,-2,146))
 put(precam,183,pose(lat([(1,0),(6,0),(10,9),(11.9,20),(11.9,81),(9,85),(6,85),(6,33),(8,22),(4,9),(1,4)],36),p,a))
 for s in [1,-1]:
  idn=' '+str(k+1);tag='admisie' if s==1 else 'evacuare'
  vi=new('Supapă '+tag+idn,'Taler profilat, tijă și canal pentru pene','head')
  si=new('Arc '+tag+idn,'Arc elicoidal de supapă cu taler, ghid și tachet','head')
  p=V(x-s*20,-5,237.4);rr=19 if s==1 else 17.5
  cuts+=[rod(p,Z,rr,-1,4),rod(p,Z,rr-3,3,32),rod(p,Z,6,30,89)]
  q=V(x,s*111,288 if s>0 else 282)
  head+=rod(q,Y*s,24,-15,11)
  cuts.append(hull(rod(p,Z,rr-3,22,32),rod(q,Y*s,16,-24,14)))
  put(vi,182,pose(lat([(.05,.4),(rr-1,.4),(rr,1.3),(rr,2.9),(rr-4,5.2),(7,7.5),(4,11),(4,88),(3.3,89),(4,90),(4,95),(.05,95)],48),p))
  disc(si,p,Z,6,4.1,38,38,77);disc(si,p,Z,13,4,72,2,3)
  spring(si,p+Z*74,10.6,1.48,24,5.2)
  disc(si,p,Z,13,4,98,2,3)
  # Cam lobes use a static unloaded pose. No driving constraints.
  y=V(p[0],0,356);phi=radians((k*72+s*49)%160-80)
  put(cam,76,hull(rod(y,X,15,-8.5,8.5),rod(y+13*(Y*sin(phi)+Z*cos(phi)),X,9,-8.5,8.5)))
  put(si,3,rod(p,Z,14.2,100,103.5)-rod(p,Z,11,99,102))
put(797,112,drill(head,cuts))
print('block and head',len(names),flush=True)
# Two rows of rollers, closed path tangent to three pitch circles
centers=[V(-301,0,0),V(-301,155,83),V(-301,0,356)]
teeth=[19,38,38]
def contour(pitch):
 radii=np.array([pitch/(2*sin(pi/n))for n in teeth])
 angles=[]
 for j,p in enumerate(centers):
  dlt=centers[(j+1)%3]-p
  angles.append(atan2(dlt[2],dlt[1])-acos((radii[j]-radii[(j+1)%3])/np.linalg.norm(dlt)))
 arcs=[]
 for j,p in enumerate(centers):
  a0=angles[j-1];a1=a0+(angles[j]-a0)%(2*pi)
  arcs.extend([p+radii[j]*(Y*cos(a)+Z*sin(a))for a in np.linspace(a0,a1,140)])
 pts=np.array(arcs+[arcs[0]]);return pts,np.r_[0,np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))],radii
pitch=9.525
for step in range(14):
 pts,distance,radii=contour(pitch);pitch=distance[-1]/126
for n,p,r,title in zip(teeth,centers,radii,['Pinion arbore cotit','Pinion pompă injecție','Pinion arbore cu came']):
 i=new(title,'Pinion dublu cu '+str(n)+' dinți și butuc de centrare','chain')
 points=[]
 for j in range(n):
  for f,h in [(-.5,-2.8),(-.28,-2.3),(-.12,1.9),(.12,1.9),(.28,-2.3)]:
   t=(j+f)*2*pi/n;points.append(((r+h)*cos(t),(r+h)*sin(t)))
 tooth=md.CrossSection(np.array(points)).extrude(4.5)
 bore=20 if n==19 else 12
 for s in [-1,1]:
  o=pose(tooth,p+X*(s*4.6-2.25),X)-hole(p,X,bore)
  if n==38:
   for y,z in circle(6,r*.62):o-=hole(p+Y*y+Z*z,X,11)
  put(i,76,o)
 disc(i,p,X,bore+4,bore,-9,10+ (24 if p[1] else 0),182)
 if n==38:bolt(i,p,-X,-6,9,8)
chain=new('Lanț duplex','126 de pași cu role, bolțuri transversale și eclise decalate','chain')
path=np.array([np.interp(np.arange(126)*pitch,distance,c1)for c1 in pts.T]).T
for j,p in enumerate(path):
 q=path[j-1]
 put(chain,182,rod(p,X,1.65,-10,10,10))
 for s in [-1,1]:
  put(chain,3,rod(p,X*s,2.7,1.3,7.8,12))
  for d1 in [1,8]:
   t=d1+.82*(j%2)
   put(chain,183,hull(rod(p,X*s,3.55,t,t+.77,10),rod(q,X*s,3.55,t,t+.77,10)))
guides=new('Patine distribuție','Ghidaje de lanț pe ramurile drepte','chain')
for j in [1,2]:
 ix=np.argmax(np.linalg.norm(np.diff(pts[140*j-1:140*j+1],axis=0),axis=1))
 p,q=pts[140*j-1],pts[140*j]
 n=unit(np.cross(q-p,X))
 for h,m in [(7,4),(12,0)]:
  put(guides,m,hull(*[rod(p+(q-p)*a+n*h,X,3,-10,10)for a in [.15,.85]]))
# Hollow front cover
desc[801]='Capac de distribuție évidat cu degajări pentru cei trei arbori și bordură de etanșare'.replace('évidat','scobit');tags[801]='chain'
def lid(k):
 return hull(*[rod(o,X,r+19-k,-18+k,27,48)for o,r in zip(centers,radii)],box([-294,0,-71],[43-k,184-2*k,48],8))
body=lid(0)-lid(5).translate([5,0,0])
for j,p in enumerate(centers):
 r=[22,14,14][j]
 body-=hole(p,X,r);body+=tube(p,X,r+6,r,-23,-16)
for a,b in [((-301,-38,-2),(-301,-67,340)),((-301,49,330),(-301,178,98)),((-301,42,-17),(-301,160,29))]:
 for t in [.1,.45,.86]:
  p=np.array(a)*(1-t)+np.array(b)*t
  body+=rod(p,X,9,-20,26);body-=hole(p,X,4);bolt(801,p,-X,-22,20,3.8)
put(801,0,body)
assert len(names)==63
assert set(desc)=={i for i,m in D}==set(tags)
json.dump(dict(names=names,tags=tags,checks=checks,pitch=pitch),open('parts.json','w'),ensure_ascii=False,indent=2)
pickle.dump((D,desc),open('delta','wb'))
print('total',len(desc),sum(len(f)for l in D.values() for _,_,f in l),pitch)
