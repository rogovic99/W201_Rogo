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
def helix(i,m,r,t,h,y,turn):
 a=np.linspace(0,turn*2*pi,int(turn*48)+1);w=np.linspace(0,2*pi,15)
 u=np.c_[np.cos(a),np.sin(a),a*0];q=np.linspace(0,1,len(a));rate=np.clip(np.minimum(q,1-q)*10,.54,1).cumsum()
 P=r*u;P[:,2]=y+t+(h-2*t)*(rate-rate[0])/(rate[-1]-rate[0])
 v=np.cross(np.gradient(P,axis=0),u);v/=np.linalg.norm(v,axis=1)[:,None]
 N=u[:,None]*np.cos(w)[None,:,None]+v[:,None]*np.sin(w)[None,:,None]
 V=P[:,None]+t*N;j=np.arange(len(a)*15).reshape(-1,15)[:-1,:-1].ravel()
 add(i,m,V.reshape(-1,3),N.reshape(-1,3),np.vstack([np.c_[j,j+1,j+15],np.c_[j+1,j+16,j+15]]))
def bellows(i,r,h,n,z):
 p=[(r-1,z),(r,z)]
 for j in range(n):
  for a,b in [(.29,1),(.48,1.05),(.64,.94),(1,0)]:p.append((r+b*r*.27,z+(j+a)*h/n))
 put(i,14,lat(p+[(r-1,z+h)],36))
