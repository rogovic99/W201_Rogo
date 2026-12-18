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
def shell(pts,z,h,r=6,delta=0):
 pts=np.array(pts,float);pts=pts if np.sum(pts[:,0]*np.roll(pts[:,1],-1)-pts[:,1]*np.roll(pts[:,0],-1))>0 else pts[::-1];u=md.CrossSection(pts).offset(-r).offset(r+delta)
 return u.extrude(h).translate([0,0,z])
def pin(i,p,a,H,r=6,e=0):
 a=unit(a)
 put(i,3,rod(p,a,r,-H-7,H+13)+rod(p,a,1.76*r,-H-10,-H-2,6)+tube(p,a,1.72*r,r-.2,H+2,H+10,6))
 for s in [-1,1]:
  b=p+(X if abs(a[0])<.9 else Y)*e
  put(i,3,rod(b,a,2*r+e*1.6,s*H-1.6,s*H+1.6)-hole(p,a,r))
def bush(i,p,a,R,H,r=6):
 put(i,2,tube(p,a,R,R-3,-H+3,H-3))
 put(i,3,tube(p,a,r+3,r+.15,-H-2,H+2))
 t=R-3
 put(i,14,pose(lat([(r+3,-H),(t-3,-H),(t,-H+2),(t,-H+4),(t-1,-H+5),(t-1,-H+7),(t,-H+8),(t,H-8),(t-1,H-7),(t-1,H-5),(t,H-4),(t,H-2),(t-3,H),(r+3,H)],40),p,a))
def front(i):
 for k,t in enumerate(['Coajă ambutisată cu rebord, scaun inelar și locaș pivot','Bucșe cu flanșe, miez tubular și caneluri','Șuruburi cu discuri excentrice','Pivot presat cu burduf etajat și guler metalic','Portbutuc cu fus în trepte, urechi găurite și clemă despicată','Bolț transversal prin clema pivotului','Levier curbat cu două prinderi și locaș conic','Șuruburi cu șaibe la baza levierului']):desc[i+k]=t
 pts=[[-1639,401],[-1594,401],[-1577,414],[-1552,394],[-1510,378],[-1418,397],[-1335,419],[-1260,420],[-1213,395],[-1172,400],[-1167,435],[-1208,467],[-1310,500],[-1396,538],[-1433,580],[-1474,584],[-1500,536],[-1594,506],[-1637,456]]
 p=V(-1456,574,184);s=V(-1505,440,0)
 b=shell(pts,164,29,14)-shell(pts,169,32,14,-5)
 b+=shell(pts,190,5,14,3)-shell(pts,189,8,14,-5)
 b+=pose(lat([(25,164),(48,164),(60,179),(62,193),(58,199),(41,199),(34,207),(29,209),(25,206)]),s)
 b-=rod(s,Z,25,155,220)
 b+=rod(p,Z,31,-21,14)
 b-=hole(p,Z,22)
 for x in [-1616,-1190]:
  q=V(x,400,190);b+=rod(q,X,28,-30,30);b-=hole(q,X,25,39)
  bush(i+1,q,X,25,33,7);pin(i+2,q,X,39,7,5)
 for x,y in [(-1580,463),(-1408,453),(-1303,454),(-1510,505)]:
  b-=hole(V(x,y,176),Z,7)
 for a,v in [((-1435,425,168),(-1231,449,168)),((-1429,502,169),(-1325,471,169)),((-1590,480,169),(-1530,507,169))]:
  b+=hull(dot(a,6),dot(v,5))
 put(i,2,b)
 put(i+3,28,pose(lat([(.1,-27),(15,-27),(23,-23),(24,-19),(22,-17),(22,15),(18,18),(.1,18)]),p))
 put(i+3,14,pose(lat([(9,14),(20,14),(21,17),(19,19),(21,22),(19,25),(14,27),(13,31),(10,32),(9,31)]),p))
 put(i+3,3,rod(p,Z,9,13,64)+tube(p,Z,21.5,20,16,18))
 u=V(-1456,587,305);q=V(-1456,574,230);a=V(-1499,596,371);b=V(-1429,596,371);t=V(-1466,589,422)
 body=rod(u,Y,43,-10,15)
 for v,w,r,R in [(q,u,19,32),(a,u,15,29),(b,u,15,29),(t,u,14,27)]:
  body+=hull(rod(v,Y,r,-9,9),rod(w,Y,R,-9,10))
 body+=rod(q,Z,20,-16,19);body-=hole(q,Z,9.2);body-=box(q-Y*16,[3,21,50],.5)
 body-=hole(q-Y*11,X,5.3);pin(i+5,q-Y*11,X,22,5)
 for v in [a,b]:body-=hole(v,Y,6.6)
 body-=hole(t,X,6.6)
 w=V(-1304,557,295);j=V(-1421,564,265);k=j+Z*40
 lever=hull(rod(j,Y,14,-10,10),rod(k,Y,14,-10,10))
 line=[(j,14),(j+V(31,-13,4),13),(w+V(-37,-6,-3),11),(w,15)]
 for (f,r),(l,h) in zip(line,line[1:]):lever+=hull(dot(f,r),dot(l,h))
 lever+=rod(w,Z,17,-12,12);lever-=pose(c(0,0,-22,22,6,36,9),w)
 for v in [j,k]:
  body+=hull(rod(v,Y,14,10,31),rod(u,Y,27,-10,9));body-=hole(v,Y,5.5)
  lever-=hole(v,Y,5.5);pin(i+7,v+Y*11,Y,23,5)
 put(i+6,28,lever);put(i+4,28,body)
 put(i+4,3,pose(lat([(.1,10),(25,10),(25,15),(19,19),(19,41),(17,44),(17,67),(13,70),(13,92),(11,94),(.1,94)]),u,Y))
