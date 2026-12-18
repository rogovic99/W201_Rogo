import numpy as np
from math import *
def route(C,R):
 angles=[]
 for i,p in enumerate(C):
  x,y=p-C[i-1];angles.append(atan2(y,x)-acos((R[i-1]-R[i])/hypot(x,y)))
 P=[];N=[];length=0;arcs=[]
 for i,(p,r,t) in enumerate(zip(C,R,angles)):
  u=angles[(i+1)%len(C)]
  arc=(u-t)*np.sign(r)%(2*pi);arcs.append(round(degrees(arc)))
  theta=np.linspace(t,t+arc*np.sign(r),max(3,ceil(arc*23)))
  n=np.c_[np.cos(theta),np.sin(theta)]
  P.extend(p+n*r);N.extend(n)
  length+=abs(r)*arc+sqrt(sum((C[i-1]-p)**2)-(R[i-1]-r)**2)
 return np.array(P),np.array(N),length,arcs