def disc(i,front,side):
 global offset,L
 z=665.5 if front else 646.5
 H,R,T,w,u=(44,131,11,76,70.5)if front else (54,129,9,89,82)
 Z=z-H+T/2
 desc[i]=f'Disc plin Ø{2*R} × {T} mm, înălțime {H} mm, centrare Ø67 și cinci găuri pe Ø112'
 rotor=lat([(33.5,H-6),(34,H-6.5),(u-2,H-6.5),(u,H-9),(u,1),(u+1,0),(R-.7,0),(R,.7),(R,T-.7),(R-.7,T),(w+3,T),(w,T+2),(w,H-3),(w-2,H),(34.2,H),(33.5,H-.7)],144)
 j=(693 if side>0 else 681)if front else (233 if side>0 else 217)
 desc[j]='Butuc găurit cu umăr de centrare și flanșă teșită'
 hub=lat([(19,-54),(35,-54),(37,-49),(34,-17),(38,-12),(66,-12),(69,-9),(69,-1),(68,0),(33.4,0),(33.4,14),(32,15),(23,15),(23,0),(19,-4)])
 if not front:put(j,3,lat([(24,-90),(38,-90),(38,-55),(24,-53)]).translate((0,0,z-6.5)))
 screw=(726 if side>0 else 721)if front else (736 if side>0 else 731)
 desc[screw]='Șuruburi aliniate cu flanșa, scaun conic și cap hexagonal'
 ang=0 if side<0 else pi/5
 for a in ang+np.arange(5)*2*pi/5:
  x,y=56*cos(a),56*sin(a)
  rotor-=c(x,y,H-12,H+1,7.6)+c(x,y,H-.8,H+.1,7.6,32,8.5)
  hub-=c(x,y,-14,2,6.15)
  put(screw,3,c(x,y,z-15,z+4,6)+c(x,y,z+3,z+7,7,28,10)+c(x,y,z+6,z+16,9.8,6))
 a=ang+pi/5;x,y=47*cos(a),47*sin(a)
 rotor-=c(x,y,H-9,H+2,3.55)+c(x,y,H-3,H+.1,3.6,24,6.8)
 hub-=c(x,y,-16,1,3)
 put(i,3,c(x,y,z-3,z-.12,3.5,26,6.3)-c(x,y,z-2,z+2,2.4,6))
 put(i,85,rotor.translate((0,0,z-H)));put(j,28,hub.translate((0,0,z-6.5)))
 for r in [w+4,w+6,R-4,R-2]:
  put(i,184,lat([(r-.13,z-H+T-.04),(r+.13,z-H+T-.04),(r+.1,z-H+T+.035),(r-.1,z-H+T+.035)],128))
 if not front:
  desc[i+1]='Saboți pentru tambur Ø164 mm, bandă de 20 mm, reglaj și arcuri'
  for a in [0,180]:
   for lo,hi,h,v,m in [(68.5,76.8,3,158,3),(76,77.4,20,158,2),(77.4,81.7,20,140,9)]:
    put(i+1,m,M.revolve(md.CrossSection([[lo,-h/2],[hi,-h/2],[hi,h/2],[lo,h/2]]),68,v).rotate([0,0,a+(180-v)/2]).translate([0,0,z-25]))
  for x in [-71,71]:
   put(i+1,3,(c(0,0,-15,15,4.7)+c(0,0,-4,4,7,12)).rotate([90,0,0]).translate([x,0,z-25]))
   L=np.array([[1,0,0],[0,0,1],[0,-1,0]]);offset=np.array([x*.94,0,z-20]);helix(i+1,182,2.8,.85,42,-21,10)
  L=I;offset=np.zeros(3)
  desc[i+4]='Scut ambutisat, decupaj la etrier și margine întoarsă'
  sh=lat([(39,0),(52,0),(59,1),(81,1),(89,-1),(119,-1),(127,1),(132,6),(132,8),(130,8),(126,2.5),(119,.5),(88,.5),(81,2.5),(59,2.5),(52,1.5),(39,1.5)],116)-box([-114,38,3],[85,122,26],11)
  for a in np.arange(4)*pi/2+.24:sh-=c(45*cos(a),45*sin(a),-3,6,4)
  put(i+4,2,sh.translate((0,0,z-64)))
 a=.365 if front else pi-.34;L=np.array([[sin(a),cos(a),0],[-cos(a),sin(a),0],[0,0,1]]);offset=np.array([0,0,Z])
 pad=i+(5 if front else 3)
 W,Y,H,t,d0=(95,104,53,18,5.8)if front else (62,113,54,14,4.8)
 desc[pad]=f'Plăcuțe {W} × {H} × {t} mm, suport profilat și material de fricțiune'
 for sn in [1,-1]:
  back=box([0,Y,d0+t-2.3],[W-10,H,4.6],2)+box([0,Y+4,d0+t-2.3],[W,17 if front else 40,4.6],2)
  if not front:
   for s1 in [-1,1]:back-=c(s1*20,134,0,23,3)
  lining=((c(0,0,d0,d0+t-4.6,R-1.6,128)-c(0,0,0,24,w+3,128))^box([0,Y,12],[W-13,50,24]))-box([0,Y,d0],[2,62,10])
  for m,o in [(2,back),(9,lining)]:put(pad,m,o if sn==1 else o.mirror([0,0,1]))
 if front:
  for h,txt in enumerate(['Etrier flotant cu piston Ø54, punți laterale și fereastră centrală','Aerisitor și dop de cauciuc','Suport profilat cu locașuri de ghidare','Bolțuri cu burdufuri ondulate']):desc[i+1+h]=txt
  b=c(0,106,-69,-28,34,48)+c(0,106,-74,-64,28,40,33)+box([-15,122,-70],[26,20,16],5)
  b+=box([0,117,31.2],[88,56,14.4],6)-c(0,87,20,43,24,44)
  holder=box([0,72,-32],[104,17,14],5)-c(0,0,-43,-21,66,100)
  for p in [-1,1]:
   x=58*p
   b+=M.batch_hull([box([32*p,137,19],[24,18,26],5),box([32*p,137,-25],[24,18,23],5),box([22*p,126,-44],[18,10,26],4)])
   b+=M.batch_hull([c(x,109,-58,-44,11),c(26*p,107,-57,-45,15)])-c(x,109,-60,-40,4.6)
   holder+=M.batch_hull([c(x,109,-42,-10,11),c(45*p,72,-39,-25,12.5)])+box([54*p,105,6.5],[11,37,43])+box([51*p,130,6],[12,17,47])+box([51*p,92,7],[11,12,48])
   holder-=c(45*p,72,-46,-22,6)+c(x,109,-44,-6,5.4)
   put(i+3,3,c(45*p,72,-46,-39,9.5,6));put(i+4,3,c(x,109,-59,-10,5)+c(x,109,-66,-58,7.5,6))
   offset+=np.array([x,109,0]);bellows(i+4,7.2,14,4,-47);offset-=np.array([x,109,0])
  put(i+3,28,holder-c(0,0,-7,7,133,128))
  put(i+1,86,b-c(0,106,-63,-19,27.2,52)-c(0,106,-79,-68,5.7)-c(0,0,-7,7,133,128))
  put(i+1,182,c(0,106,-45,-23.9,27,48)-c(0,106,-40,-20,23,48))
  put(i+1,14,c(0,106,-31,-25,30,44)-c(0,106,-33,-23,27,44))
  put(i+2,3,c(-17,122,-85,-76,6,6));put(i+2,14,c(-17,122,-94,-84,5.2))
 else:
  j=i+2;desc[j]='Etrier fix cu două pistoane Ø35, bolțuri și arc lamelar'
  for sn in [-1,1]:
   b=c(0,111,-45,-23,25,40)+c(0,111,-51,-43,20.5,36,25)+box([0,129,-26],[89,28,14],5)
   for p in [-1,1]:
    b+=M.batch_hull([box([42*p,132,-14],[17,25,30],4),box([49*p,125,-14],[16,17,30],4),box([38*p,140,-15],[13,13,32])])
    if sn<0:b+=M.batch_hull([c(p*36,87,-37,-22,11),c(p*32,120,-32,-22,10)])-c(p*36,87,-44,-19,5.65)
    b-=c(p*20,134,-49,-15,2.85)
    for x in (34*p,47*p):put(j,3,c(x,128,-40,-30,6,6) if sn<0 else c(x,128,29,39,6,6))
   b-=c(0,111,-43,-17,17.7,42)+c(0,0,-6,6,131,128)
   for m,o in [(86,b),(182,c(0,111,-35,-18.95,17.5)-c(0,111,-32,-15,14))]:put(j,m,o if sn<0 else o.mirror([0,0,1]))
  for x in [-20,20]:put(j,183,c(x,134,-36,36,2.65))
  put(j,182,box([0,133,0],[42,2,11],.8));put(j,14,c(45,133,-47,-26,5))