def rear(i):
 for k,t in enumerate(['Portfuzetă cu alezaj, nervuri și urechi de legătură',None,'Articulație transversală cu etanșări laterale','Braț ambutisat cu scaun de arc și furcă pentru amortizor','Axe cu șaibe și piulițe','Scut profilat cu orificiu de drenaj și cleme','Braț de cambrare arcuit cu profil deschis','Bolțuri transversale în bucșele de cambrare','Tirant superior profilat cu margini întoarse','Bolțuri și șaibe la tirant','Bieletă de convergență cu cap sferic și bucșă','Fixări pe axa celor două articulații','Tirant inferior cu nervură centrală și ochiuri','Bolțuri tirant inferior','Înveliș curbat cu secțiune deschisă']):
  if t:desc[i+k]=t
 u=V(1209,554,305);a=V(1145,335,255);b=V(1209,565,190);s=V(1110,450,0);d0=V(1310,565,250)
 bush(i+2,b,X,24,24);bush(i+3,a,X,25,36)
 pin(i+4,a,X,42);pin(i+4,b,X,36)
 pts=[[1111,333],[1177,333],[1197,380],[1230,442],[1327,536],[1338,580],[1280,581],[1243,563],[1239,582],[1183,582],[1176,540],[1102,517],[1050,493],[1038,447],[1056,403],[1096,381]]
 # Tablă înclinată între cele două articulații
 def tilt(o):return o.transform([[1,0,0,0],[0,1,0,0],[0,-.28261,1,325.675]])
 arm=tilt(shell(pts,0,36,13)-shell(pts,4,42,13,-4))
 arm+=tilt(shell(pts,33,4,13,2)-shell(pts,32,8,13,-4))
 arm+=rod(a,X,28,-32,32);arm-=hole(a,X,25)
 arm+=pose(lat([(26,196),(51,196),(58,209),(62,257),(59,277),(38,277),(32,283),(25,283),(25,274),(52,270),(54,255),(51,211),(26,202)]),s)
 arm-=rod(s,Z,26,164,293)
 for x,y,r in [(1192,445,12),(1120,378,8),(1246,506,10)]:arm-=hole(V(x,y,217),Z,r,100)
 for v,r,w in [(b,18,29),(d0,15,23)]:
  arm-=box(v+Z*19,[2*w-7,54,102],2)
  for sign in (-1,1):
   q=v+X*w*sign;arm+=hull(rod(q,X,r,-3,3),rod(q-Y*32+Z*(7 if r==18 else -55),X,14,-3,3))
  arm-=hole(v,X,6.4)
 put(i+3,2,arm)
 cover=tilt(shell(pts,-6,16,15,3)-shell(pts,-3,22,15,-.5))
 cover-=hole(V(1110,450,190),Z,32,55)
 for q in [b,d0]:cover-=box(q,[43,62,220],4)
 put(i+5,4,cover)
 for x,y in [(1073,433),(1193,486),(1143,368)]:
  put(i+5,3,rod(V(x,y,325.675-.28261*y),Z,5,-8,3,6))
 carrier=rod(u,Y,54,-22,27)+rod(u,Y,59,18,24)
 carrier+=hull(rod(b,X,28,-24,24),rod(u,Y,37,-12,12))
 carrier-=hole(b,X,24)
 links=[(V(1330,335,425),V(1254,530,440),X,X,V(0,0,17)),(V(1000,530,455),V(1174,560,440),Y,Y,V(2,-11,-6)),(V(1425,300,315),V(1335,513,280),Y,Y,V(0,0,0)),(V(985,400,290),V(1100,570,215),X,unit(V(3,-2,0)),V(0,0,0))]
 for j,(p,q,e,f,bow) in enumerate(links):
  k=i+6+2*j;v=unit(q-p);h=unit(np.cross(v,Z));t=unit(np.cross(h,v))
  for sign in [-1,1]:
   l=q+f*sign*23
   if j==2 and sign==-1:continue
   carrier+=hull(rod(l,f,14,-4,4),rod(u+(q-u)*.42,Y,19,-9,9))
  carrier-=hole(q,f,6.4)
  carrier-=rod(q,f,22,-18,18)
  bush(k,p,e,20,19);pin(k+1,p,e,24,6,3 if j==2 else 0)
  if j==2:
   put(k,3,rod(p,v,8,17,np.linalg.norm(q-p)-12)+rod(p,v,11,45,158,8))
   put(k,28,dot(q,17));put(k,14,rod(q,Y,14,9,18))
   put(k+1,3,rod(q,Y,6,9,43)+rod(q,Y,10,28,37,6))
   continue
  bush(k,q,f,19,17);pin(k+1,q,f,28)
  sec=rod(p,e,22,-14,14)+rod(q,f,21,-12,12)
  path=[p+(q-p)*x+bow*4*x*(1-x) for x in np.linspace(.035,.965,7)]
  slot=M()
  for l,r in zip(path,path[1:]):
   def stamp(o,w,z):return hull(*[dot(o+h*x*w+t*y*z,2.4)for x in [-1,1]for y in [-1,1]])
   sec+=hull(stamp(l,11,8),stamp(r,11,8));slot+=hull(stamp(l+t*5,7,9),stamp(r+t*5,7,9))
  sec-=slot;sec-=hole(p,e,20);sec-=hole(q,f,19)
  put(k,2,sec)
  if j==3:
   obj=pose(tube(V(0,0,0),Z,19,16,41,171)-box([0,18,111],[47,32,150]),p,v)
   put(i+14,4,obj)
 carrier-=hole(u,Y,38.2,90)
 for x in [-1,1]:
  for z in [-1,1]:
   q=u+V(x*49,19,z*42)
   carrier+=hull(rod(q,Y,10,-8,8),rod(u+(q-u)*.71,Y,11,0,12));carrier-=hole(q,Y,4.6)
 put(i,28,carrier)
