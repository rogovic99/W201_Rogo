# Orthographic control points from blueprint.gif. Only body landmarks are shared.
# Wheel centres 491 px and 1528 px. Roof 925…1482 px. Body extends 18 mm farther forward.
def shape(k,co):
 x,y,z=project(k,co)
 group=parts[k][0]
 if group not in ('Geamuri','Caroserie','Echipamente exterioare','Habitaclu'):return x,y,z
 if k.startswith(('Grilă','Baghete grilă','Inserție grilă')):
  y*=1.215
  z=.519+(z-.505)*.956
 if k.startswith(('Far ','Sticlă far','Reflector far','Ornament sub far')):
  y=math.copysign(.683-(.683-abs(y))*.836,y)
  z=.553+(z-.548)*.96
 if k.startswith(('Oglindă ','Sticlă oglindă','Talpă oglindă')) and x<-.5:
  y=math.copysign(.788+(abs(y)-.788)*.688,y)
  z-=.026
 if k.startswith(('Stop ','Dispersor stop','Suport becuri','Garnitură stop')):
  z=.676+.79*(z-.676)
  y=math.copysign(.283+(abs(y)-.283)*.951,y)
 if k.startswith('Dispersor') and x<2.166 and abs(y)>.724:
  y=math.copysign(.82-abs(.68-z)*.09,y)
  x+=.18*(.68-z)
 if k.startswith(('Ramă laterală','Montant spate','Plafon','Lunetă','Geam ','Parbriz','Ornament montant','Capac portbagaj','Balama capac','Cheder portbagaj','Poliță','Antena','Oglindă interioară','Parasolar','Ștergător','Clapetă rezervor')):
  u=min(1,max(0,(z-.933)/.383))
  lower=interp(x,[(-2,0),(-.91,-.007),(.13,.046),(.953,.218),(1.45,.181),(2.14,0)])
  upper=interp(x,[(-.33,-.025),(-.25,-.012),(.157,.097),(.741,.031),(.867,.183),(1.46,.18)])
  x+=mix(lower,upper,u)
  if z>.85 and x<1.6:
   z-=.032*(1-u)*min(1,(z-.85)/.03)
  if z>.917 and x<1.67:y*=1-.087*u
 if k.startswith(('Aripă','Bandou ','Ușă ','Prag','Față interioară','Broască','Mâner ușă','Macara geam','Balama ușă','Panou sub parbriz','Capotă','Duză')):
  rise=interp(z,[(0,0),(.5,0),(.61,.025),(.648,.09),(.688,.16),(.72,.184),(.916,.218)])
  if -.9<x<1.71:
   x+=interp(x,[(-.9,0),(-.7,.03),(.13,.046),(.963,rise),(1.22,rise*.55),(1.71,0)])
  if z>.647:
   z-=.032*min(1,(z-.647)/.233)*interp(x,[(-2.127,0),(-.94,1),(.98,1),(1.61,0)])
  if k.startswith('Aripă față') and x<-2.065:
   y-=math.copysign(.035*min(1,(-x-2.065)/.038),y)
 if k.startswith('Capac portbagaj'):z-=.009*max(0,(2.14-x)/.565)
 # standard.gif profile. Front axle x465, rear x1476, road y1563
 if k.startswith('Mâner'):z+=.029
 if k.startswith(('Bară față','Bară spate','Bandă protecție bară')):
  if abs(y)>.74 and abs(x)<1.99:
   x+=(-.01 if x<0 else .142)*max(0,min(1,(1.99-abs(x))/.28))*(.62+z)
  t=max(0,min(1,(.36-z)/.183))
  x-=math.copysign(t*(.132 if x<0 else .086)*min(1,max(0,(abs(x)-1.84)/.31)),x)
  z+=t*.066
 if k.startswith(('Aripă ','Ușă ','Prag','Bandou ')):
  z+=max(0,1-z/.48)*(.064 if abs(x)<1.65 else .116)
 if k.startswith(('Aripă față','Capotă','Duză','Far ','Sticlă far','Reflector far','Ornament sub far','Grilă','Baghete grilă')):
  z+=.032*max(0,min(1,(-x-.95)/.89))*max(0,min(1,(z-.615)/.18))
 return x,y,z