def suspension(i,front):
 global L,offset
 L=np.array([[1,0,0],[0,0,1],[0,-1,0]])
 x,z,y,h,r,t,N=(-1505,440,199,206,48,7,11.4)if front else (1110,450,277,301,44,6.5,10.4)
 offset=np.array([x,0,z]);desc[i]=f'Arc Ø{int((r+t)*2)} mm, sârmă Ø{int(t*2)} mm, pas redus spre capete'
 helix(i,10,r,t,h,y,N);desc[i+1]='Suport elastic cu locaș pentru spiră'
 put(i+1,14,lat([(r-9,-1),(r-6,-1),(r-3,2),(r+4,2),(r+t,-4),(r+t+4,-4),(r+t+5,3),(r+t+5,15 if front else 36),(r-9,15 if front else 36)]).translate((0,0,y+h)))
 if front:
  for j,txt in enumerate(['Amortizor cu talpă dublă și ureche de prindere laterală','Șuruburi de prindere pe fuzetă','Tampon de compresie profilat','Burduf pliat cu buză la capete','Colier cu blocare']):desc[i+2+j]=txt
  offset=np.array([-1463.,354,561]);a=np.array([-22,423,-11.]);a/=np.linalg.norm(a);b=np.cross(a,[1,0,0]);b/=np.linalg.norm(b);L=np.stack([np.cross(b,a),b,a],1)
  tube=lat([(.1,0),(18,0),(25,6),(25,221),(24,224),(24,267),(26,271),(26,277),(23,281),(.1,281)])
  foot=box([0,-14,17],[97,24,25],9)
  for x in [-35,35]:
   foot+=c(x,17,4,29,13).rotate([-90,0,0]).mirror([0,1,0]).mirror([0,0,1])
   foot-=c(x,17,-5,35,6.5).rotate([90,0,0])
   put(i+3,3,(c(x,17,-5,47,6)+c(x,17,-5,4,10,6)+c(x,17,42,50,10,6)).rotate([90,0,0]))
  bracket=box([0,-24,68],[39,32,34],6)-box([0,-33,68],[19,24,42])-c(-68,-30,-28,28,6.4).rotate([0,90,0])
  put(i+2,2,tube+foot+bracket);put(i+2,177,c(0,0,274,438,10.6))
  put(i+3,3,(c(-68,-30,-26,30,6)+c(-68,-30,-27,-20,10,6)+c(-68,-30,20,29,10,6)).rotate([0,90,0]))
  bellows(i+4,14,64,5,286);bellows(i+5,25,101,10,273)
  put(i+6,3,(c(0,0,267,274,27)-c(0,0,266,275,24))+box([25,0,271],[9,9,10]))
 else:
  offset=np.array([1310,0,565])
  for j,txt in enumerate(['Amortizor telescopic cu ochi și bucșă concentrică','Ax inferior cu șaibe și piuliță','Tampoane de cauciuc cu două piulițe']):desc[i+2+j]=txt
  put(i+2,2,lat([(.1,262),(13,262),(21,275),(21,498),(22,502),(22,512),(18,516),(.1,516)]))
  put(i+2,177,c(0,0,510,659,7));put(i+2,14,lat([(23,442),(25,442),(25,448),(24,451),(24,580),(17,594),(8,594),(8,591),(22,581)]))
  for m,r0,r1,h in [(2,13,16,29),(14,7,13,32),(3,5.3,7,37)]:put(i+2,m,(c(-250,0,-h/2,h/2,r1)-c(-250,0,-40,40,r0)).rotate([0,90,0]))
  put(i+3,3,(c(-250,0,-34,40,5)+c(-250,0,-34,-23,10,6)+c(-250,0,23,33,10,6)).rotate([0,90,0]))
  for a in (600,638):put(i+4,14,lat([(6,0),(16,0),(21,4),(21,17),(17,21),(6,21)]).translate([0,0,a]))
  put(i+4,3,c(0,0,590,692,5.4)+c(0,0,660,665,21)+c(0,0,665,675,10,6)+c(0,0,676,686,10,6))
for side in [-1,1]:
 A=np.diag([1,1,side]);O=np.zeros(3)
 suspension(42 if side>0 else 32,True);suspension(58 if side>0 else 52,False)
 for front in [True,False]:
  O=np.array([-1456 if front else 1209,305,0]);L=I;offset=np.zeros(3)
  disc((592 if side>0 else 583)if front else (607 if side>0 else 601),front,side)
print(len(desc),len(D))
import pickle
pickle.dump((D,desc),open('delta','wb'))