def joint(i,q,a,v):
 a=unit(a);v=unit(v)
 body=pose(lat([(.1,-15),(12,-15),(16,-12),(17,-9),(17,6),(15,10),(10,11),(.1,11)],32),q,a)
 put(i,3,body+hull(dot(q+v*9,11),dot(q+v*32,8))+rod(q,v,6,30,58))
 put(i,14,pose(lat([(6,8),(14,8),(15,11),(15,14),(12,17),(10,18),(9,21),(6,21)],32),q,a))
 put(i,3,rod(q,a,6,9,54)+rod(q,a,10,39,48,6)+tube(q,a,12,6,37,39)+rod(q,a,12,-16,-15))
def steering(i):
 for n,t in enumerate(['Tub de reglaj filetat cu fante la ambele capete','Coliere despicate cu urechi duble și șurub de strângere','Cap interior cu tijă și burduf profilat','Cap exterior inversat cu tijă, con și piuliță']):desc[i+n]=t
 p=V(-1276,231,265);q=V(-1304,557,325);v=unit(q-p);H=np.linalg.norm(q-p)
 joint(i+2,p,Z,v);joint(i+3,q,-Z,-v)
 shaft=tube(p,v,10,6.1,38,H-38)
 for l in [49,H-49]:
  o=p+l*v
  shaft-=pose(box([0,8,0],[2,12,36],.4),o,v)
  ring=tube(V(0,0,0),Z,13,10,-8,8)-box([0,11,0],[5,11,23])
  for x in [-4,4]:ring+=box([x,15,0],[3,12,16],1.3)
  ring-=hole(V(0,16,0),X,3.3)
  put(i+1,3,pose(ring,o,v)+pose(rod(V(0,16,0),X,3,-10,12)+rod(V(0,16,0),X,5,-10,-6,6)+rod(V(0,16,0),X,5,6,10,6),o,v))
 put(i,3,shaft)
for side in [-1,1]:
 A=np.diag([1,1,side]);front(685 if side>0 else 673);rear(232 if side>0 else 216);steering(174 if side>0 else 178)
 desc[171]='Articulații centrale cu burduf și tijă verticală';joint(171,V(-1236,170,256),Z,-Y)
A=I
desc[170]='Bară centrală cu umeri frezați și capete îngroșate'
put(170,3,pose(lat([(.1,-136),(11,-136),(13,-132),(13,-117),(10,-111),(10,111),(13,117),(13,132),(11,136),(.1,136)],36),V(-1236,0,256),Y))
print(len(desc),len(D),sum(len(f) for l in D.values() for _,_,f in l))
assert set(desc)=={i for i,m in D}
import pickle
pickle.dump((D,desc),open('delta','wb'))
